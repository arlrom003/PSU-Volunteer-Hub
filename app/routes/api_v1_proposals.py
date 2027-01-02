"""Read-only proposal workspace DTOs; existing Flask routes own every mutation."""
from flask import Blueprint, jsonify, request, url_for
from flask_login import current_user

from app.models import db
from app.models.event import Campus
from app.models.user import User
from app.models.simple_hub import (ApprovalDocument, ApprovalRecord, CallMemorandum, DepartmentProposal,
    HubActivityLink, ProposalCall, ProposalMasterlist, ProposalMasterlistItem, WorkflowAction)
from app.services import hub_documents as docs
from app.services import hub_tracking as tracking
from app.services.hub_reports import deadline_for
from app.services.activity_workflow import local_now

api_v1_proposals_bp = Blueprint('api_v1_proposals', __name__, url_prefix='/api/v1')


def _error(message, status):
    response = jsonify(error=message,
        sign_in_url=url_for('auth.login') if status == 401 else None)
    response.status_code = status
    response.headers['Cache-Control'] = 'no-store'
    return response


def _scope_query(endpoint, tab, year, campus_id, call_id=None):
    values = {'tab': tab, 'year': year}
    if campus_id:
        values['campus_id'] = campus_id
    if call_id:
        values['call_id'] = call_id
    return url_for(endpoint, **values)


def _record_url(endpoint, key, identity, tab, year, campus_id, call_id=None):
    values = {key: identity, 'tab': tab, 'year': year}
    if campus_id:
        values['campus_id'] = campus_id
    if call_id:
        values['call_id'] = call_id
    return url_for(endpoint, **values)


def _proposal_progress(proposal):
    membership = ProposalMasterlist.query.join(ProposalMasterlistItem).filter(
        ProposalMasterlistItem.proposal_id == proposal.id,
        ProposalMasterlistItem.proposal_version == proposal.version,
        ProposalMasterlist.campus_id == proposal.campus_id,
        ProposalMasterlist.call_id == proposal.call_id)
    if current_user.role != 'coordinator':
        membership = membership.filter(ProposalMasterlist.status.in_(('endorsed', 'confirmed')))
    masterlist = membership.order_by(ProposalMasterlist.id.desc()).first()
    inclusion = dict(label='Masterlist submission', meta='Upcoming', state='upcoming', date=None)
    approval = dict(label='Director approval', meta='Upcoming', state='upcoming', date=None)
    if masterlist:
        if masterlist.status in ('endorsed', 'confirmed'):
            inclusion.update(meta=f'Submitted to Director · masterlist v{masterlist.version}', state='done',
                date=masterlist.endorsed_at.isoformat() if masterlist.endorsed_at else None)
            approval.update(meta='Awaiting Director approval', state='current')
            if masterlist.status == 'confirmed':
                approval.update(meta='Approved by Director', state='done',
                    date=masterlist.confirmed_at.isoformat() if masterlist.confirmed_at else None)
        elif masterlist.status == 'returned':
            inclusion.update(meta='Returned for correction', state='blocked')
            approval.update(meta='Awaiting correction and resubmission')
        else:
            inclusion.update(meta=('Awaiting resubmission' if masterlist.replaces_id
                                   else 'In draft, awaiting submission'), state='current')
    return [inclusion, approval]


