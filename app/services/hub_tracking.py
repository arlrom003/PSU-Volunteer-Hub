"""Automatic tracking and approval coverage for the Simple Hub proposal flow."""
from datetime import datetime, timedelta

from flask import url_for
from flask_login import current_user
from sqlalchemy.exc import SQLAlchemyError

from app.models import db
from app.services.activity_workflow import local_now
from app.models.event import Campus
from app.models.simple_hub import (CallMemorandum, ProposalCall, DepartmentProposal,
                                   ProposalMasterlist, ProposalMasterlistItem, ApprovalRecord, HubActivityLink,
                                   HubReport, WorkflowAction, TRACKED_MODELS)

# stage, responsible role, next action
STAGES = {
    'draft': ('Draft', 'director', 'Release the call memorandum.'),
    'released': ('Released', 'coordinator', 'Open a campus submission period.'),
    'scheduled': ('Scheduled', 'coordinator', 'Open the submission period when ready.'),
    'open': ('Open for Submission', 'department', 'Submit the completed institutional form before the deadline.'),
    'closed': ('Closed', 'coordinator', 'Review the submitted proposals.'),
    'submitted': ('Coordinator Review', 'coordinator', 'View the PDF, then accept or return it.'),
    'returned': ('Returned for Revision', 'department', 'Revise the proposal and submit a new version.'),
    'accepted': ('Accepted', 'coordinator', 'Include the proposal in a masterlist.'),
    'endorsed': ('Director Review', 'director', 'Record institutional approval evidence for each proposal.'),
    'confirmed': ('Approval Confirmed', 'coordinator', 'Prepare the approved activities for posting.'),
    'recorded': ('Approval Recorded', 'director', 'Check coverage before confirming institutional approval.'),
    'activity_draft': ('Activity Draft', 'coordinator', 'Review the details and publish when ready.'),
    'activity_published': ('Published', 'coordinator', 'Manage registrations and record attendance.'),
    'activity_closed': ('Activity Closed', 'coordinator', 'Record attendance and supporting results.'),
    'report_draft': ('Report Draft', 'coordinator', 'Review included activities and evidence, then endorse.'),
    'report_endorsed': ('Endorsed', 'director', 'Consolidate the campus result or export this version.'),
    'report_returned': ('Returned for Correction', 'coordinator', 'Revise and endorse a new version.'),
    'report_superseded': ('Superseded', 'coordinator', 'Use the current version for exports.'),
    'report_submitted': ('Submitted to OVPREI', 'director', 'Record the onward submission reference.'),
}

KIND_LABELS = {
    'CallMemorandum': 'Call Memorandum',
    'ProposalCall': 'Campus Call',
    'DepartmentProposal': 'Department Proposal',
    'ProposalMasterlist': 'Proposal Masterlist',
    'ApprovalRecord': 'Approval Evidence',
    'HubActivityLink': 'Activity',
    'HubReport': 'Quarterly Report',
}


def _actor(actor_id, actor_label):
    if actor_id is not None:
        return actor_id, actor_label or 'Staff'
    try:
        if current_user.is_authenticated:
            return current_user.id, current_user.name
    except (RuntimeError, AttributeError, TypeError):
        pass
    return None, actor_label or 'Department'


def record_action(reference, version, stage, action, reason=None,
                  actor_id=None, actor_label=None):
    """Append one automatic timeline entry. Earlier entries are never rewritten."""
    actor, label = _actor(actor_id, actor_label)
    entry = WorkflowAction(reference=reference, version=version, stage=stage,
                           action=action, actor_id=actor, actor_label=label,
                           reason=reason or None)
    db.session.add(entry)
    return entry


def timeline(reference):
    return WorkflowAction.query.filter_by(reference=reference).order_by(
        WorkflowAction.created_at, WorkflowAction.id).all()


