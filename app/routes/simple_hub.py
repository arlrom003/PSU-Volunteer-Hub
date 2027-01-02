"""Staff routes for proposal intake, masterlists and approval confirmation."""
from datetime import date, datetime, timedelta
from functools import wraps
from pathlib import Path

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect, render_template,
                   request, url_for)
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import BadRequest, Conflict

from app.models import db
from app.models.event import Attendance, Campus, Event, Registration
from app.models.notification import notify_campus_coordinators, notify_directors, workflow_message
from app.models.simple_hub import (ActivityEvidenceDecision, ApprovalDocument, CallMemorandum,
                                   ProposalCall, DepartmentProposal, ImplementingUnit,
                                   ProposalMasterlist, ProposalMasterlistItem, ProposalUnitReview,
                                   ApprovalRecord, HubActivityLink)
from app.services import hub_activity
from app.services import hub_documents as docs
from app.services import hub_tracking as tracking
from app.services.activity_workflow import local_now
from app.services.activity_workflow import save_document
from app.utils.decorators import role_required, roles_required

hub_bp = Blueprint('hub', __name__, url_prefix='/hub')


def _campus_scope():
    if current_user.role == 'coordinator':
        if not current_user.campus_id:
            abort(403)
        return current_user.campus_id
    if current_user.role in ('director', 'admin'):
        return None
    abort(403)


def _owned(model, record_id, campus_field='campus_id'):
    row = db.session.get(model, record_id)
    if row is None:
        abort(404)
    campus_id = _campus_scope()
    if campus_id is not None:
        if isinstance(row, CallMemorandum):
            if current_user.role == 'coordinator' and row.status != 'released':
                abort(404)
            if (current_user.role != 'coordinator' and row.target_campuses
                    and campus_id not in row.target_campuses):
                abort(403)
        elif getattr(row, campus_field, None) != campus_id:
            abort(403)
    return row


def _reference(model, prefix, year):
    return tracking.next_reference(model, prefix, year=year)


def _parse_datetime(value, field):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        abort(400, description=f'Enter a valid {field}.')


def _parse_date(value, field):
    if not value:
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        abort(400, description=f'Enter a valid {field} in YYYY-MM-DD format.')


def _positive_int(value, field):
    try:
        number = int(value)
    except (TypeError, ValueError):
        abort(400, description=f'Enter a positive whole number for {field}.')
    if number < 1:
        abort(400, description=f'Enter a positive whole number for {field}.')
    return number


def _planning_state(memo):
    """Display-only comparison. Neither the target nor a commitment is changed here."""
    calls = ProposalCall.query.filter_by(memorandum_id=memo.id).all()
    recorded = [row.campus_commitment for row in calls
                if row.campus_commitment is not None and row.campus_commitment > 0]
    total = sum(recorded)
    target = memo.university_target if memo.university_target and memo.university_target > 0 else None
    unrecorded = []
    for row in calls:
        if row.campus_commitment is not None and row.campus_commitment > 0:
            continue
        campus = db.session.get(Campus, row.campus_id)
        unrecorded.append(campus.name if campus else f'Campus {row.campus_id}')
    return dict(year=tracking.memo_cycle(memo), target=target, total=total, unrecorded=unrecorded,
                remaining=(target - total) if target is not None else None,
                overachievement=(total - target) if target is not None and total > target else 0,
                reference_configured=bool(memo.planning_reference_id
                                          and memo.planning_reference_document))


def _approval_coverage(masterlist):
    """Every included revision needs authority, identifier, date, document and revision."""
    items = masterlist.items or []
    records = {row.proposal_id: row for row in ApprovalRecord.query.filter_by(
        masterlist_id=masterlist.id).all()}
    missing = []
    for item in items:
        record = records.get(item.proposal_id)
        reasons = []
        if record is None:
            missing.append((item, ['Approval evidence']))
            continue
        if not record.approving_authority:
            reasons.append('Approving authority')
        if not record.approval_identifier:
            reasons.append('Approval identifier')
        if not record.decision_date:
            reasons.append('Decision date')
        if not (record.document or record.batch_document_id):
            reasons.append('Supporting document')
        if record.covered_revision != item.proposal_version:
            reasons.append('Covered revision')
        if reasons:
            missing.append((item, reasons))
    return dict(total=len(items), covered=len(items) - len(missing),
                complete=bool(items) and not missing, missing=missing)


def _current_revisions(proposals):
    """A superseded revision cannot be selected for a masterlist."""
    if not proposals:
        return []
    if any(tracking.has_negative_findings(proposal) for proposal in proposals):
        abort(409, description='Resolve negative findings in Submissions before including a proposal.')
    receipts = {proposal.receipt_token for proposal in proposals}
    latest = dict(db.session.query(DepartmentProposal.receipt_token,
        db.func.max(DepartmentProposal.version)).filter(
        DepartmentProposal.receipt_token.in_(receipts)).group_by(
        DepartmentProposal.receipt_token).all())
    if any(proposal.version != latest[proposal.receipt_token] for proposal in proposals):
        abort(409, description='A newer proposal revision exists. Select the latest accepted revision.')
    return proposals


def _tri_state(value):
    return True if value == 'yes' else (False if value == 'no' else None)


def _verified_unit(proposal):
    """Resolve the submitted unit to a catalogue row, cataloguing it only on verification.

    Free-text submissions carry no unit_id. Confirming campus ownership and
    completeness is the Coordinator's verification, so the named unit is added
    to the campus directory once and linked to this proposal.
    """
    if proposal.unit_id:
        return proposal.unit_id
    name = (proposal.raw_unit_name or proposal.department_name or '').strip()[:150]
    if not name:
        return None
    unit = ImplementingUnit.query.filter(
        ImplementingUnit.campus_id == proposal.campus_id,
        db.func.lower(ImplementingUnit.name) == name.lower()).first()
    if unit is None:
        unit = ImplementingUnit(campus_id=proposal.campus_id,
                                kind='department' if proposal.department else 'other',
                                name=name, is_verified=True,
                                source='Coordinator verification',
                                created_by_id=current_user.id)
        db.session.add(unit)
        db.session.flush()
    else:
        unit.is_verified = True
        unit.source = unit.source or 'Coordinator verification'
    proposal.unit_id = unit.id
    proposal.uncatalogued = False
    return unit.id


def _record_findings(proposal, form):
    """Persist the Coordinator's campus-ownership, completeness and alignment decision."""
    fields = ('campus_owned', 'complete', 'aligned')
    if not any(form.get('finding_' + key) for key in fields):
        return
    values = {key: _tri_state(form.get('finding_' + key)) for key in fields}
    if any(value is None for value in values.values()):
        abort(400, description='Record campus ownership, completeness and alignment findings.')
    verified_unit_id = (_verified_unit(proposal)
                        if values['campus_owned'] and values['complete'] else None)
    proposal.review_findings = dict(values, notes=(form.get('finding_notes') or '').strip()[:2000])
    proposal.unit_verified = bool(verified_unit_id) or (proposal.status == 'accepted' and bool(_verified_unit(proposal)))
    review = ProposalUnitReview.query.filter_by(proposal_id=proposal.id).first()
    if review is None:
        review = ProposalUnitReview(proposal_id=proposal.id, reviewer_id=current_user.id)
        db.session.add(review)
    review.campus_owned = values['campus_owned']
    review.complete = values['complete']
    review.aligned = values['aligned']
    review.notes = proposal.review_findings['notes'] or None
    review.verified_unit_id = verified_unit_id
    review.uncatalogued_unverified = bool(proposal.uncatalogued or not verified_unit_id)


def _create_masterlist_revision(previous):
    """Create the replacement batch before it can be endorsed again."""
    existing = ProposalMasterlist.query.filter_by(reference=previous.reference,
                                                  version=previous.version + 1).first()
    if existing:
        return existing
    revised = ProposalMasterlist(reference=previous.reference, version=previous.version + 1,
                                 call_id=previous.call_id, campus_id=previous.campus_id,
                                 replaces_id=previous.id)
    db.session.add(revised)
    db.session.flush()
    conflicts = tracking.active_memberships([item.proposal_id for item in previous.items], previous.id)
    for item in previous.items:
        if item.proposal_id in conflicts:
            owner = db.session.get(ProposalMasterlist, conflicts[item.proposal_id])
            proposal = item.proposal
            if (owner.status == 'confirmed' and owner.call_id == previous.call_id
                    and owner.campus_id == previous.campus_id and proposal.status == 'endorsed'
                    and any(row.proposal_id == proposal.id and row.proposal_version == proposal.version
                            for row in owner.items)):
                proposal.status = 'confirmed'
                tracking.record_action(proposal.reference, proposal.version, 'confirmed',
                    f'Restored existing confirmation from {owner.reference} after duplicate return',
                    actor_id=current_user.id)
            continue
        db.session.add(ProposalMasterlistItem(masterlist_id=revised.id,
                                              proposal_id=item.proposal_id,
                                              proposal_version=item.proposal_version))
    tracking.record_action(revised.reference, revised.version, 'draft',
                           'Created revised masterlist', reason=previous.return_note,
                           actor_id=current_user.id)
    return revised