@api_v1_proposals_bp.get('/workspaces/proposals')
def workspace_proposals():
    if not current_user.is_authenticated:
        return _error('Sign in to view this workspace.', 401)
    if current_user.role not in ('coordinator', 'director', 'admin'):
        return _error('This workspace is not available for this account.', 403)

    now = local_now()
    try:
        year = int(request.args.get('year') or now.year)
    except (TypeError, ValueError):
        return _error('Choose a valid year.', 400)
    if not 2000 <= year <= 9998:
        return _error('Choose a valid year.', 400)
    tab = request.args.get('tab', 'submissions' if current_user.role == 'coordinator' else 'call')
    if tab not in ('call', 'submissions', 'masterlist'):
        return _error('Choose a listed proposal workspace.', 400)

    campus_id = current_user.campus_id if current_user.role == 'coordinator' else None
    if current_user.role == 'coordinator' and not campus_id:
        return _error('Your account is not assigned to a campus.', 403)
    if current_user.role != 'coordinator' and request.args.get('campus_id'):
        try:
            campus_id = int(request.args['campus_id'])
        except (TypeError, ValueError):
            return _error('Choose a valid campus.', 400)
        if not Campus.query.filter_by(id=campus_id).with_entities(Campus.id).scalar():
            return _error('Choose a valid campus.', 400)

    call_id = request.args.get('call_id', type=int)
    record_id = request.args.get('record', type=int)
    if request.args.get('call_id') and not call_id:
        return _error('Choose a valid call.', 400)
    if request.args.get('record') and not record_id:
        return _error('Choose a valid record.', 400)

    campuses = ([dict(id=row.id, name=row.name)
                 for row in Campus.query.order_by(Campus.name).all()]
                if current_user.role in ('director', 'admin') else [])
    campus_names = {row.id: row.name for row in Campus.query.all()}
    memo_year = tracking.memorandum_year()
    call_year = tracking.call_cycle()
    call_query = ProposalCall.query.filter(call_year == year)
    if campus_id:
        call_query = call_query.filter_by(campus_id=campus_id)
    call_options = [dict(id=row.id,
        label=f"{row.memorandum.title if row.memorandum else row.reference} · {campus_names.get(row.campus_id, 'Unassigned')}",
        status='Open' if row.is_open else 'Closed')
        for row in call_query.order_by(ProposalCall.id.desc()).all()]
    visible_proposals = DepartmentProposal.query
    superseded = set()
    if current_user.role == 'coordinator':
        from sqlalchemy.orm import aliased
        revision = aliased(DepartmentProposal)
        newer_revision = db.session.query(revision.id).filter(
            revision.campus_id == DepartmentProposal.campus_id,
            revision.receipt_token == DepartmentProposal.receipt_token,
            revision.version > DepartmentProposal.version).correlate(DepartmentProposal).exists()
        if tab == 'masterlist':
            superseded = set(db.session.scalars(db.select(DepartmentProposal.id).join(ProposalCall).where(
                DepartmentProposal.campus_id == campus_id, call_year == year, newer_revision)))
        visible_proposals = visible_proposals.filter(~newer_revision)
    else:
        published_items = db.session.query(ProposalMasterlistItem.proposal_id).join(ProposalMasterlist).filter(
            ProposalMasterlist.status.in_(('endorsed', 'confirmed')),
            ProposalMasterlistItem.proposal_version == DepartmentProposal.version,
            ProposalMasterlist.call_id == DepartmentProposal.call_id,
            ProposalMasterlist.campus_id == DepartmentProposal.campus_id).correlate(DepartmentProposal)
        visible_proposals = visible_proposals.filter(
            DepartmentProposal.status.in_(('endorsed', 'confirmed')), DepartmentProposal.id.in_(published_items))
    rows, selected = [], None
    call_form = None
    filter_counts = {}
    masterlist_options = []
    returns = []
    if tab == 'call':
        memos = CallMemorandum.query.filter(memo_year == year).order_by(
            CallMemorandum.id.desc()).all()
        if current_user.role == 'director' and not memos:
            call_form = url_for('hub.call_new')
        for memo in memos:
            # Annual calls published by the Director apply university-wide.
            # Coordinators only see published calls, regardless of any legacy
            # target-campus list saved before the all-campus workflow.
            if current_user.role == 'coordinator' and memo.status != 'released':
                continue
            targets = {int(value) for value in (memo.target_campuses or [])
                       if str(value).isdigit()}
            if (current_user.role != 'coordinator' and campus_id and targets
                    and campus_id not in targets):
                continue
            calls = ProposalCall.query.filter_by(memorandum_id=memo.id)
            if campus_id:
                calls = calls.filter_by(campus_id=campus_id)
            calls = calls.order_by(ProposalCall.id.desc()).all()
            campus_call = calls[0] if campus_id and calls else None
            # Directors only learn that a campus masterlist exists once it is
            # endorsed; unendorsed campus work never appears in this coverage.
            coverage = []
            if current_user.role in ('director', 'admin') and calls:
                endorsed = ProposalMasterlist.query.filter(
                    ProposalMasterlist.call_id.in_([row.id for row in calls]),
                    ProposalMasterlist.status.in_(('endorsed', 'confirmed'))).order_by(
                    ProposalMasterlist.version.desc(), ProposalMasterlist.id.desc()).all()
                commitments = {row.id: row.campus_commitment for row in calls}
                for row in sorted(endorsed, key=lambda batch: (batch.status != 'endorsed', batch.campus_id)):
                    campus_identity = row.campus_id
                    verified, units = _unit_counts(row, superseded)
                    approvals = tracking.coverage(row, strict=True)
                    coverage.append(dict(
                        campus=campus_names.get(campus_identity, 'Campus unavailable'),
                        reference=row.reference, version=row.version, status=row.status,
                        revisions=len(row.items), commitment=commitments.get(row.call_id),
                        units_verified=verified, units_total=units,
                        covered=approvals['covered'], total=approvals['total'],
                        url=url_for('workspaces.annual', tab='masterlist', year=year,
                                    call_id=row.call_id, record=row.id, view='react')))
            call_actions = {}
            if current_user.role == 'coordinator' and memo.status == 'released':
                call_actions['open'] = url_for('hub.call_open', call_id=memo.id)
                call_actions['memo_suggestions'] = url_for('hub.campus_memo_suggestions', call_id=memo.id)
                if campus_call:
                    call_actions['commitment'] = url_for('hub.call_commitment', call_id=memo.id)
                    call_actions['submissions'] = url_for('workspaces.annual', tab='submissions',
                        year=year, call_id=campus_call.id)
                    call_actions['public'] = url_for('public.submit', token=campus_call.public_token)
                    if campus_call.is_open:
                        call_actions['close'] = url_for('hub.call_close', call_id=memo.id)
                else:
                    call_actions['initialize'] = url_for('hub.call_initialize', call_id=memo.id)
            scope_ids = [campus_call.id] if campus_call else [row.id for row in calls]
            statuses = [row.status for row in visible_proposals.filter(
                DepartmentProposal.call_id.in_(scope_ids or [-1])).all()]
            submission_summary = dict(
                total=len(statuses),
                pending=sum(status in ('draft', 'submitted') for status in statuses),
                accepted=sum(status == 'accepted' for status in statuses),
                confirmed=sum(status == 'confirmed' for status in statuses),
                returned=sum(status == 'returned' for status in statuses),
                rejected=sum(status == 'rejected' for status in statuses))
            rows.append(dict(id=memo.id, reference=memo.reference, version=memo.version,
                title=memo.title, year=year, target_campuses=sorted(targets),
                **_campus_memo_fields(campus_call),
                submission_summary=submission_summary,
                status_label='Published' if memo.status == 'released' else memo.status.replace('_', ' ').title(),
                planning_reference_title=memo.planning_reference_title,
                planning_reference_identifier=memo.planning_reference_identifier,
                planning_verified=bool(memo.planning_verified and memo.planning_reference_document),
                has_planning_document=bool(memo.planning_reference_document),
                university_target=memo.university_target,
                call_actions=call_actions,
                periods=[dict(campus=campus_names.get(row.campus_id, 'Campus unavailable'),
                    is_open=bool(row.is_open), opens_at=row.opens_at.isoformat() if row.opens_at else None,
                    deadline_at=row.deadline_at.isoformat() if row.deadline_at else None,
                    commitment=row.campus_commitment, commitment_submitted_at=(
                        row.commitment_submitted_at.isoformat() if row.commitment_submitted_at else None))
                    for row in calls],
                coverage=coverage,
                call_count=len(calls), open_count=sum(bool(row.is_open) for row in calls),
                deadline=(calls[0].deadline_at.isoformat() if calls and calls[0].deadline_at else None),
                url=_record_url('workspaces.annual', 'record', memo.id, tab, year, campus_id)))
        if record_id:
            memo = CallMemorandum.query.filter(CallMemorandum.id == record_id, memo_year == year).first()
            targets = {int(value) for value in (memo.target_campuses or [])
                       if str(value).isdigit()} if memo else set()
            coordinator_cannot_view = (current_user.role == 'coordinator'
                                       and memo is not None and memo.status != 'released')
            campus_not_targeted = (current_user.role != 'coordinator' and campus_id
                                   and targets and campus_id not in targets)
            if memo is None or coordinator_cannot_view or campus_not_targeted:
                return _error('Call not found in this workspace.', 404)
            target_ids = [int(value) for value in (memo.target_campuses or []) if str(value).isdigit()]
            selected_calls = ProposalCall.query.filter_by(memorandum_id=memo.id)
            if campus_id:
                selected_calls = selected_calls.filter_by(campus_id=campus_id)
            periods = selected_calls.order_by(ProposalCall.campus_id).all()
            campus_call = periods[0] if campus_id and periods else None
            call_rows = visible_proposals.filter(
                DepartmentProposal.call_id.in_([period.id for period in periods])).all()
            statuses = [row.status for row in call_rows]
            submission_summary = dict(
                total=len(statuses),
                pending=sum(status in ('draft', 'submitted') for status in statuses),
                accepted=sum(status == 'accepted' for status in statuses),
                confirmed=sum(status == 'confirmed' for status in statuses),
                returned=sum(status == 'returned' for status in statuses),
                rejected=sum(status == 'rejected' for status in statuses))
            call_actions = {}
            if current_user.role == 'director':
                call_actions['edit'] = url_for('hub.call_edit', call_id=memo.id)
            elif current_user.role == 'coordinator' and memo.status == 'released':
                call_actions['open'] = url_for('hub.call_open', call_id=memo.id)
                call_actions['memo_suggestions'] = url_for('hub.campus_memo_suggestions', call_id=memo.id)
                if campus_call:
                    call_actions['commitment'] = url_for('hub.call_commitment', call_id=memo.id)
                    call_actions['submissions'] = url_for('workspaces.annual', tab='submissions',
                        year=year, call_id=campus_call.id)
                    call_actions['public'] = url_for('public.submit', token=campus_call.public_token)
                    if campus_call.is_open:
                        call_actions['close'] = url_for('hub.call_close', call_id=memo.id)
                else:
                    call_actions['initialize'] = url_for('hub.call_initialize', call_id=memo.id)
            document = None
            if memo.document:
                token = docs.make_token('memorandum', memo)
                document = dict(
                    view_url=docs.viewer_url(token, url_for('workspaces.annual',
                        tab='call', year=year, record=memo.id, view='react')),
                    download_url=url_for('hub.document_download', token=token))
            selected = dict(kind='call', id=memo.id, reference=memo.reference,
                version=memo.version, title=memo.title, year=year,
                status_label='Published' if memo.status == 'released' else memo.status.replace('_', ' ').title(),
                target_campuses=[campus_names.get(identity, 'Campus unavailable') for identity in target_ids],
                target_campus_ids=target_ids, call_actions=call_actions,
                **_campus_memo_fields(campus_call),
                planning_reference_title=memo.planning_reference_title,
                planning_reference_identifier=memo.planning_reference_identifier,
                university_target=memo.university_target,
                submission_summary=submission_summary,
                planning_verified=bool(memo.planning_verified),
                released_at=memo.released_at.isoformat() if memo.released_at else None,
                periods=[dict(campus=campus_names.get(row.campus_id, 'Campus unavailable'),
                    is_open=bool(row.is_open), opens_at=row.opens_at.isoformat() if row.opens_at else None,
                    deadline_at=row.deadline_at.isoformat() if row.deadline_at else None,
                    commitment=row.campus_commitment, commitment_submitted_at=(
                        row.commitment_submitted_at.isoformat() if row.commitment_submitted_at else None))
                    for row in periods],
                document=document,
                url=_record_url('workspaces.annual', 'record', memo.id, tab, year, campus_id))

    elif tab == 'submissions':
        proposals = visible_proposals.join(ProposalCall).filter(call_year == year)
        if campus_id:
            proposals = proposals.filter(DepartmentProposal.campus_id == campus_id)
        if call_id:
            proposals = proposals.filter(DepartmentProposal.call_id == call_id)
        proposals = proposals.order_by(DepartmentProposal.id.desc()).all()
        def _review_state(status):
            return {
                'submitted': 'Pending Review', 'draft': 'Draft',
                'accepted': 'Accepted for Consolidation', 'returned': 'Returned',
                'rejected': 'Rejected', 'endorsed': 'Endorsed', 'confirmed': 'Confirmed',
            }.get(status, status.replace('_', ' ').title())

        memberships = tracking.active_memberships([row.id for row in proposals])
        destinations = {}
        if current_user.role == 'coordinator':
            drafts = ProposalMasterlist.query.filter(
                ProposalMasterlist.call_id.in_({row.call_id for row in proposals}),
                ProposalMasterlist.campus_id == campus_id, ProposalMasterlist.status == 'draft')
            for draft in drafts.order_by(ProposalMasterlist.id):
                destinations.setdefault(draft.call_id, []).append(dict(
                    id=draft.id, label=f'{draft.reference} · v{draft.version}'))

        def _next_action(row, status):
            if status == 'draft':
                return 'Open draft'
            if status == 'returned' and row.requires_new_pdf:
                return 'View correction request'
            if status in ('submitted', 'returned'):
                return 'Review submission'
            if status == 'accepted':
                return 'View included proposal' if row.id in memberships else 'Include in masterlist'
            return 'Inspect return' if status == 'rejected' else 'Open record'

        rows = [dict(id=row.id, reference=row.reference, version=row.version,
            title=row.title or row.department_name, department=row.department_name,
            unit=row.department_name, unit_verified=_unit_verified(row),
            campus=campus_names.get(row.campus_id, 'Unassigned'),
            status=row.status.replace('_', ' ').title(), review_state=_review_state(row.status),
            next_action=_next_action(row, row.status), draft_choices=destinations.get(row.call_id, []),
            include=(url_for('hub.proposal_include', proposal_id=row.id)
                     if current_user.role == 'coordinator' and row.status == 'accepted'
                     and row.id not in memberships and tracking.newer_proposal_revision(row) is None else None),
            correction_deadline=tracking.correction_deadline(row).isoformat() if row.return_deadline else None,
            submitted_at=row.submitted_at.isoformat(),
            call_id=row.call_id, url=_record_url('hub.proposal_review', 'proposal_id',
                row.id, tab, year, campus_id, call_id),
            workspace_url=url_for('workspaces.annual', record=row.id, tab=tab,
                year=year, campus_id=campus_id, call_id=call_id, view='react')) for row in proposals]
        filter_counts = {
            'all': len(proposals),
            'pending': sum(row.status == 'submitted' for row in proposals),
            'accepted': sum(row.status in ('accepted', 'confirmed') for row in proposals),
            'returned': sum(row.status == 'returned' for row in proposals),
            'rejected': sum(row.status == 'rejected' for row in proposals),
            'draft': sum(row.status == 'draft' for row in proposals),
        }
        if record_id:
            proposal = next((row for row in proposals if row.id == record_id), None)
            if proposal is None and current_user.role == 'coordinator':
                proposal = DepartmentProposal.query.join(ProposalCall).filter(
                    DepartmentProposal.id == record_id, DepartmentProposal.campus_id == current_user.campus_id,
                    call_year == year).first()
                if proposal and call_id and proposal.call_id != call_id:
                    proposal = None
            if proposal is None:
                return _error('Proposal not found in this workspace.', 404)
            workflow_url = _record_url('hub.proposal_review', 'proposal_id', proposal.id,
                tab, year, campus_id, call_id)
            document = None
            if proposal.document:
                token = docs.make_token('proposal', proposal)
                document = dict(
                    file_url=url_for('hub.document_file', token=token),
                    view_url=docs.viewer_url(token, workflow_url),
                    download_url=url_for('hub.document_download', token=token))
            state = tracking.tracking_state(proposal, now)
            newer = tracking.newer_proposal_revision(proposal) if current_user.role == 'coordinator' else None
            editable_findings = (current_user.role == 'coordinator' and newer is None
                                 and proposal.status in ('submitted', 'returned', 'accepted'))
            editable_decision = editable_findings and proposal.status != 'accepted'
            review = {}
            if editable_findings:
                review['findings'] = url_for('hub.proposal_findings', proposal_id=proposal.id)
            if editable_decision:
                for action in ('accept', 'return', 'reject'):
                    if action == 'accept' and proposal.status == 'returned' and proposal.requires_new_pdf:
                        continue
                    review[action] = url_for(f'hub.proposal_{action}', proposal_id=proposal.id)
            accept_into = None
            if 'accept' in review:
                drafts = ProposalMasterlist.query.filter_by(
                    call_id=proposal.call_id, campus_id=proposal.campus_id, status='draft').limit(2).all()
                if len(drafts) <= 1:
                    target = drafts[0] if drafts else None
                    accept_into = dict(
                        url=url_for('hub.proposal_accept', proposal_id=proposal.id,
                                    include_in=target.id if target else 'new'),
                        call=proposal.call.reference,
                        draft=f'{target.reference} v{target.version}' if target else 'a new masterlist draft')
            findings = proposal.review_findings or {}
            activity_actions = _activity_actions(proposal, proposal.version)
            selected = dict(kind='proposal', id=proposal.id, reference=proposal.reference,
                version=proposal.version, title=proposal.title or proposal.department_name,
                department=proposal.department_name, college=proposal.college,
                proponent=proposal.proponent, email=proposal.email,
                planning_alignment=proposal.planning_alignment,
                campus=campus_names.get(proposal.campus_id, 'Unassigned'),
                submitted_at=proposal.submitted_at.isoformat(), status=proposal.status,
                status_label=proposal.status.replace('_', ' ').title(),
                unit_verified=_unit_verified(proposal), document=document,
                progress=_proposal_progress(proposal),
                return_deadline=(tracking.correction_deadline(proposal).isoformat() if proposal.return_deadline else None),
                requires_new_pdf=bool(proposal.requires_new_pdf),
                review=review, accept_into=accept_into,
                draft_choices=destinations.get(proposal.call_id, []),
                include_action=(url_for('hub.proposal_include', proposal_id=proposal.id)
                    if current_user.role == 'coordinator' and proposal.status == 'accepted'
                    and proposal.id not in memberships and newer is None else None),
                newer_revision_url=(url_for('workspaces.annual', record=newer.id, tab=tab, year=year,
                    call_id=call_id, view='react') if newer else None),
                findings={field: findings.get(field) for field in
                          ('campus_owned', 'complete', 'aligned', 'notes')} if findings else None,
                decision_note=proposal.decision_note, rejection_reason=proposal.rejection_reason,
                workflow=dict(stage=state['stage'], responsible=state['responsible'],
                    waiting_since=state['waiting_since'].isoformat() if state['waiting_since'] else None,
                    next_action=state['next_action'], overdue=state['overdue'],
                    history=[dict(action=item['action'], actor_label=item['actor_label'],
                        created_at=item['created_at'].isoformat() if item['created_at'] else None,
                        version=item['version'], stage=item['stage'], reason=item['reason'])
                        for item in state['history']]),
                **activity_actions,
                url=workflow_url)

    else:
        masterlists = ProposalMasterlist.query.join(ProposalCall).filter(call_year == year)
        if current_user.role == 'coordinator':
            accepted = DepartmentProposal.query.join(ProposalCall).filter(
                DepartmentProposal.campus_id == campus_id, DepartmentProposal.status == 'accepted',
                call_year == year)
            if call_id:
                accepted = accepted.filter(DepartmentProposal.call_id == call_id)
            accepted = accepted.filter(~DepartmentProposal.id.in_(db.session.query(
                ProposalMasterlistItem.proposal_id).join(ProposalMasterlist).filter(
                    ProposalMasterlist.status.in_(('draft', 'endorsed', 'confirmed')))))
            masterlist_options = [dict(id=row.id, call_id=row.call_id, reference=row.reference,
                title=row.title or row.department_name, department=row.department_name,
                unit_verified=_unit_verified(row), version=row.version)
                for row in accepted.order_by(DepartmentProposal.id.desc()).all()
                if tracking.newer_proposal_revision(row) is None]
        if campus_id:
            masterlists = masterlists.filter(ProposalMasterlist.campus_id == campus_id)
        if call_id:
            masterlists = masterlists.filter(ProposalMasterlist.call_id == call_id)
        if current_user.role == 'director':
            # Keep decisions separate from active totals and private revision data.
            decisions = masterlists.filter(ProposalMasterlist.status == 'returned').order_by(
                ProposalMasterlist.id.desc())
            for decision in decisions:
                receipt = dict(id=decision.id, reference=decision.reference, version=decision.version,
                    campus=campus_names.get(decision.campus_id, 'Unassigned'),
                    url=_record_url('workspaces.annual', 'record', decision.id, tab, year, campus_id, call_id))
                returns.append(receipt)
                if record_id == decision.id:
                    selected = dict(receipt, kind='masterlist', status='Returned',
                                    return_note=decision.return_note)
        if current_user.role in ('director', 'admin'):
            masterlists = masterlists.filter(ProposalMasterlist.status.in_(('endorsed', 'confirmed')))
        masterlists = masterlists.order_by(ProposalMasterlist.id.desc()).all()
        rows = [dict(id=row.id, reference=row.reference, version=row.version,
            campus=campus_names.get(row.campus_id, 'Unassigned'),
            status=row.status.replace('_', ' ').title(), item_count=len(_counted_items(row, superseded)),
            unit_coverage=_unit_coverage(row, superseded),
            **_masterlist_update(row),
            endorsed_by=(db.session.get(User, row.endorsed_by_id).name
                         if getattr(row, 'endorsed_by_id', None) and db.session.get(User, row.endorsed_by_id) else '—'),
            endorsed_on=(row.endorsed_at.isoformat() if getattr(row, 'endorsed_at', None) else None),
            call_id=row.call_id, url=_record_url('workspaces.annual', 'record',
                row.id, tab, year, campus_id, call_id)) for row in masterlists]
        if (not record_id and current_user.role == 'coordinator' and
                len(masterlists) == 1 and masterlists[0].status == 'draft'):
            record_id = masterlists[0].id
        if record_id and selected is None:
            masterlist = next((row for row in masterlists if row.id == record_id), None)
            if masterlist is None:
                return _error('Masterlist not found in this workspace.', 404)
            membership_options = [option for option in masterlist_options
                                  if option['call_id'] == masterlist.call_id]
            if current_user.role == 'coordinator' and masterlist.status == 'draft':
                option_ids = {option['id'] for option in membership_options}
                for item in masterlist.items:
                    proposal = item.proposal
                    if proposal and proposal.id not in option_ids:
                        membership_options.append(dict(id=proposal.id, call_id=proposal.call_id,
                            reference=proposal.reference, version=item.proposal_version,
                            title=proposal.title or proposal.department_name,
                            department=proposal.department_name, unit_verified=_unit_verified(proposal),
                            selectable=(proposal.status in ('accepted', 'endorsed')
                                and proposal.call_id == masterlist.call_id
                                and proposal.campus_id == masterlist.campus_id
                                and proposal.version == item.proposal_version
                                and tracking.newer_proposal_revision(proposal) is None)))
            reviewing = current_user.role == 'director' and masterlist.status == 'endorsed'
            readiness = tracking.masterlist_readiness(masterlist)
            duplicate = any(check['key'] == 'duplicate' for check in readiness['checks'])
            coverage = tracking.coverage(masterlist, strict=True)
            missing_ids = {item.proposal_id for item in coverage['missing']}
            back = url_for('workspaces.annual', tab=tab, year=year, record=masterlist.id, call_id=call_id)
            approvals = {item.proposal_id: item for item in
                ApprovalRecord.query.filter_by(masterlist_id=masterlist.id)}
            proposal_items = []
            for item in masterlist.items:
                proposal = item.proposal
                approval = approvals.get(item.proposal_id)
                evidence = None
                document_url = None
                if approval and (approval.document or approval.batch_document_id):
                    token = docs.make_token('coverage', approval)
                    descriptor = approval.document or (approval.batch_document.document
                        if getattr(approval, 'batch_document', None) else None)
                    if not descriptor and approval.batch_document_id:
                        batch = db.session.get(ApprovalDocument, approval.batch_document_id)
                        descriptor = batch.document if batch else None
                    document_url = docs.viewer_url(token, back)
                    evidence = dict(name=(descriptor or {}).get('name', 'Approval document'),
                        file_url=url_for('hub.document_file', token=token),
                        download_url=url_for('hub.document_download', token=token))
                proposal_document = None
                if proposal and proposal.document and proposal.version == item.proposal_version:
                    proposal_token = docs.make_token('proposal', proposal)
                    proposal_document = dict(
                        name=proposal.document.get('name'),
                        view_url=docs.viewer_url(proposal_token, back),
                        download_url=url_for('hub.document_download', token=proposal_token))
                proposal_items.append(dict(proposal_id=item.proposal_id,
                    document=proposal_document,
                    **_activity_actions(proposal, item.proposal_version, masterlist.status == 'confirmed'),
                    reference=proposal.reference if proposal else 'Unavailable',
                    version=item.proposal_version,
                    title=(proposal.title or proposal.department_name) if proposal else 'Proposal unavailable',
                    department=proposal.department_name if proposal else '',
                    status=proposal.status.replace('_', ' ').title() if proposal else 'Unavailable',
                    unit_verified=_unit_verified(proposal) if proposal else False,
                    approval_authority=approval.approving_authority if approval else None,
                    approval_identifier=approval.approval_identifier if approval else None,
                    decision_date=approval.decision_date.isoformat() if approval and approval.decision_date else None,
                    covered_revision=approval.covered_revision if approval else None,
                    batch_document_id=approval.batch_document_id if approval else None,
                    has_approval_record=approval is not None,
                    has_individual_approval_document=bool(approval and approval.document),
                    evidence_url=document_url, evidence=evidence, covered=item.proposal_id not in missing_ids))
            previous = db.session.get(ProposalMasterlist, masterlist.replaces_id) if masterlist.replaces_id else None
            revised = ProposalMasterlist.query.filter_by(replaces_id=masterlist.id).order_by(ProposalMasterlist.version.desc()).first()
            history = tracking.timeline(masterlist.reference) if current_user.role == 'coordinator' else []
            if current_user.role == 'director':
                history = WorkflowAction.query.filter_by(reference=masterlist.reference,
                    version=masterlist.version).filter(WorkflowAction.stage.in_(
                        ('endorsed', 'confirmed', 'returned'))).order_by(WorkflowAction.id.desc()).all()
            blocked = []
            if current_user.role == 'coordinator':
                carried = {item.proposal_id for item in masterlist.items} & superseded
                for proposal in DepartmentProposal.query.filter_by(call_id=masterlist.call_id, campus_id=campus_id):
                    if proposal.id in superseded and proposal.id not in carried:
                        continue
                    newer = tracking.newer_proposal_revision(proposal) if proposal.id in carried else None
                    if newer or proposal.status in ('submitted', 'draft', 'returned', 'rejected'):
                        blocked.append(dict(id=proposal.id, reference=proposal.reference, version=proposal.version,
                            title=proposal.title or proposal.department_name, department=proposal.department_name,
                            reason='Superseded revision — review its current replacement' if newer else
                                f"{proposal.status.replace('_', ' ').title()} — not accepted for consolidation",
                            url=url_for('workspaces.annual', tab='submissions', year=year,
                                call_id=masterlist.call_id, record=newer.id if newer else proposal.id, view='react')))
            for option in membership_options:
                proposal = db.session.get(DepartmentProposal, option['id'])
                if proposal and proposal.document and proposal.version == option['version']:
                    option['document_url'] = docs.viewer_url(docs.make_token('proposal', proposal), back)
            correction = WorkflowAction.query.filter_by(reference=masterlist.reference,
                version=masterlist.version, action='Coordinator correction response').order_by(WorkflowAction.id.desc()).first()
            selected = dict(kind='masterlist', id=masterlist.id, call_id=masterlist.call_id,
                **_masterlist_update(masterlist), unit_coverage=_unit_coverage(masterlist, superseded),
                readiness=readiness, blocked_proposals=blocked,
                revised_id=revised.id if revised else None, previous_id=previous.id if previous else None,
                confirmed_on=masterlist.confirmed_at.isoformat() if masterlist.confirmed_at else None,
                confirmed_by=(db.session.get(User, masterlist.confirmed_by_id).name
                    if masterlist.confirmed_by_id and db.session.get(User, masterlist.confirmed_by_id) else None),
                history=[dict(action=row.action, actor_label=(db.session.get(User, row.actor_id).name
                        if row.actor_id and db.session.get(User, row.actor_id) else row.actor_label), version=row.version,
                    stage=row.stage, reason=row.reason, created_at=row.created_at.isoformat() if row.created_at else None)
                    for row in history],
                membership_options=membership_options,
                requires_correction_response=bool(previous),
                previous_return_note=previous.return_note if previous else None,
                correction_response=correction.reason if correction else None,
                reference=masterlist.reference, version=masterlist.version,
                campus=campus_names.get(masterlist.campus_id, 'Unassigned'),
                status=masterlist.status.replace('_', ' ').title(),
                endorsed_by=(db.session.get(User, masterlist.endorsed_by_id).name
                             if masterlist.endorsed_by_id and db.session.get(User, masterlist.endorsed_by_id) else '—'),
                endorsed_on=masterlist.endorsed_at.isoformat() if masterlist.endorsed_at else None,
                return_note=masterlist.return_note, confirmation_reference=masterlist.confirmation_reference,
                items=proposal_items,
                coverage=dict(covered=coverage['covered'], total=coverage['total']),
                shared_documents=[dict(id=row.id, reference=row.reference) for row in
                    ApprovalDocument.query.order_by(ApprovalDocument.id.desc())] if reviewing else [],
                masterlist_actions=dict(
                    items=(url_for('hub.masterlist_items', masterlist_id=masterlist.id)
                        if current_user.role == 'coordinator' and masterlist.status == 'draft' else None),
                    endorse=(url_for('hub.masterlist_endorse', masterlist_id=masterlist.id)
                        if current_user.role == 'coordinator' and masterlist.status == 'draft' else None),
                    revise=(url_for('hub.masterlist_revise', masterlist_id=masterlist.id)
                        if current_user.role == 'coordinator' and masterlist.status == 'returned' else None),
                    return_masterlist=(url_for('hub.masterlist_return', masterlist_id=masterlist.id)
                        if reviewing else None),
                    confirm=(url_for('hub.confirm_approval', masterlist_id=masterlist.id)
                        if reviewing and coverage['complete'] and not duplicate else None),
                    shared_document=(url_for('hub.approval_document', masterlist_id=masterlist.id)
                        if reviewing else None),
                    approval_suggestions=(url_for('hub.approval_suggestions', masterlist_id=masterlist.id)
                        if reviewing else None),
                    group_approval=(url_for('hub.approval_group', masterlist_id=masterlist.id)
                        if reviewing else None),
                    record_approval=(url_for('hub.approval_record', masterlist_id=masterlist.id)
                        if reviewing else None)),
                url=_record_url('workspaces.annual', 'record', masterlist.id,
                    tab, year, campus_id, call_id))

    masterlist_scope = ProposalMasterlist.query.join(ProposalCall).filter(call_year == year)
    if campus_id:
        masterlist_scope = masterlist_scope.filter(ProposalMasterlist.campus_id == campus_id)
    submission_scope = visible_proposals.join(ProposalCall).filter(call_year == year)
    if campus_id:
        submission_scope = submission_scope.filter(DepartmentProposal.campus_id == campus_id)
    if call_id:
        submission_scope = submission_scope.filter(DepartmentProposal.call_id == call_id)
        masterlist_scope = masterlist_scope.filter(ProposalMasterlist.call_id == call_id)
    if current_user.role != 'coordinator':
        masterlist_scope = masterlist_scope.filter(ProposalMasterlist.status.in_(('endorsed', 'confirmed')))
    masterlist_rows = masterlist_scope.all()
    masterlist_counts = {status: sum(row.status == status for row in masterlist_rows)
                         for status in ('draft', 'endorsed', 'returned', 'confirmed')}
    cycle_years = []
    reporting_deadline = None
    next_annual_call = None
    if current_user.role in ('director', 'admin') and tab in ('call', 'masterlist'):
        existing_years = {
            int(value) for value, in db.session.query(memo_year).distinct() if value is not None
        }
        current_year = local_now().year
        available_years = existing_years | {year, current_year, current_year + 1}
        if tab == 'call' and current_user.role == 'director':
            next_annual_call = tracking.next_annual_call(year, existing_years=existing_years,
                published=any(row['status_label'] == 'Published' for row in rows))
            if next_annual_call:
                available_years.add(next_annual_call['year'])
        cycle_years = sorted(available_years, reverse=True)
        reporting_deadline = deadline_for(campus_id, year)['label']

    if current_user.role == 'coordinator':
        years = {int(value) for value, in db.session.query(call_year).select_from(ProposalCall)
                 .filter(ProposalCall.campus_id == campus_id).distinct() if value is not None}
        cycle_years = sorted(years | {year, now.year, now.year + 1}, reverse=True)
    response = jsonify(role=current_user.role,
        cycle_years=cycle_years, reporting_deadline=reporting_deadline,
        next_annual_call=next_annual_call,
        masterlist_counts=masterlist_counts, masterlist_total=len(masterlist_rows),
        submission_total=submission_scope.count(),
        scope=dict(campus_id=campus_id,
            campus_name=(Campus.query.filter_by(id=campus_id).with_entities(Campus.name).scalar()
                         if campus_id else None)),
        year=year, tab=tab, call_id=call_id, record=record_id,
        rows=rows, selected=selected, filter_counts=filter_counts,
        campuses=campuses, call_options=call_options,
        masterlist_options=masterlist_options, returns=returns,
        actions=dict(new_call=call_form,
            create_masterlist=url_for('hub.masterlists') if current_user.role == 'coordinator' else None,
            submissions=_scope_query('workspaces.annual', 'submissions', year, campus_id),
            masterlists=_scope_query('workspaces.annual', 'masterlist', year, campus_id),
            calls=_scope_query('workspaces.annual', 'call', year, campus_id)))
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Vary'] = 'Cookie'
    return response