def tracking_state(record, now=None):
    """Derive the five tracking facts from the record and its timeline."""
    if isinstance(record, ProposalCall):
        stage_key = 'open' if record.is_open else ('closed' if record.deadline_at and
            (now or datetime.utcnow()) > record.deadline_at else 'scheduled')
    elif isinstance(record, ApprovalRecord):
        stage_key = 'recorded'
    elif isinstance(record, HubActivityLink):
        status = record.event.lifecycle_status if record.event else 'draft'
        stage_key = {'draft': 'activity_draft', 'approved': 'activity_published',
                     'cancelled': 'activity_closed'}.get(status, 'activity_closed')
    elif isinstance(record, HubReport):
        stage_key = {'draft': 'report_draft', 'endorsed': 'report_endorsed',
                     'returned': 'report_returned', 'superseded': 'report_superseded',
                     'submitted': 'report_submitted'}.get(record.status, 'report_draft')
    else:
        stage_key = record.status
    stage, role, next_action = STAGES.get(stage_key, (stage_key.replace('_', ' ').title(),
                                                     'coordinator', 'Review this document.'))
    campus_id = getattr(record, 'campus_id', None)
    campus = 'University' if role == 'director' else (
        db.session.get(Campus, campus_id).name if campus_id else 'University')
    record_version = getattr(record, 'version', 1)
    if isinstance(record, DepartmentProposal) and record_version > 1:
        history_rows = WorkflowAction.query.join(DepartmentProposal, db.and_(
            DepartmentProposal.reference == WorkflowAction.reference,
            DepartmentProposal.version == WorkflowAction.version)).filter(
                DepartmentProposal.receipt_token == record.receipt_token,
                DepartmentProposal.campus_id == record.campus_id,
                DepartmentProposal.version <= record_version).order_by(
                    WorkflowAction.version, WorkflowAction.created_at, WorkflowAction.id).all()
        actions = [row for row in history_rows if row.version == record_version]
    else:
        actions = history_rows = [row for row in timeline(record.reference) if row.version == record_version]
    waiting_since = actions[-1].created_at if actions else record.created_at
    # An overdue label is allowed only when the record carries an explicit deadline.
    deadline = getattr(record, 'deadline_at', None) if isinstance(record, ProposalCall) else None
    overdue = bool(deadline and (now or datetime.utcnow()) > deadline and record.is_open)
    history = [dict(action=row.action, actor_label=row.actor_label,
                    created_at=row.created_at, version=row.version,
                    stage=row.stage, reason=row.reason) for row in history_rows]
    return dict(reference=record.reference, stage=stage, responsible=role, campus=campus,
                waiting_since=waiting_since, next_action=next_action, overdue=overdue,
                deadline=deadline, history=history)


def _approval_complete(record, version):
    """External authorization coverage: authority, identifier, date, document, revision."""
    return bool(record.approving_authority and record.approval_identifier
                and record.decision_date and (record.document or record.batch_document_id)
                and record.covered_revision == version)


def coverage(masterlist, strict=False):
    """Approval coverage of a masterlist.

    Default keeps the legacy "a record exists" rule for existing callers. With
    strict=True every included revision needs all five coverage fields.
    """
    items = masterlist.items or []
    records = {}
    for row in ApprovalRecord.query.filter_by(masterlist_id=masterlist.id).all():
        records.setdefault(row.proposal_id, []).append(row)
    missing = []
    for item in items:
        found = records.get(item.proposal_id, [])
        if not found or (strict and not any(
                _approval_complete(row, item.proposal_version) for row in found)):
            missing.append(item)
    return dict(total=len(items), covered=len(items) - len(missing),
                complete=bool(items) and not missing, missing=missing)