def _incomplete_activities(campus_id):
    """Derived queue: ended, published activities with missing attendance or evidence."""
    from app.services import hub_reports
    now = local_now()
    rows = Event.query.filter(Event.campus_id == campus_id,
                              Event.lifecycle_status == 'approved',
                              Event.end_date.isnot(None), Event.end_date <= now).all()
    result = []
    for event in rows:
        reasons = []
        missing_attendance = db.session.query(Registration).filter(
            Registration.event_id == event.id, Registration.status != 'cancelled',
            ~db.session.query(Attendance).filter(
                Attendance.registration_id == Registration.id).exists()).count()
        if missing_attendance:
            reasons.append('Attendance not recorded')
        required = ActivityEvidenceDecision.query.filter_by(activity_id=event.id,
                                                            status='required').all()
        missing_forms = [hub_reports.FORM_LABELS.get(row.kind, row.kind)
                         for row in required if row.kind in hub_reports.FORM_KINDS and not row.document]
        if missing_forms:
            reasons.append('Required evidence: ' + ', '.join(missing_forms))
        elif not required and not hub_reports.evidence_count(event.id):
            reasons.append('Required evidence not recorded')
        if reasons:
            result.append(dict(event=event, reasons=reasons))
    return result


@hub_bp.route('/calls')
@login_required
@roles_required('director', 'admin', 'coordinator')
def calls():
    _campus_scope()
    return redirect(url_for('workspaces.annual', tab='call', year=request.args.get('year')))


def _call_form_values(memo, form, errors):
    """Apply annual planning fields without inventing a reference document or id."""
    title = (form.get('title') or '').strip()[:200]
    try:
        year = int(form.get('year') or (tracking.memo_cycle(memo) if memo else local_now().year))
    except (TypeError, ValueError):
        year = None
    if not title:
        errors['title'] = 'Enter a call title.'
    if not year or not 2000 <= year <= 2100:
        errors['year'] = 'Enter a valid call year.'
    campus_ids = [row.id for row in Campus.query.order_by(Campus.id).all()]
    # The call memorandum upload was removed from this workflow. Keep the
    # legacy NOT NULL JSON column empty for newly created calls.
    document = memo.document if memo else {}
    planning_document = memo.planning_reference_document if memo else None
    agenda_file = request.files.get('planning_reference_document')
    target_raw = (form.get('university_target') or '').strip()
    target = None
    try:
        target = _positive_int(target_raw, 'university target')
    except Exception:
        errors['university_target'] = 'Enter a positive whole number for university target.'
    identifier = (form.get('planning_reference_id') or '').strip()[:120] or None
    if not errors and agenda_file and agenda_file.filename:
        try:
            planning_document, _ = save_document(agenda_file)
        except ValueError as exc:
            errors['planning_reference_document'] = str(exc)
    return dict(title=title, year=year, target_campuses=campus_ids, document=document,
                planning_reference=(form.get('planning_reference_title') or 'Extension Agenda').strip()[:200],
                planning_reference_id=identifier, planning_reference_document=planning_document,
                university_target=target,
                planning_verified=bool(identifier and planning_document))


def _ensure_campus_call(memo, campus_id):
    call = ProposalCall.query.filter_by(memorandum_id=memo.id, campus_id=campus_id).first()
    if call:
        return call
    import secrets
    reference = _reference(ProposalCall, 'CALL', tracking.memo_cycle(memo))
    call = ProposalCall.query.filter_by(memorandum_id=memo.id, campus_id=campus_id).with_for_update().first()
    if call:
        return call
    call = ProposalCall(reference=reference, memorandum_id=memo.id, campus_id=campus_id,
                        public_token=secrets.token_urlsafe(24), created_by_id=current_user.id)
    db.session.add(call)
    db.session.flush()
    return call


def _publish_call(memo):
    """Publish a draft once and notify coordinators at every campus."""
    if memo.status != 'draft':
        return False
    memo.target_campuses = [row.id for row in Campus.query.order_by(Campus.id).all()]
    memo.status = 'released'
    memo.released_at = datetime.utcnow()
    memo.released_by_id = current_user.id
    tracking.record_action(memo.reference, memo.version, 'released',
                           'Published annual call to all campuses', actor_id=current_user.id)
    for campus_id in memo.target_campuses:
        _ensure_campus_call(memo, campus_id)
        notify_campus_coordinators(campus_id, 'Annual call published', memo.title,
                                   'call', commit=False)
    return True


@hub_bp.route('/calls/new', methods=['GET', 'POST'])
@login_required
@role_required('director')
def call_new():
    year = request.args.get('year', local_now().year, type=int)
    if request.method == 'GET':
        existing = CallMemorandum.query.filter(tracking.memorandum_year() == year).first()
        if existing:
            return redirect(url_for('hub.call_edit', call_id=existing.id))
    errors = {}
    if request.method == 'POST':
        try:
            year = int(request.form.get('year') or local_now().year)
        except ValueError:
            year = 0
        if not 2000 <= year <= 2100:
            abort(400, description='Enter a valid call year.')
        reference = _reference(CallMemorandum, 'MEM', year)
        if CallMemorandum.query.filter(tracking.memorandum_year() == year).with_for_update().first():
            abort(409, description='The annual call already exists. Edit it instead of creating another.')
        values = _call_form_values(None, request.form, errors)
        if not errors:
            memo = CallMemorandum(reference=reference, **values)
            db.session.add(memo)
            db.session.flush()
            tracking.record_action(memo.reference, memo.version, 'draft', 'Created annual call')
            _publish_call(memo)
            db.session.commit()
            flash('Annual call published. Coordinators at all campuses have been notified.', 'success')
            return _call_saved(memo)
        if request.accept_mimetypes.best == 'application/json':
            return jsonify(errors=errors), 400
    return render_template('hub/call_form.html', errors=errors, memo=None,
                           campuses=Campus.query.order_by(Campus.name).all(),
                           values=request.form.to_dict(flat=False) or {'year': [str(year)]})


@hub_bp.route('/calls/<int:call_id>/edit', methods=['GET', 'POST'])
@login_required
@role_required('director')
def call_edit(call_id):
    memo = _owned(CallMemorandum, call_id)
    errors = {}
    if request.method == 'POST':
        values = _call_form_values(memo, request.form, errors)
        if not errors:
            is_draft = memo.status == 'draft'
            for key, value in values.items():
                setattr(memo, key, value)
            memo.year = values['year']
            tracking.record_action(memo.reference, memo.version, memo.status,
                                   'Edited annual call details', actor_id=current_user.id)
            published = _publish_call(memo) if is_draft else False
            db.session.commit()
            flash('Annual call published. Coordinators at all campuses have been notified.'
                  if published else 'Annual call updated in place.', 'success')
            return _call_saved(memo)
        if request.accept_mimetypes.best == 'application/json':
            return jsonify(errors=errors), 400
    stored = dict(title=[memo.title], year=[str(tracking.memo_cycle(memo))],
                  planning_reference_title=[memo.planning_reference or 'Extension Agenda'],
                  planning_reference_id=[memo.planning_reference_id or ''],
                  university_target=[str(memo.university_target or '')])
    return render_template('hub/call_form.html', errors=errors, memo=memo,
                           campuses=Campus.query.order_by(Campus.name).all(),
                           values=request.form.to_dict(flat=False)
                           if request.method == 'POST' else stored)


def _call_saved(memo):
    if request.accept_mimetypes.best == 'application/json':
        return jsonify(redirect_url=url_for('workspaces.annual', tab='call', year=tracking.memo_cycle(memo), record=memo.id))
    return redirect(url_for('hub.call_detail', call_id=memo.id))


@hub_bp.route('/calls/<int:call_id>/target', methods=['POST'])
@login_required
@role_required('director')
def call_target(call_id):
    memo = _owned(CallMemorandum, call_id)
    memo.university_target = _positive_int(request.form.get('university_target'),
                                           'university target')
    tracking.record_action(memo.reference, memo.version, 'draft',
                           'Recorded university activity target', actor_id=current_user.id)
    db.session.commit()
    flash('University activity target saved.', 'success')
    return _call_saved(memo)