def _masterlist_update(masterlist):
    action = WorkflowAction.query.filter_by(reference=masterlist.reference,
        version=masterlist.version).order_by(WorkflowAction.created_at.desc(), WorkflowAction.id.desc()).first()
    actor = db.session.get(User, action.actor_id) if action and action.actor_id else None
    return dict(updated_by=actor.name if actor else action.actor_label if action else 'Not recorded',
                updated_on=(action.created_at.isoformat() + 'Z' if action and action.created_at else None))


def _unit_verified(proposal):
    # Older accepted drafts may predate automatic verification.
    return bool(proposal and (proposal.unit_verified or
                (proposal.status == 'accepted' and proposal.department_name.strip())))


def _activity_actions(proposal, version, confirmed=True):
    from sqlalchemy.orm import joinedload
    if (not confirmed or current_user.role != 'coordinator' or not proposal
            or proposal.campus_id != current_user.campus_id or proposal.status != 'confirmed'
            or proposal.version != version):
        return dict(activities=[], activity_url=None, activity_label=None, prepare_activity=None)
    links = HubActivityLink.query.options(joinedload(HubActivityLink.event)).filter_by(
        proposal_id=proposal.id, proposal_version=version, campus_id=proposal.campus_id
    ).order_by(HubActivityLink.id.desc()).all()
    activities = []
    for link in links:
        event = link.event
        if not event or event.campus_id != proposal.campus_id:
            continue
        label = {'draft': 'Resume draft', 'approved': 'View published activity',
                 'cancelled': 'View cancelled activity'}.get(event.lifecycle_status, 'View activity')
        activities.append(dict(title=event.title, reference=link.reference, label=label,
            status=event.lifecycle_status, url=url_for('workspaces.activities',
                year=event.date.year, record=event.id, view='react')))
    activities.sort(key=lambda row: row['status'] != 'draft')
    posted = any(activity['status'] == 'approved' for activity in activities)
    return dict(activities=activities, activity_url=activities[0]['url'] if activities else None,
                activity_label=activities[0]['label'] if activities else None,
                prepare_activity=None if posted else url_for('hub.activity_start'),
                compose_url=None if posted else url_for('workspaces.activities', year=tracking.cycle_for(proposal.call),
                                    compose=proposal.id, revision=version))


def _counted_items(masterlist, superseded):
    if masterlist.status != 'draft':
        return masterlist.items
    return [item for item in masterlist.items if item.proposal_id not in superseded]


def _unit_counts(masterlist, superseded):
    units = {}
    for item in _counted_items(masterlist, superseded):
        proposal = item.proposal
        key = (proposal.unit_id or proposal.department_name.casefold()) if proposal else f'missing-{item.id}'
        units.setdefault(key, []).append(_unit_verified(proposal))
    return sum(all(values) for values in units.values()), len(units)


def _unit_coverage(masterlist, superseded):
    verified, total = _unit_counts(masterlist, superseded)
    return f"{verified} / {total} units verified"


def _campus_memo_fields(call):
    if current_user.role != 'coordinator' or not call:
        return {}
    return dict(received_memorandum=bool(call.received_memorandum),
                campus_memo_name=(call.campus_memorandum or {}).get('name'))