def visible_records(user, limit=50):
    """Tracking records visible to a staff role, scoped by campus and endorsement."""
    if not user.is_authenticated or user.role not in ('coordinator', 'director', 'admin'):
        return []
    rows = []
    for model in TRACKED_MODELS:
        if model is ApprovalRecord:
            continue  # evidence is shown on its masterlist, not as a tracked document
        query = model.query
        if user.role == 'coordinator':
            if not user.campus_id:
                continue
            if model is CallMemorandum:
                rows.extend(row for row in query.all()
                            if not row.target_campuses or user.campus_id in row.target_campuses)
                continue
            if model is ApprovalRecord:
                continue
            query = query.filter(model.campus_id == user.campus_id)
            if model is DepartmentProposal:
                query = query.filter(DepartmentProposal.status.in_(
                    ('submitted', 'returned', 'accepted', 'confirmed')))
            if model is ProposalMasterlist:
                query = query.filter(ProposalMasterlist.status.in_(('draft', 'returned', 'confirmed')))
        else:
            if model is CallMemorandum:
                query = query.filter(CallMemorandum.status == 'released')
            elif model is ProposalCall:
                query = query.filter(ProposalCall.is_open.is_(True))
            elif model is DepartmentProposal:
                query = query.filter(DepartmentProposal.status.in_(('endorsed', 'confirmed')))
            elif model is ProposalMasterlist:
                query = query.filter(ProposalMasterlist.status.in_(('endorsed', 'confirmed')))
            elif model is HubReport:
                query = query.filter(HubReport.status.in_(('endorsed', 'submitted', 'superseded')))
        rows.extend(query.all())
    items = []
    for row in rows:
        name = type(row).__name__
        if name == 'CallMemorandum':
            url = url_for('hub.call_detail', call_id=row.id)
        elif name == 'ProposalCall':
            if user.role in ('director', 'admin'):
                year = cycle_for(row)
                url = url_for('workspaces.annual', tab='submissions',
                              year=year, call_id=row.id)
            else:
                url = url_for('hub.proposals', call_id=row.id)
        elif name == 'DepartmentProposal':
            url = url_for('hub.proposal_review', proposal_id=row.id)
        elif name == 'ProposalMasterlist':
            url = url_for('hub.masterlist_detail', masterlist_id=row.id)
        elif name == 'HubActivityLink':
            url = url_for('hub.activity_review', link_id=row.id)
        elif name == 'HubReport':
            url = url_for('hub_reports.detail', report_id=row.id)
        else:
            url = url_for('hub.masterlist_detail', masterlist_id=row.masterlist_id)
        items.append(dict(reference=row.reference, url=url,
                          kind=KIND_LABELS.get(name, name),
                          title=(row.event.title if name == 'HubActivityLink' and row.event else None)
                                or getattr(row, 'title', None) or getattr(row, 'department_name', None)
                                or row.reference,
                          state=tracking_state(row)))
    items.sort(key=lambda item: (item['state']['waiting_since'] or datetime.max, item['reference']))
    return items[:limit]


def feed(user, **kwargs):
    """Missing tables on an unmigrated preview degrade to an empty tracking list."""
    try:
        return visible_records(user, **kwargs)
    except SQLAlchemyError:
        return []


def reference_for_activity(event_id):
    """Return the workflow reference of an activity, or mark a legacy activity."""
    from app.models.simple_hub import HubActivityLink
    link = HubActivityLink.query.filter_by(event_id=event_id).first()
    return link.reference if link else f'Legacy activity {event_id}'


def correction_deadline(proposal):
    if proposal.return_deadline:
        return datetime.combine(proposal.return_deadline.date(), datetime.max.time()).replace(microsecond=0)


def revision_open(proposal, call):
    from app.services.activity_workflow import local_now
    if proposal.status != 'returned' or not call or not call.is_open:
        return False
    if proposal.return_deadline:
        return local_now().date() <= proposal.return_deadline.date()
    return not call.deadline_at or datetime.utcnow() <= call.deadline_at


def newer_proposal_revision(proposal):
    return DepartmentProposal.query.filter(
        DepartmentProposal.receipt_token == proposal.receipt_token,
        DepartmentProposal.campus_id == proposal.campus_id,
        DepartmentProposal.version > proposal.version,
    ).order_by(DepartmentProposal.version.desc()).first()


def active_memberships(proposal_ids, exclude=None, lock=False):
    query = db.session.query(ProposalMasterlistItem.proposal_id, ProposalMasterlist.id).join(
        ProposalMasterlist, ProposalMasterlistItem.masterlist_id == ProposalMasterlist.id).filter(
        ProposalMasterlistItem.proposal_id.in_(proposal_ids),
        ProposalMasterlist.status.in_(('draft', 'endorsed', 'confirmed')))
    if exclude is not None:
        query = query.filter(ProposalMasterlist.id != exclude)
    if lock:
        query = query.with_for_update()
    return dict(query.all())


def has_negative_findings(proposal):
    findings = proposal.review_findings or {}
    return any(findings.get(key) is False for key in ('campus_owned', 'complete', 'aligned'))