@hub_bp.route('/calls/<int:call_id>/commitment', methods=['POST'])
@login_required
@role_required('coordinator')
def call_commitment(call_id):
    memo = _owned(CallMemorandum, call_id)
    if memo.status != 'released':
        abort(409, description='The Director has not released this call yet.')
    call = ProposalCall.query.filter_by(memorandum_id=memo.id,
                                        campus_id=_campus_scope()).first_or_404()
    call.campus_commitment = _positive_int(request.form.get('campus_commitment'),
                                           'campus commitment')
    if request.form.get('received_memorandum') == '1':
        call.received_memorandum = True
    file = request.files.get('campus_memorandum')
    if file and file.filename:
        try:
            call.campus_memorandum, _ = save_document(file)
        except ValueError as exc:
            abort(400, description=str(exc))
    call.commitment_submitted_at = datetime.utcnow()
    tracking.record_action(call.reference, call.version, 'scheduled',
                           'Recorded campus commitment', actor_id=current_user.id)
    db.session.commit()
    flash('Campus commitment saved.', 'success')
    return _call_saved(memo)


@hub_bp.route('/calls/<int:call_id>')
@login_required
@roles_required('director', 'admin', 'coordinator')
def call_detail(call_id):
    memo = _owned(CallMemorandum, call_id)
    return redirect(url_for('workspaces.annual', tab='call', year=tracking.memo_cycle(memo),
                            record=memo.id, view='react'))


@hub_bp.route('/calls/<int:call_id>/release', methods=['POST'])
@login_required
@role_required('director')
def call_release(call_id):
    memo = db.session.get(CallMemorandum, call_id) or abort(404)
    if not _publish_call(memo):
        abort(409, description='This memorandum is already released.')
    db.session.commit()
    flash('Annual call published. Coordinators at all campuses have been notified.', 'success')
    return _call_saved(memo)


@hub_bp.route('/calls/<int:call_id>/initialize', methods=['POST'])
@login_required
@role_required('coordinator')
def call_initialize(call_id):
    memo = _owned(CallMemorandum, call_id)
    if memo.status != 'released':
        abort(409, description='The Director has not released this call yet.')
    _ensure_campus_call(memo, _campus_scope())
    db.session.commit()
    return _call_saved(memo)


@hub_bp.post('/calls/planning-suggestions')
@login_required
@role_required('director')
def planning_suggestions():
    upload = request.files.get('planning_reference_document')
    if not upload or not upload.filename.lower().endswith(('.pdf', '.docx')):
        abort(400, description='Choose a PDF or DOCX planning document.')
    if upload.stream.seek(0, 2) > 10 * 1024 * 1024:
        abort(413, description='Choose a document up to 10 MB.')
    upload.stream.seek(0)
    return jsonify(values=docs.planning_values(upload)), 200, {'Cache-Control': 'no-store'}


@hub_bp.post('/calls/<int:call_id>/memo-suggestions')
@login_required
@role_required('coordinator')
def campus_memo_suggestions(call_id):
    _owned(CallMemorandum, call_id)
    upload = request.files.get('campus_memorandum')
    if not upload or not upload.filename.lower().endswith('.pdf'):
        abort(400, description='Choose a campus memorandum PDF.')
    if upload.stream.seek(0, 2) > 10 * 1024 * 1024:
        abort(413, description='Choose a PDF up to 10 MB.')
    upload.stream.seek(0)
    fields = docs.pdf_label_values(upload.stream, {
        'submission period (days)': 'close_in_days',
        'campus commitment': 'campus_commitment',
        'campus commitment (activities)': 'campus_commitment',
    }, 9)
    values = {key: int(value) for key, value in fields.items()
              if value.isascii() and value.isdecimal() and 0 < int(value)
              and (key != 'close_in_days' or int(value) <= 365)}
    return jsonify(values=values), 200, {'Cache-Control': 'no-store'}


@hub_bp.route('/calls/<int:call_id>/open', methods=['GET', 'POST'])
@login_required
@role_required('coordinator')
def call_open(call_id):
    memo = _owned(CallMemorandum, call_id)
    if memo.status != 'released':
        abort(409, description='The Director has not released this call yet.')
    campus_id = _campus_scope()
    call = ProposalCall.query.filter_by(memorandum_id=memo.id, campus_id=campus_id).first()
    errors = {}
    if request.method == 'POST':
        opening = not (call and call.is_open and call.deadline_at and call.deadline_at > datetime.utcnow())
        confirmed = request.form.get('memo_confirmed') == '1'
        if (opening or not call.received_memorandum) and not confirmed:
            errors['memo_confirmed'] = 'Confirm receipt of the university memorandum and issuance of the campus memorandum.'
        days_raw = (request.form.get('close_in_days') or '').strip()
        if days_raw:
            try:
                days = _positive_int(days_raw, 'days until close')
                if days > 365:
                    raise BadRequest()
            except BadRequest:
                errors['close_in_days'] = 'Enter 1 to 365 days until close.'
                days = None
            now = datetime.utcnow()
            opens_at = now if opening else call.opens_at
            deadline = now + timedelta(days=days) if days else None
        elif not opening:
            opens_at, deadline = call.opens_at, call.deadline_at
        elif request.form.get('opens_at') or request.form.get('deadline_at'):
            opens_at = _parse_datetime(request.form.get('opens_at'), 'opening time')
            deadline = _parse_datetime(request.form.get('deadline_at'), 'deadline')
        else:
            opens_at = deadline = None
            errors['close_in_days'] = 'Choose how many days the campus call stays open.'
        commitment_raw = (request.form.get('campus_commitment') or '').strip()
        commitment = None
        if commitment_raw:
            try:
                commitment = _positive_int(commitment_raw, 'campus commitment')
            except BadRequest:
                errors['campus_commitment'] = 'Enter a positive whole number for campus commitment.'
        if not opens_at or not deadline or deadline <= opens_at:
            if 'close_in_days' not in errors:
                errors['close_in_days'] = 'Choose a closing period after the opening time.'
        attachment = request.files.get('campus_memorandum')
        memorandum = None
        if not errors and attachment and attachment.filename:
            try:
                memorandum, _ = save_document(attachment)
            except ValueError as exc:
                errors['campus_memorandum'] = str(exc)
        if not errors:
            if call is None:
                import secrets
                call = ProposalCall(reference=_reference(ProposalCall, 'CALL', tracking.memo_cycle(memo)),
                                    memorandum_id=memo.id, campus_id=campus_id,
                                    public_token=secrets.token_urlsafe(24),
                                    created_by_id=current_user.id)
                db.session.add(call)
                tracking.record_action(call.reference, call.version, 'scheduled',
                                       'Opened campus submission period')
            if confirmed:
                call.received_memorandum = True
                tracking.record_action(call.reference, call.version, 'scheduled',
                                       'Received university memorandum and issued campus memorandum',
                                       actor_id=current_user.id)
            if memorandum:
                call.campus_memorandum = memorandum
            call.opens_at = opens_at
            call.deadline_at = deadline
            call.is_open = True
            if commitment is not None:
                call.campus_commitment = commitment
                call.commitment_submitted_at = datetime.utcnow()
                tracking.record_action(call.reference, call.version, 'scheduled',
                                       'Recorded campus commitment', actor_id=current_user.id)
            tracking.record_action(call.reference, call.version, 'open',
                                   'Submission period opened', actor_id=current_user.id)
            db.session.commit()
            flash('Campus submission period is open. Share the public link.', 'success')
            return _call_saved(memo)
        if request.accept_mimetypes.best == 'application/json':
            return jsonify(errors=errors), 400
    return render_template('hub/call_open.html', memo=memo, call=call, errors=errors,
                           planning=_planning_state(memo),
                           values=request.form.to_dict(), public_url=url_for(
                               'public.submit', token=call.public_token, _external=True)
                           if call else None)


@hub_bp.route('/calls/<int:call_id>/close', methods=['POST'])
@login_required
@role_required('coordinator')
def call_close(call_id):
    memo = _owned(CallMemorandum, call_id)
    call = ProposalCall.query.filter_by(memorandum_id=memo.id,
                                        campus_id=_campus_scope()).first_or_404()
    if not call.is_open:
        abort(409, description='This submission period is already closed.')
    call.is_open = False
    tracking.record_action(call.reference, call.version, 'closed', 'Submission period closed',
                           actor_id=current_user.id)
    db.session.commit()
    flash('Submission period closed. Review the submissions.', 'success')
    if request.accept_mimetypes.best == 'application/json':
        return _call_saved(memo)
    return redirect(url_for('hub.proposals', call_id=call.id))