def masterlist_readiness(masterlist):
    """Saved membership checks shared by the Coordinator UI and endorsement."""
    items = list(masterlist.items)
    scope_ok = bool(items) and all(item.proposal and
        item.proposal.campus_id == masterlist.campus_id and
        item.proposal.call_id == masterlist.call_id for item in items)
    revisions_ok = bool(items) and all(item.proposal and
        item.proposal.status in ('accepted', 'endorsed') and
        item.proposal.version == item.proposal_version and
        newer_proposal_revision(item.proposal) is None for item in items)
    checks = [dict(key='membership', label='At least one eligible revision included', ok=bool(items)),
              dict(key='scope', label='Included revisions belong to this campus and call', ok=scope_ok),
              dict(key='revisions', label='Exact revisions remain valid for endorsement', ok=revisions_ok)]
    if any(item.proposal and has_negative_findings(item.proposal) for item in items):
        checks.append(dict(key='findings', label='Resolve negative findings in Submissions before endorsement', ok=False))
    if masterlist.status in ('draft', 'endorsed') and active_memberships([item.proposal_id for item in items], masterlist.id):
        checks.append(dict(key='duplicate', label='A revision belongs to another active masterlist', ok=False))
    return dict(checks=checks, can_endorse=masterlist.status == 'draft' and all(row['ok'] for row in checks))


def _local_year(timestamp):
    """Convert a UTC timestamp to its Philippine year on SQLite and MySQL."""
    rollover = db.and_(db.extract('month', timestamp) == 12,
                       db.extract('day', timestamp) == 31,
                       db.extract('hour', timestamp) >= 16)
    return db.extract('year', timestamp) + db.case((rollover, 1), else_=0)


def memorandum_year():
    recorded = db.func.coalesce(CallMemorandum.released_at, CallMemorandum.created_at)
    return db.func.coalesce(CallMemorandum.year, _local_year(recorded))


def call_cycle():
    """Resolve legacy calls without counting them in every reporting year."""
    related_year = db.select(memorandum_year()).where(
        CallMemorandum.id == ProposalCall.memorandum_id).correlate(ProposalCall).scalar_subquery()
    recorded = db.func.coalesce(ProposalCall.opens_at, ProposalCall.created_at)
    return db.func.coalesce(ProposalCall.year, related_year, _local_year(recorded))


def memo_cycle(memo):
    return memo.year or ((memo.released_at or memo.created_at) + timedelta(hours=8)).year


def cycle_for(call):
    if call.year:
        return call.year
    if call.memorandum:
        return memo_cycle(call.memorandum)
    return ((call.opens_at or call.created_at) + timedelta(hours=8)).year


def call_published(year):
    return CallMemorandum.query.filter(memorandum_year() == year,
        CallMemorandum.status.in_(['released', 'published'])).first() is not None


def next_annual_call(year, *, published, existing_years):
    next_year = year + 1
    if published and next_year <= 2100 and next_year not in existing_years:
        return dict(year=next_year, url=url_for(
            'workspaces.annual', tab='call', year=next_year, view='react'))
    return None


def next_reference(model, prefix, year=None):
    """Choose a reference while holding a lock until the caller commits its insert."""
    from app.models.user import SystemSetting

    # A separate lock row also covers tables that have no references yet.
    lock_table = SystemSetting.__table__
    lock_key = f'hub_reference_lock:{model.__tablename__}'
    dialect = db.session.get_bind().dialect.name
    if dialect == 'sqlite':
        from sqlalchemy.dialects.sqlite import insert
        lock = insert(lock_table).values(key=lock_key, value='')
        db.session.execute(lock.on_conflict_do_nothing(index_elements=[lock_table.c.key]))
    else:
        from sqlalchemy.dialects.mysql import insert
        lock = insert(lock_table).values(key=lock_key, value='')
        db.session.execute(lock.on_duplicate_key_update(value=lock_table.c.value))

    stem = f'{prefix}-{year or local_now().year}'
    # Use a current read on MySQL, even if this transaction has read other rows.
    used = set(db.session.scalars(db.select(model.reference)
        .where(model.reference.like(stem + '-%')).with_for_update()))
    sequence = 1
    while f'{stem}-{sequence:04d}' in used:
        sequence += 1
    return f'{stem}-{sequence:04d}'


def reserve_sqlite_writer():
    # SQLite ignores FOR UPDATE. Reserve its writer before reading the retry key,
    # so two identical in-flight requests cannot both create a version or audit entry.
    if db.engine.dialect.name == 'sqlite':
        connection = db.session.connection()
        if not connection.connection.driver_connection.in_transaction:
            connection.exec_driver_sql('BEGIN IMMEDIATE')