@hub_bp.route('/proposals')
@login_required
@roles_required('coordinator', 'director', 'admin')
def proposals():
    call_id = request.args.get('call_id', type=int)
    campus_id = _campus_scope()
    call = ProposalCall.query.filter_by(id=call_id, campus_id=campus_id).first() if call_id else None
    year = request.args.get('year')
    if not year and call:
        year = tracking.cycle_for(call)
    return redirect(url_for('workspaces.annual', tab='submissions', year=year, call_id=call_id))


@hub_bp.route('/proposals/<int:proposal_id>')
@login_required
@roles_required('coordinator', 'director', 'admin')
def proposal_review(proposal_id):
    proposal = _owned(DepartmentProposal, proposal_id)
    if current_user.role in ('director', 'admin') and proposal.status not in ('endorsed', 'confirmed'):
        abort(403)
    return redirect(url_for('workspaces.annual', tab='submissions', year=tracking.cycle_for(proposal.call),
                            call_id=proposal.call_id, record=proposal.id, view='react'))


def _review_wants_json():
    accepts = request.accept_mimetypes
    return accepts['application/json'] > accepts['text/html']


def _review_feedback(handler):
    @wraps(handler)
    def wrapped(*args, **kwargs):
        try:
            return handler(*args, **kwargs)
        except (BadRequest, Conflict) as error:
            if not _review_wants_json():
                raise
            db.session.rollback()
            return jsonify(error=error.description), error.code
    return wrapped


def _reviewed_proposal(proposal_id):
    proposal = _owned(DepartmentProposal, proposal_id)
    if tracking.newer_proposal_revision(proposal):
        abort(409, description='A newer proposal revision was submitted. Open it to continue the review.')
    return proposal


@hub_bp.route('/proposals/<int:proposal_id>/accept', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def proposal_accept(proposal_id):
    combined = 'include_in' in request.args
    if combined:
        tracking.reserve_sqlite_writer()
    proposal = _reviewed_proposal(proposal_id)
    if combined:
        db.session.refresh(proposal, with_for_update=True)
        if not all(request.form.get('finding_' + key) for key in ('campus_owned', 'complete', 'aligned')):
            abort(400, description='Complete all three review findings before accepting.')

    if proposal.status == 'returned' and proposal.requires_new_pdf:
        abort(409, description='Wait for the department to submit the replacement PDF, then review the new revision.')
    if proposal.status not in ('submitted', 'returned'):
        abort(409, description='Only submitted or returned proposals can be accepted.')
    keys = ('campus_owned', 'complete', 'aligned')
    if (any(request.form.get('finding_' + key) == 'no' for key in keys) or
            (tracking.has_negative_findings(proposal) and
             not all(request.form.get('finding_' + key) == 'yes' for key in keys))):
        abort(400, description='Resolve each No finding before accepting, or return the proposal for correction.')
    _record_findings(proposal, request.form)
    proposal.status = 'accepted'
    proposal.unit_verified = bool(_verified_unit(proposal))
    proposal.decided_at = datetime.utcnow()
    proposal.decided_by_id = current_user.id
    tracking.record_action(proposal.reference, proposal.version, 'accepted',
                           'Accepted for consolidation', actor_id=current_user.id)
    if combined:
        return _include_accepted(proposal, request.args['include_in'])
    db.session.commit()
    return _proposal_review_result(proposal, 'Proposal accepted for masterlist inclusion.')


@hub_bp.route('/proposals/<int:proposal_id>/include', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def proposal_include(proposal_id):
    """Add one accepted revision to the campus draft masterlist."""
    tracking.reserve_sqlite_writer()
    proposal = _reviewed_proposal(proposal_id)
    db.session.refresh(proposal, with_for_update=True)
    return _include_accepted(proposal, request.form.get('draft_id'))


def _include_accepted(proposal, target=None):
    if proposal.status != 'accepted':
        abort(409, description='Only accepted proposals can be included in a masterlist.')
    if tracking.has_negative_findings(proposal):
        abort(409, description='Resolve negative findings before including this proposal.')
    existing = tracking.active_memberships([proposal.id], lock=True).get(proposal.id)
    drafts = ProposalMasterlist.query.filter_by(
        call_id=proposal.call_id, campus_id=proposal.campus_id, status='draft').with_for_update().all()
    if target is None and len(drafts) > 1 and not existing:
        abort(409, description='Choose the destination draft in Submissions.')
    if target is None:
        masterlist = next((row for row in drafts if not existing or row.id == existing), None)
    else:
        masterlist = next((row for row in drafts if str(row.id) == target), None)
        if existing or (not masterlist and (target != 'new' or drafts)):
            abort(409, description='The masterlist changed. Refresh the proposal and choose the draft again.')
    if existing and (not masterlist or masterlist.id != existing):
        abort(409, description='This proposal already belongs to an active masterlist.')
    if masterlist is None:
        masterlist = ProposalMasterlist(reference=_reference(ProposalMasterlist, 'ML', tracking.cycle_for(proposal.call)),
                                        call_id=proposal.call_id,
                                        campus_id=proposal.campus_id)
        db.session.add(masterlist)
        db.session.flush()
        tracking.record_action(masterlist.reference, masterlist.version, 'draft',
                               'Created masterlist from accepted proposals',
                               actor_id=current_user.id)
    item = ProposalMasterlistItem.query.filter_by(masterlist_id=masterlist.id,
                                                  proposal_id=proposal.id).first()
    if item is None:
        db.session.add(ProposalMasterlistItem(masterlist_id=masterlist.id,
                                              proposal_id=proposal.id,
                                              proposal_version=proposal.version))
        tracking.record_action(masterlist.reference, masterlist.version, 'draft',
                               f'Included {proposal.reference} v{proposal.version}',
                               actor_id=current_user.id)
        message = 'Proposal included in the campus masterlist draft.'
    else:
        message = 'This proposal is already in the campus masterlist draft.'
    db.session.commit()
    if _review_wants_json():
        return jsonify(message=message, masterlist_id=masterlist.id,
                       url=url_for('hub.masterlist_detail', masterlist_id=masterlist.id))
    flash(message, 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


def _proposal_review_result(proposal, message):
    if _review_wants_json():
        return jsonify(message=message, status=proposal.status)
    flash(message, 'success')
    return redirect(url_for('hub.proposal_review', proposal_id=proposal.id))


@hub_bp.route('/proposals/<int:proposal_id>/findings', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def proposal_findings(proposal_id):
    proposal = _reviewed_proposal(proposal_id)
    if proposal.status not in ('submitted', 'returned', 'accepted'):
        abort(409, description='Record findings while the proposal is under Coordinator review.')
    if proposal.status == 'accepted' and any(request.form.get('finding_' + key) == 'no'
            for key in ('campus_owned', 'complete', 'aligned')):
        abort(400, description='An accepted proposal cannot have a No finding.')
    _record_findings(proposal, request.form)
    db.session.commit()
    return _proposal_review_result(proposal, 'Coordinator findings saved.')


@hub_bp.route('/proposals/<int:proposal_id>/return', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def proposal_return(proposal_id):
    proposal = _reviewed_proposal(proposal_id)
    note = request.form.get('note', '').strip()
    if len(note) < 3 or len(note) > 2000:
        abort(400, description='Enter correction notes of 3 to 2,000 characters.')
    pdf_choice = request.form.get('needs_new_pdf')
    if pdf_choice not in ('yes', 'no'):
        abort(400, description='State in the return note whether a new PDF is required.')
    deadline = _parse_date(request.form.get('return_deadline'), 'return deadline')
    if deadline is None:
        abort(400, description='Set a correction deadline.')
    today = local_now().date()
    cycle_year = tracking.cycle_for(proposal.call)
    if deadline.year != cycle_year or deadline < today:
        abort(400, description='The correction deadline must fall in the same annual cycle and not be past.')
    if pdf_choice == 'yes':
        note = note + ' A new PDF is required.'
    if proposal.status not in ('submitted', 'returned'):
        abort(409, description='Only submitted or returned proposals can be returned.')
    _record_findings(proposal, request.form)
    proposal.status = 'returned'
    proposal.decision_note = note
    proposal.return_deadline = datetime.combine(deadline, datetime.max.time()).replace(microsecond=0)
    proposal.requires_new_pdf = pdf_choice == 'yes'
    proposal.decided_at = datetime.utcnow()
    proposal.decided_by_id = current_user.id
    tracking.record_action(proposal.reference, proposal.version, 'returned',
                           'Returned with correction notes', reason=note,
                           actor_id=current_user.id)
    db.session.commit()
    return _proposal_review_result(proposal, 'Proposal returned with correction notes and a deadline.')


@hub_bp.route('/proposals/<int:proposal_id>/reject', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def proposal_reject(proposal_id):
    proposal = _reviewed_proposal(proposal_id)
    reason = request.form.get('reason', '').strip()
    if len(reason) < 3 or len(reason) > 2000:
        abort(400, description='Enter a rejection reason of 3 to 2,000 characters.')
    if proposal.status not in ('submitted', 'returned'):
        abort(409, description='Only submitted or returned proposals can be rejected.')
    _record_findings(proposal, request.form)
    proposal.status = 'rejected'
    proposal.rejection_reason = reason
    proposal.decision_note = reason
    proposal.decided_at = datetime.utcnow()
    proposal.decided_by_id = current_user.id
    tracking.record_action(proposal.reference, proposal.version, 'rejected',
                           'Rejected proposal', reason=reason, actor_id=current_user.id)
    db.session.commit()
    return _proposal_review_result(proposal, 'Proposal rejected with a recorded reason.')


@hub_bp.route('/masterlists', methods=['GET', 'POST'])
@login_required
@roles_required('coordinator', 'director', 'admin')
@_review_feedback
def masterlists():
    campus_id = _campus_scope()
    if request.method == 'POST':
        if current_user.role != 'coordinator':
            abort(403)
        tracking.reserve_sqlite_writer()
        call = db.session.get(ProposalCall, request.form.get('call_id', type=int)) or abort(404)
        if call.campus_id != campus_id:
            abort(403)
        ids = request.form.getlist('proposal_id', type=int)
        accepted = _current_revisions(DepartmentProposal.query.filter(
            DepartmentProposal.id.in_(ids), DepartmentProposal.call_id == call.id,
            DepartmentProposal.status == 'accepted',
            DepartmentProposal.campus_id == campus_id).order_by(DepartmentProposal.id).with_for_update().all())
        if not accepted or len(accepted) != len(request.form.getlist('proposal_id')):
            abort(400, description='Select only current accepted proposals from this campus call. No draft was created.')
        if tracking.active_memberships(ids, lock=True):
            abort(409, description='A selected revision already belongs to an active masterlist. Open that list or refresh the selection.')
        masterlist = ProposalMasterlist(reference=_reference(ProposalMasterlist, 'ML', tracking.cycle_for(call)),
                                        call_id=call.id, campus_id=campus_id)
        db.session.add(masterlist)
        db.session.flush()
        for proposal in accepted:
            db.session.add(ProposalMasterlistItem(masterlist_id=masterlist.id,
                                                  proposal_id=proposal.id,
                                                  proposal_version=proposal.version))
        tracking.record_action(masterlist.reference, masterlist.version, 'draft',
                               'Created masterlist from accepted proposals',
                               actor_id=current_user.id)
        db.session.commit()
        if _review_wants_json():
            return jsonify(message='Masterlist draft created.', record=masterlist.id)
        flash('Masterlist draft created.', 'success')
        return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))
    return redirect(url_for('workspaces.annual', tab='masterlist', year=request.args.get('year')))


def _membership_snapshot(masterlist):
    return ','.join(sorted(f'{item.proposal_id}:{item.proposal_version}' for item in masterlist.items))


@hub_bp.route('/masterlists/<int:masterlist_id>/items', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def masterlist_items(masterlist_id):
    """Replace the revision membership of a draft masterlist."""
    tracking.reserve_sqlite_writer()
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    db.session.refresh(masterlist, with_for_update=True)
    if masterlist.status != 'draft':
        abort(409, description='Only a draft masterlist can change its revision membership.')
    ids = request.form.getlist('proposal_id', type=int)
    carried_ids = {item.proposal_id for item in masterlist.items}
    accepted = _current_revisions(DepartmentProposal.query.filter(
        DepartmentProposal.id.in_(ids or [-1]),
        DepartmentProposal.call_id == masterlist.call_id,
        DepartmentProposal.campus_id == masterlist.campus_id,
        db.or_(DepartmentProposal.status == 'accepted',
               db.and_(DepartmentProposal.id.in_(carried_ids),
                       DepartmentProposal.status == 'endorsed'))).order_by(DepartmentProposal.id).with_for_update().all()) if ids else []
    if tracking.active_memberships(ids, masterlist.id, lock=True):
        abort(409, description='A selected revision already belongs to another active masterlist.')
    if len(accepted) != len(request.form.getlist('proposal_id')):
        abort(400, description='Select only current accepted revisions or revisions already carried in this draft.')
    if not accepted:
        abort(400, description='Keep at least one accepted revision in the masterlist.')
    if request.form.get('expected_membership') != _membership_snapshot(masterlist):
        abort(409, description='The draft changed. Refresh and review the saved proposals before saving again.')
    keep = {row.id: row for row in accepted}
    current = {item.proposal_id for item in masterlist.items}
    removed = 0
    other_lists = tracking.active_memberships(current - keep.keys(), masterlist.id, lock=True)
    for item in list(masterlist.items):
        if item.proposal_id not in keep:
            proposal = item.proposal
            if (masterlist.replaces_id and item.proposal_id not in other_lists and proposal
                    and proposal.status == 'endorsed' and proposal.version == item.proposal_version
                    and proposal.call_id == masterlist.call_id and proposal.campus_id == masterlist.campus_id
                    and not tracking.newer_proposal_revision(proposal)):
                proposal.status = 'accepted'
                tracking.record_action(proposal.reference, proposal.version, 'accepted',
                    f'Released from revised masterlist {masterlist.reference} v{masterlist.version}',
                    actor_id=current_user.id)
            db.session.delete(item)
            removed += 1
    added = 0
    for proposal in accepted:
        if proposal.id in current:
            continue
        db.session.add(ProposalMasterlistItem(masterlist_id=masterlist.id,
                                              proposal_id=proposal.id,
                                              proposal_version=proposal.version))
        added += 1
    if added or removed:
        tracking.record_action(masterlist.reference, masterlist.version, 'draft',
                               f'Updated revision membership: {added} added, {removed} removed',
                               actor_id=current_user.id)
    db.session.commit()
    if _review_wants_json():
        return jsonify(message='Masterlist membership saved.', added=added, removed=removed)
    flash('Masterlist membership saved.', 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


@hub_bp.route('/masterlists/<int:masterlist_id>')
@login_required
@roles_required('coordinator', 'director', 'admin')
def masterlist_detail(masterlist_id):
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    if current_user.role == 'director' and masterlist.status not in ('endorsed', 'confirmed'):
        abort(404)
    review_cycle = current_user.role == 'director' and masterlist.status == 'confirmed'
    return redirect(url_for('workspaces.annual', tab='masterlist', year=tracking.cycle_for(masterlist.call),
                            call_id=None if review_cycle else masterlist.call_id, record=masterlist.id, view='react'))


@hub_bp.route('/masterlists/<int:masterlist_id>/endorse', methods=['POST'])
@login_required
@role_required('coordinator')
@_review_feedback
def masterlist_endorse(masterlist_id):
    tracking.reserve_sqlite_writer()
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    db.session.refresh(masterlist, with_for_update=True)
    if masterlist.status != 'draft':
        abort(409, description='Only a draft masterlist can be endorsed.')
    expected_membership = request.form.get('expected_membership')
    if expected_membership is not None and expected_membership != _membership_snapshot(masterlist):
        abort(409, description='Saved membership changed. Refresh and review this version before endorsement.')
    correction_response = request.form.get('correction_response', '').strip()
    if masterlist.replaces_id and not 3 <= len(correction_response) <= 2000:
        abort(400, description='Explain how the Director’s corrections were addressed (3 to 2,000 characters) before re-endorsing.')
    if tracking.active_memberships([item.proposal_id for item in masterlist.items], masterlist.id, lock=True):
        abort(409, description='Resolve duplicate membership before endorsing this masterlist.')
    if not tracking.masterlist_readiness(masterlist)['can_endorse']:
        abort(409, description='Review saved membership: include only eligible current revisions from this campus and call.')
    proposals = [item.proposal for item in masterlist.items]
    if not proposals or any(proposal is None or proposal.status not in ('accepted', 'endorsed')
            or proposal.call_id != masterlist.call_id or proposal.campus_id != masterlist.campus_id
            or proposal.version != item.proposal_version
            for item, proposal in zip(masterlist.items, proposals)):
        abort(409, description='The masterlist contains an invalid proposal revision. Update its membership before endorsement.')
    _current_revisions(proposals)
    if masterlist.replaces_id:
        tracking.record_action(masterlist.reference, masterlist.version, 'draft',
                               'Coordinator correction response', reason=correction_response,
                               actor_id=current_user.id)
    masterlist.status = 'endorsed'
    masterlist.endorsed_at = datetime.utcnow()
    masterlist.endorsed_by_id = current_user.id
    for proposal in proposals:
        proposal.unit_verified = bool(_verified_unit(proposal))
        proposal.status = 'endorsed'
        tracking.record_action(proposal.reference, proposal.version, 'endorsed',
                               'Endorsed in masterlist ' + masterlist.reference,
                               actor_id=current_user.id)
    tracking.record_action(masterlist.reference, masterlist.version, 'endorsed',
                           'Endorsed masterlist to Director', actor_id=current_user.id)
    notify_directors('Campus masterlist endorsed',
        workflow_message(f'{masterlist.reference} v{masterlist.version} is ready for review.',
                         'masterlist', masterlist.id, masterlist.campus_id),
        'workflow', commit=False)
    db.session.commit()
    if _review_wants_json():
        return jsonify(message=('Revised masterlist re-endorsed to Director.' if masterlist.replaces_id
                                else 'Masterlist endorsed to Director.'), status=masterlist.status)
    flash('Masterlist endorsed to the Director.', 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


@hub_bp.route('/masterlists/<int:masterlist_id>/return', methods=['POST'])
@login_required
@role_required('director')
@_review_feedback
def masterlist_return(masterlist_id):
    tracking.reserve_sqlite_writer()
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    db.session.refresh(masterlist, with_for_update=True)
    note = request.form.get('note', '').strip()
    if len(note) < 3 or len(note) > 2000:
        abort(400, description='Enter a return reason of 3 to 2,000 characters.')
    if masterlist.status != 'endorsed':
        abort(409, description='Only an endorsed masterlist can be returned.')
    masterlist.status = 'returned'
    masterlist.return_note = note
    revised = _create_masterlist_revision(masterlist)
    tracking.record_action(masterlist.reference, masterlist.version, 'returned',
                           'Returned masterlist for correction', reason=note,
                           actor_id=current_user.id)
    notify_campus_coordinators(masterlist.campus_id, 'Masterlist returned by the Director',
                               workflow_message(f'{masterlist.reference}: {note}', 'masterlist',
                                                revised.id, masterlist.campus_id),
                               'workflow', commit=False)
    db.session.commit()
    if _review_wants_json():
        return jsonify(saved=True)
    flash('Masterlist returned with a correction note. A new draft revision is ready.', 'success')
    return redirect(url_for('workspaces.annual', tab='masterlist', year=tracking.cycle_for(masterlist.call),
                            view='react'))


@hub_bp.route('/masterlists/<int:masterlist_id>/revise', methods=['POST'])
@login_required
@role_required('coordinator')
def masterlist_revise(masterlist_id):
    previous = _owned(ProposalMasterlist, masterlist_id)
    if previous.status != 'returned':
        abort(409, description='Only a returned masterlist can be revised.')
    revised = _create_masterlist_revision(previous)
    db.session.commit()
    flash('Revised masterlist created. The earlier version is retained.', 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=revised.id))


@hub_bp.route('/masterlists/<int:masterlist_id>/approval-document', methods=['POST'])
@login_required
@role_required('director')
@_review_feedback
def approval_document(masterlist_id):
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    if masterlist.status != 'endorsed':
        abort(409, description='Add a shared approval document to an endorsed masterlist.')
    reference = (request.form.get('document_reference') or '').strip()[:120]
    if not reference:
        abort(400, description='Enter a reference for the shared approval document.')
    try:
        document, _ = save_document(request.files.get('shared_document'))
    except ValueError as exc:
        abort(400, description=str(exc))
    shared = ApprovalDocument(reference=reference, document=document, uploaded_by_id=current_user.id)
    db.session.add(shared)
    entry = tracking.record_action(masterlist.reference, masterlist.version, 'endorsed',
                                   'Saved shared approval document', reason=reference, actor_id=current_user.id)
    db.session.commit()
    if _review_wants_json():
        return jsonify(saved=True, document=dict(id=shared.id, reference=shared.reference),
                       entry=dict(action=entry.action, actor_label=current_user.name, version=entry.version,
                                  stage=entry.stage, reason=entry.reason, created_at=entry.created_at.isoformat()))
    flash('Shared approval document saved. Select it for every proposal it covers.', 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


@hub_bp.route('/masterlists/<int:masterlist_id>/approval', methods=['POST'])
@login_required
@role_required('director')
@_review_feedback
def approval_record(masterlist_id):
    masterlist = _lock_endorsed_masterlist(masterlist_id)
    proposal_id = request.form.get('proposal_id', type=int)
    item = next((row for row in masterlist.items if row.proposal_id == proposal_id), None)
    if item is None:
        abort(400, description='Choose a proposal included in this masterlist.')
    authority, identifier, decision_date = _approval_values()
    try:
        covered_revision = int(request.form.get('covered_revision') or item.proposal_version)
    except (TypeError, ValueError):
        abort(400, description='Enter a valid proposal version.')
    if covered_revision != item.proposal_version:
        abort(400, description='Use the proposal version listed in this masterlist.')
    batch_id = request.form.get('batch_document_id', type=int)
    batch = db.session.get(ApprovalDocument, batch_id) if batch_id else None
    if batch_id and batch is None:
        abort(400, description='Choose a listed shared approval document.')
    file = request.files.get('supporting_document')
    document = None
    try:
        if file and file.filename:
            document, _ = save_document(file)
    except ValueError as exc:
        abort(400, description=str(exc))
    try:
        record = ApprovalRecord.query.filter_by(masterlist_id=masterlist.id,
                                                proposal_id=proposal_id).with_for_update().first()
        if record is None:
            record = ApprovalRecord(masterlist_id=masterlist.id, proposal_id=proposal_id,
                                    recorded_by_id=current_user.id)
            db.session.add(record)
        if document:
            record.document = document
        if batch:
            record.batch_document_id = batch.id
        if not record.document and not record.batch_document_id:
            abort(400, description='Upload an approval document or choose a shared document.')
        record.approving_authority = authority
        record.approval_identifier = identifier
        record.decision_date = decision_date
        record.covered_revision = covered_revision
        record.recorded_by_id = current_user.id
        proposal = db.session.get(DepartmentProposal, proposal_id)
        tracking.record_action(proposal.reference, proposal.version, 'endorsed',
                               'Recorded institutional approval evidence',
                               reason=identifier, actor_id=current_user.id)
        tracking.record_action(masterlist.reference, masterlist.version, 'endorsed',
                               'Recorded approval proof', actor_id=current_user.id,
                               reason=f'{proposal.reference} v{proposal.version} · {identifier}')
        _finish_approval_evidence(masterlist, identifier)
    except Exception:
        db.session.rollback()
        if document:
            _remove_unsaved_approval(docs.private_file(document['path']))
        raise
    if _review_wants_json():
        return jsonify(saved=True)
    _approval_notice('Approval saved.', category='approval')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


def _lock_endorsed_masterlist(masterlist_id):
    tracking.reserve_sqlite_writer()
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    db.session.refresh(masterlist, with_for_update=True)
    if masterlist.status != 'endorsed':
        abort(409, description='Record approval evidence for an endorsed masterlist.')
    return masterlist


@hub_bp.post('/masterlists/<int:masterlist_id>/approval-suggestions')
@login_required
@role_required('director')
def approval_suggestions(masterlist_id):
    if _owned(ProposalMasterlist, masterlist_id).status != 'endorsed':
        abort(409, description='Only endorsed masterlists accept approval evidence.')
    upload = request.files.get('document')
    if not upload or not upload.filename.lower().endswith('.pdf'):
        abort(400, description='Choose a PDF for approval suggestions.')
    if upload.stream.seek(0, 2) > 10 * 1024 * 1024:
        abort(413, description='Choose a PDF up to 10 MB.')
    upload.stream.seek(0)
    values = docs.pdf_label_values(upload.stream, {
        'approving authority': 'approving_authority',
        'approval identifier': 'approval_identifier',
        'approval id': 'approval_identifier',
        'authorization id': 'approval_identifier',
        'decision date': 'decision_date',
    }, 120)
    raw = values.pop('decision_date', '')
    for fmt in ('%Y-%m-%d', '%B %d, %Y', '%d %B %Y', '%b %d, %Y', '%d %b %Y'):
        try:
            values['decision_date'] = datetime.strptime(raw, fmt).date().isoformat()
            break
        except ValueError:
            continue
    return jsonify(values=values), 200, {'Cache-Control': 'no-store'}


def _approval_values():
    authority = (request.form.get('approving_authority') or '').strip()[:120]
    identifier = ((request.form.get('approval_identifier')
                   or request.form.get('approval_reference') or '').strip()[:120])
    decision_date = _parse_date(request.form.get('decision_date')
                                or request.form.get('approval_date'), 'approval date')
    if not authority or not identifier or decision_date is None:
        abort(400, description='Enter who approved the proposal, the approval reference number and the date of approval.')
    return authority, identifier, decision_date


@hub_bp.post('/masterlists/<int:masterlist_id>/approval-group')
@login_required
@role_required('director')
@_review_feedback
def approval_group(masterlist_id):
    masterlist = _lock_endorsed_masterlist(masterlist_id)
    authority, identifier, decision_date = _approval_values()
    batch_selection = request.form.get('batch_document_id', '').strip()
    file = request.files.get('shared_document')
    batch = None
    if batch_selection:
        if file and file.filename:
            abort(400, description='Choose a saved document or upload a new PDF.')
        batch_id = request.form.get('batch_document_id', type=int)
        batch = db.session.get(ApprovalDocument, batch_id) if batch_id else None
        if not batch or not batch.document or not docs.private_file(batch.document.get('path')):
            abort(400, description='Choose an available shared approval document.')
    else:
        reference = request.form.get('document_reference', '').strip()[:120]
        if not file or Path(file.filename or '').suffix.lower() != '.pdf':
            abort(400, description='Upload a shared approval PDF or choose a saved document.')
        if not reference:
            abort(400, description='Enter a reference for the shared approval document.')

    all_uncovered = request.form.get('coverage_scope') == 'all_uncovered'
    if request.form.get('confirm_masterlist') == '1' and not request.form.getlist('revision'):
        all_uncovered = True
    revisions = request.form.getlist('uncovered_revision' if all_uncovered else 'revision')
    try:
        chosen = dict(tuple(map(int, selection.split(':'))) for selection in revisions)
    except ValueError:
        abort(400, description='Select valid proposal revisions.')
    if not chosen or len(chosen) != len(revisions):
        abort(400, description='Select at least one proposal revision and select each revision once.')

    members = {item.proposal_id: item for item in masterlist.items}
    if all_uncovered:
        recorded = {row.proposal_id for row in ApprovalRecord.query.filter_by(
            masterlist_id=masterlist.id).with_for_update().all()}
        uncovered = {proposal_id: item.proposal_version for proposal_id, item in members.items()
                     if proposal_id not in recorded}
        if chosen != uncovered:
            abort(409, description='The uncovered revisions changed. Reload the masterlist and review the document coverage.')
    if any(proposal_id not in members or members[proposal_id].proposal_version != version
           for proposal_id, version in chosen.items()):
        abort(409, description='The selected revisions changed. Reload and review the masterlist.')
    proposals = [members[proposal_id].proposal for proposal_id in chosen]
    if any(not proposal or proposal.status != 'endorsed'
           or proposal.version != chosen[proposal.id] or proposal.call_id != masterlist.call_id
           or proposal.campus_id != masterlist.campus_id for proposal in proposals):
        abort(409, description='Select current endorsed revisions from this masterlist.')
    _current_revisions(proposals)
    if ApprovalRecord.query.filter(ApprovalRecord.masterlist_id == masterlist.id,
            ApprovalRecord.proposal_id.in_(chosen)).with_for_update().first():
        abort(409, description='A selected revision already has evidence. Reload and select uncovered revisions.')

    uploaded_path = None
    uploading = batch is None
    if uploading:
        try:
            document, _ = save_document(file)
        except ValueError as exc:
            abort(400, description=str(exc))
        uploaded_path = docs.private_file(document['path'])
        batch = ApprovalDocument(reference=reference, document=document, uploaded_by_id=current_user.id)

    try:
        if uploading:
            db.session.add(batch)
            db.session.flush()
        for proposal in proposals:
            db.session.add(ApprovalRecord(masterlist_id=masterlist.id, proposal_id=proposal.id,
                approving_authority=authority, approval_identifier=identifier, decision_date=decision_date,
                covered_revision=chosen[proposal.id], batch_document_id=batch.id, recorded_by_id=current_user.id))
            tracking.record_action(proposal.reference, proposal.version, 'endorsed',
                'Recorded institutional approval evidence', reason=identifier, actor_id=current_user.id)
        tracking.record_action(masterlist.reference, masterlist.version, 'endorsed',
                               'Recorded approval proof', actor_id=current_user.id,
                               reason=f'{identifier} · ' + ', '.join(f'{row.reference} v{row.version}' for row in proposals))
        _finish_approval_evidence(masterlist, identifier)
    except Exception:
        db.session.rollback()
        _remove_unsaved_approval(uploaded_path)
        raise
    if _review_wants_json():
        return jsonify(saved=True)
    _approval_notice(f'Shared evidence saved for {len(proposals)} revisions.')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


@hub_bp.route('/masterlists/<int:masterlist_id>/confirm', methods=['POST'])
@login_required
@role_required('director')
@_review_feedback
def confirm_approval(masterlist_id):
    tracking.reserve_sqlite_writer()
    masterlist = _owned(ProposalMasterlist, masterlist_id)
    db.session.refresh(masterlist, with_for_update=True)
    if masterlist.status != 'endorsed':
        abort(409, description='Only an endorsed masterlist can be confirmed.')
    reference = request.form.get('confirmation_reference', '').strip()
    _confirm_masterlist(masterlist, reference)
    db.session.commit()
    if _review_wants_json():
        return jsonify(saved=True)
    flash('Institutional approval confirmed. The campus Coordinator was notified.', 'success')
    return redirect(url_for('hub.masterlist_detail', masterlist_id=masterlist.id))


def _remove_unsaved_approval(path):
    if path is not None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            current_app.logger.exception('Could not remove unsaved approval document')


def _finish_approval_evidence(masterlist, identifier):
    if request.form.get('confirm_masterlist') == '1':
        db.session.flush()
        records = ApprovalRecord.query.filter_by(masterlist_id=masterlist.id).all()
        if any(row.approval_identifier != identifier for row in records):
            abort(409, description='Different approval IDs require a separate masterlist confirmation. Save evidence first.')
        _confirm_masterlist(masterlist, identifier)
    db.session.commit()


def _approval_notice(saved_message, category='success'):
    if request.form.get('confirm_masterlist') == '1':
        saved_message = 'Evidence saved and institutional approval confirmed. The campus Coordinator was notified.'
        category = 'success'
    flash(saved_message, category)


def _confirm_masterlist(masterlist, reference):
    if tracking.active_memberships([item.proposal_id for item in masterlist.items], masterlist.id, lock=True):
        abort(409, description='A revision belongs to another active masterlist. Return this list for correction.')
    result = tracking.coverage(masterlist, strict=True)
    if not result['complete']:
        abort(409, description=('Record authority, identifier, decision date, supporting '
                                'document and the covered revision for every included proposal first.'))
    if not reference:
        abort(400, description='Enter the confirmation reference.')
    masterlist.status = 'confirmed'
    masterlist.confirmed_at = datetime.utcnow()
    masterlist.confirmed_by_id = current_user.id
    masterlist.confirmation_reference = reference[:120]
    for proposal in DepartmentProposal.query.filter(DepartmentProposal.id.in_(
            [item.proposal_id for item in masterlist.items])).all():
        proposal.status = 'confirmed'
        tracking.record_action(proposal.reference, proposal.version, 'confirmed',
                               'Institutional approval confirmed', reason=reference,
                               actor_id=current_user.id)
    tracking.record_action(masterlist.reference, masterlist.version, 'confirmed',
                           'Confirmed institutional approval', reason=reference,
                           actor_id=current_user.id)
    notify_campus_coordinators(masterlist.campus_id, 'Institutional approval confirmed',
                               workflow_message(
                                   f'{masterlist.reference}: external authorization recorded as {reference}.',
                                   'masterlist', masterlist.id, masterlist.campus_id),
                               'workflow', commit=False)


@hub_bp.route('/tracking')
@login_required
@roles_required('director', 'admin', 'coordinator')
def tracking_list():
    reference = request.args.get('reference', '').strip()[:40]
    items = tracking.feed(current_user, limit=50)
    if reference:
        items = [item for item in items if reference.lower() in item['reference'].lower()]
    return render_template('hub/tracking.html', items=items, reference=reference)


@hub_bp.route('/activities')
@login_required
@role_required('coordinator')
def activities():
    _campus_scope()
    return redirect(url_for('workspaces.activities', year=request.args.get('year')))


@hub_bp.route('/activities/new', methods=['GET', 'POST'])
@login_required
@role_required('coordinator')
def activity_start():
    campus_id = _campus_scope()
    if request.method == 'POST':
        tracking.reserve_sqlite_writer()
        proposal = hub_activity.approved_proposal(request.form.get('proposal_id', type=int), campus_id, lock=True)
        if not proposal:
            abort(400, description='Choose an approved proposal for your campus.')
        if 'proposal_version' in request.form and request.form.get('proposal_version', type=int) != proposal.version:
            return jsonify(error='The approved proposal changed. Reopen it before saving.'), 409
        if hub_activity.published_activity(proposal).first():
            return jsonify(error='An activity is already posted for this proposal. Open it in Activities.'), 409
        from app.routes.workspace import draft_for
        key = hub_activity.posting_key(proposal)
        draft = draft_for(key)
        if not draft:
            legacy = draft_for('activity:new')
            if (legacy and legacy.payload.get('_hub_proposal_id') == proposal.id
                    and legacy.payload.get('_hub_proposal_version') == proposal.version):
                draft = legacy
                draft.key = key
        compact = request.accept_mimetypes.best == 'application/json'
        saving = compact and bool(request.files or set(request.form) - {'proposal_id', 'proposal_version', 'csrf_token'})
        if saving and request.form.get('posting_snapshot') != hub_activity.posting_snapshot(proposal, draft):
            db.session.rollback()
            return jsonify(error='This form changed or was already saved for review. Reload to see the latest activity before saving again.'), 409
        if not draft:
            draft = draft_for(key, create=True)
        payload = dict(draft.payload or {})
        call = proposal.call
        cycle_year = tracking.cycle_for(call) if call else None
        unit = (proposal.department or proposal.college or proposal.raw_unit_name
                or proposal.department_name)
        if not payload:
            from app.services.hub_activity import posting_defaults
            payload = posting_defaults(proposal)
            payload['_posting_pristine'] = True
        elif payload.get('_hub_proposal_version', proposal.version) != proposal.version:
            abort(409, description='The approved proposal changed. Start a new draft from the current version.')
        payload.setdefault('title', [proposal.title or Path(proposal.document['name']).stem])
        if saving:
            from app.routes.workspace import audience_departments
            departments = audience_departments()
            if proposal.department_name in departments:
                payload.setdefault('conducting_department', [proposal.department_name])
            elif payload.get('conducting_department') == [proposal.department_name]:
                payload.pop('conducting_department')
        else:
            payload.setdefault('conducting_department', [proposal.department_name])
        payload.update(_full_proposal=1, _hub_proposal_id=proposal.id,
                       _hub_proposal_version=proposal.version, _proposal=proposal.document,
                       _hub_campus=current_user.campus.name if current_user.campus else None,
                       _hub_unit=unit, _hub_annual_cycle=cycle_year,
                       _hub_planning_alignment=proposal.planning_alignment)
        draft.payload = payload
        from sqlalchemy.exc import IntegrityError
        try:
            db.session.flush()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error='Another tab saved this draft. Reload before continuing.'), 409
        if saving:
            from app.routes.proposal import create_proposal
            return create_proposal(4, draft, compact=True)
        db.session.commit()
        destination = hub_activity.posting_url(payload)
        return jsonify(redirect_url=destination) if compact else redirect(destination)
    return redirect(url_for('workspaces.activities'))


@hub_bp.route('/activities/<int:link_id>')
@login_required
@role_required('coordinator')
def activity_review(link_id):
    link = db.session.get(HubActivityLink, link_id) or abort(404)
    if link.campus_id != _campus_scope():
        abort(403)
    if link.event is None:
        abort(404)
    return redirect(url_for('workspaces.activities', tab='all', record=link.event_id,
                            year=link.event.date.year))


@hub_bp.route('/activities/<int:link_id>/external', methods=['POST'])
@login_required
@role_required('coordinator')
def external_agency_record(link_id):
    link = db.session.get(HubActivityLink, link_id) or abort(404)
    if link.campus_id != _campus_scope():
        abort(403)
    link.is_external_agency = bool(request.form.get('is_external_agency'))
    link.presidential_approval_reference = request.form.get(
        'presidential_approval_reference', '').strip()[:120] or None
    link.endorsement_reference = request.form.get('endorsement_reference', '').strip()[:120] or None
    link.report_deadline_note = request.form.get('report_deadline_note', '').strip()[:2000] or None
    clearances = [line.strip()[:120] for line in
                  (request.form.get('participant_clearance') or '').splitlines() if line.strip()]
    link.participant_clearance = clearances or None
    from app.services import hub_calendar
    calendar = hub_calendar.configured()
    link.calendar_reference = calendar.reference if calendar else None
    raw_date = request.form.get('presidential_approval_date', '').strip()
    if raw_date:
        try:
            link.presidential_approval_date = datetime.strptime(raw_date, '%Y-%m-%d').date()
        except ValueError:
            abort(400, description='Enter an approval date in YYYY-MM-DD format.')
    else:
        link.presidential_approval_date = None
    from app.services.hub_reports import record_report_deadline
    record_report_deadline(link)
    tracking.record_action(link.reference, 1, 'activity_draft',
        'Recorded external-agency approval details', actor_id=current_user.id)
    db.session.commit()
    flash('External-agency references saved. No approval was inferred.', 'success')
    return redirect(url_for('hub.activity_review', link_id=link.id))


@hub_bp.route('/activities/<int:link_id>/publish', methods=['POST'])
@login_required
@role_required('coordinator')
def activity_publish(link_id):
    tracking.reserve_sqlite_writer()
    link = db.session.get(HubActivityLink, link_id) or abort(404)
    if link.campus_id != _campus_scope():
        abort(403)
    event = Event.query.filter_by(id=link.event_id).with_for_update().first()
    try:
        hub_activity.validate_publication(link, event, link.campus_id)
    except ValueError as exc:
        abort(409, description=str(exc))
    if event.date <= local_now():
        abort(409, description='The activity must start in the future before publication.')
    event.lifecycle_status = 'approved'
    tracking.record_action(link.reference, 1, 'activity_published',
        'Published activity for volunteers', actor_id=current_user.id)
    from app.routes.workspace import notify_audience
    from app.utils.audit import log_activity
    notify_audience(event)
    log_activity('activity_published', event, {'hub_proposal': link.proposal_id})
    db.session.commit()
    flash('Activity published. Volunteers can now see it.', 'success')
    if event.proposal_document:
        return redirect(url_for('workspaces.activities', tab='all', year=event.date.year, record=event.id,
                                detail='documents', evidence='proposal', view='react'))
    return redirect(url_for('workspace.activity', event_id=event.id))


@hub_bp.route('/analytics')
@login_required
@roles_required('director', 'admin', 'coordinator')
def analytics():
    _campus_scope()
    return redirect(url_for('workspaces.reports', tab='analytics',
        **{key: request.args[key] for key in ('year', 'quarter', 'campus_id', 'category', 'view')
           if key in request.args}))


@hub_bp.route('/documents/view/<token>')
def document_viewer(token):
    try:
        document = docs.resolve(token)
    except docs.DocumentProblem as exc:
        return render_template('hub/document_viewer.html', document=None, error=exc.message,
                               back=docs.safe_return(request.args.get('return_to')),
                               public=not current_user.is_authenticated), exc.status
    document['file_url'] = url_for('hub.document_file', token=token)
    document['download_url'] = url_for('hub.document_download', token=token)
    from app.ui import vite_entry
    return render_template('hub/document_viewer.html', document=document, error=None,
                           pdf_assets=vite_entry('ui/documents/main.tsx'),
                           back=docs.safe_return(request.args.get('return_to')),
                           public=not current_user.is_authenticated)


@hub_bp.route('/documents/file/<token>')
def document_file(token):
    try:
        return docs.serve(docs.resolve(token), download=False)
    except docs.DocumentProblem as exc:
        abort(exc.status, description=exc.message)


@hub_bp.route('/documents/file/<token>/download')
def document_download(token):
    try:
        return docs.serve(docs.resolve(token), download=True)
    except docs.DocumentProblem as exc:
        abort(exc.status, description=exc.message)
