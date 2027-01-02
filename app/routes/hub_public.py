"""Public department submission and private receipt status. No account is required."""
import hashlib
import hmac
import json
import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from app.models import db
from app.models.event import Campus
from app.campuses import campus_affiliations
from app.models.simple_hub import DepartmentProposal, ImplementingUnit, ProposalCall
from app.services import hub_documents as docs
from app.services import hub_tracking as tracking
from app.services.activity_workflow import save_document
from app.models.notification import notify_campus_coordinators, workflow_message

public_bp = Blueprint('public', __name__, url_prefix='/public')

# shortcut: process-local rate limit, replace with shared store before multi-worker deployment.
_ATTEMPTS = defaultdict(deque)
_LOCK = threading.Lock()
_TEXT_FIELDS = {'department_name': 150, 'proponent': 150, 'contact': 200, 'email': 150,
                'title': 200, 'planning_alignment': 2000, 'college': 120, 'department': 150,
                'raw_unit_name': 150}


def _limited(key, limit=10, window=60):
    now = time.monotonic()
    with _LOCK:
        entries = _ATTEMPTS[key]
        while entries and entries[0] <= now - window:
            entries.popleft()
        if len(entries) >= limit:
            return True
        entries.append(now)
        return False


def _call(token):
    return ProposalCall.query.filter_by(public_token=token).first_or_404()


def _submission_keys(call, values, upload):
    digest = hashlib.sha256()
    for chunk in iter(lambda: upload.stream.read(65536), b''):
        digest.update(chunk)
        if upload.stream.tell() > 10 * 1024 * 1024:
            raise ValueError('Documents must be 10 MB or smaller.')
    upload.stream.seek(0)
    data = json.dumps([call.id, values, digest.hexdigest()], sort_keys=True).encode()
    key = current_app.secret_key
    fingerprint = hmac.new(key.encode() if isinstance(key, str) else key, data, hashlib.sha256).hexdigest()
    receipt = hmac.new(bytes.fromhex(fingerprint), session['proposal_sender'].encode(), hashlib.sha256)
    return fingerprint, receipt.hexdigest()


def _submission(call, values, document, previous=None, receipt_key=None):
    unit = db.session.get(ImplementingUnit, values['unit_id']) if values['unit_id'] else None
    uncatalogued = unit is None
    if previous:
        reference = db.session.query(DepartmentProposal.reference).filter_by(
            receipt_token=previous.receipt_token, campus_id=call.campus_id).order_by(
                DepartmentProposal.version).first()[0]
    else:
        reference = tracking.next_reference(DepartmentProposal, 'DP', year=tracking.cycle_for(call))
    proposal = DepartmentProposal(
        reference=reference,
        version=(previous.version + 1) if previous else 1,
        call_id=call.id, campus_id=call.campus_id,
        department_name=values['department_name'], proponent=values['proponent'],
        contact=values['contact'], email=values['email'], document=document,
        title=values['title'] or None, planning_alignment=values['planning_alignment'] or None,
        unit_id=unit.id if unit else None,
        raw_unit_name=values['raw_unit_name'] if uncatalogued else None,
        college=values['college'] or None, department=values['department'] or None,
        uncatalogued=uncatalogued, unit_verified=False,
        receipt_token=previous.receipt_token if previous else receipt_key or secrets.token_urlsafe(24),
        replaces_id=previous.id if previous else None)
    db.session.add(proposal)
    db.session.flush()
    changes = []
    if previous:
        for field, label in (('department_name', 'implementing unit'), ('proponent', 'proponent'),
                             ('contact', 'contact'), ('email', 'email'), ('title', 'title'),
                             ('planning_alignment', 'planning alignment'), ('document', 'proposal file')):
            if (getattr(previous, field) or None) != (getattr(proposal, field) or None):
                changes.append(label)
    tracking.record_action(proposal.reference, proposal.version, 'submitted',
                           'Resubmitted a revised proposal' if previous else 'Submitted proposal',
                           reason='Updated ' + ', '.join(changes) if changes else None,
                           actor_label=values['department_name'])
    return proposal


def _form_values():
    values = {key: request.form.get(key, '').strip()[:limit]
              for key, limit in _TEXT_FIELDS.items()}
    raw_unit = request.form.get('unit_id', '').strip()
    values['unit_choice'] = raw_unit
    values['unit_id'] = int(raw_unit) if raw_unit.isdigit() else None
    return values


def _validate(values, call):
    errors = {}
    if not values['proponent']:
        errors['proponent'] = 'Enter a contact person.'
    if not values['email'] or '@' not in values['email']:
        errors['email'] = 'Enter a valid contact email.'
    unit = db.session.get(ImplementingUnit, values['unit_id']) if values['unit_id'] else None
    choice = values['unit_choice']
    affiliation = choice.removeprefix('affiliation:') if choice.startswith('affiliation:') else None
    campus = db.session.get(Campus, call.campus_id)
    if choice and not values['unit_id'] and affiliation is None:
        errors['unit_id'] = 'Choose a listed unit or Other / not listed.'
    elif affiliation is not None and affiliation not in campus_affiliations(campus):
        errors['unit_id'] = 'Choose a unit listed for this campus.'
    elif values['unit_id'] and not unit:
        errors['unit_id'] = 'Choose a listed implementing unit.'
    elif unit and unit.campus_id != call.campus_id:
        errors['unit_id'] = 'Choose a unit listed for this campus.'
    elif unit:
        values['department_name'] = unit.name
        values['raw_unit_name'] = ''
    elif affiliation:
        values['department_name'] = affiliation
        values['raw_unit_name'] = affiliation
        values['college'] = affiliation
    else:
        values['department_name'] = values['raw_unit_name'] or values['department_name'] or 'Other / not listed'
    values['contact'] = values['contact'] or values['email']
    return errors


def _form_context(call, values, errors, heading, previous=None, document_error=None,
                  attempted=False):
    campus = db.session.get(Campus, call.campus_id)
    units = ImplementingUnit.query.filter_by(campus_id=call.campus_id).order_by(
        ImplementingUnit.kind, ImplementingUnit.name).all()
    affiliations = [name for name in campus_affiliations(campus)
                    if name not in {unit.name for unit in units}]
    year = tracking.cycle_for(call)
    deadline = tracking.correction_deadline(previous) if previous else None
    if not deadline and call.deadline_at:
        deadline = call.deadline_at + timedelta(hours=8)
    return dict(call=call, values=values, errors=errors, heading=heading, previous=previous,
                local_deadline=deadline,
                campus_name=campus.name if campus else 'Your campus',
                planning_year=year, units=units, affiliations=affiliations, attempted=attempted)


@public_bp.route('/proposals/<token>', methods=['GET', 'POST'])
def submit(token):
    call = _call(token)
    now = datetime.utcnow()
    if not call.is_open or call.deadline_at is None or now > call.deadline_at:
        return render_template('public/closed.html', call=call), 410
    if now < (call.opens_at or now):
        return render_template('public/closed.html', call=call), 410
    session.setdefault('proposal_sender', secrets.token_urlsafe(24))
    if request.method == 'POST':
        if _limited(f'submit:{call.id}:{request.remote_addr or "unknown"}'):
            abort(429, description='Too many submissions. Wait a moment and try again.')
        values = _form_values()
        errors = _validate(values, call)
        try:
            upload = request.files.get('proposal')
            if not upload or not upload.filename:
                raise ValueError('Choose a PDF or DOCX document.')
            if errors:
                raise ValueError('Choose the proposal file again after correcting the fields below.')
            fingerprint, receipt_key = _submission_keys(call, values, upload)
            tracking.reserve_sqlite_writer()
            call = ProposalCall.query.filter_by(id=call.id).populate_existing().with_for_update().one()
            existing = DepartmentProposal.query.filter_by(call_id=call.id, version=1).filter(
                DepartmentProposal.document['submission_fingerprint'].as_string() == fingerprint
            ).with_for_update().first()
            if existing:
                if not hmac.compare_digest(existing.receipt_token, receipt_key):
                    errors['proposal'] = ('This proposal has already been submitted. Use the original '
                                          'receipt or contact your campus coordinator.')
                    return render_template('public/form.html', **_form_context(
                        call, values, errors, 'Submit a Department Proposal', attempted=True)), 409
                return render_template('public/receipt.html', proposal=existing, call=call,
                    status_url=url_for('public.status', token=existing.receipt_token))
            if not call.is_open or not call.deadline_at or datetime.utcnow() > call.deadline_at:
                return render_template('public/closed.html', call=call), 410
            document, extracted = save_document(upload)
            document['submission_fingerprint'] = fingerprint
            values['title'] = values['title'] or extracted.get('title', '')
        except ValueError as exc:
            errors['proposal'] = str(exc)
            document = None
        if not errors:
            proposal = _submission(call, values, document, receipt_key=receipt_key)
            notify_campus_coordinators(call.campus_id, 'New department proposal submitted',
                workflow_message(f'{proposal.reference} v{proposal.version} from {proposal.department_name} is ready for review.',
                    'proposal', proposal.id, call.campus_id), 'workflow', commit=False)
            db.session.commit()
            return render_template('public/receipt.html', proposal=proposal, call=call,
                                   status_url=url_for('public.status',
                                                      token=proposal.receipt_token))
    else:
        values = dict.fromkeys(_TEXT_FIELDS, '')
        values['unit_id'] = None
        values['unit_choice'] = ''
        errors = {}
    return render_template('public/form.html',
                           **_form_context(call, values, errors,
                                           'Submit a Department Proposal',
                                           attempted=request.method == 'POST'))


@public_bp.route('/proposals/status/<token>')
def status(token):
    proposal = DepartmentProposal.query.filter_by(receipt_token=token).order_by(
        DepartmentProposal.version.desc()).first_or_404()
    versions = DepartmentProposal.query.filter_by(receipt_token=token).order_by(
        DepartmentProposal.version).all()
    doc_token = docs.make_token('proposal', proposal, public=True)
    call = db.session.get(ProposalCall, proposal.call_id)
    revision_open = tracking.revision_open(proposal, call)
    return render_template('public/status.html', proposal=proposal, versions=versions,
        view_url=docs.viewer_url(doc_token, request.full_path.rstrip('?')),
        download_url=url_for('hub.document_download', token=doc_token),
        actions=tracking.timeline(proposal.reference),
        state=tracking.tracking_state(proposal), revision_open=revision_open)


@public_bp.route('/proposals/status/<token>/revise', methods=['GET', 'POST'])
def revise(token):
    previous = DepartmentProposal.query.filter_by(receipt_token=token).order_by(
        DepartmentProposal.version.desc()).first_or_404()
    call = db.session.get(ProposalCall, previous.call_id)
    if not tracking.revision_open(previous, call):
        return render_template('public/closed.html', call=call, revision=True), 410
    if request.method == 'POST':
        if _limited(f'revise:{previous.id}:{request.remote_addr or "unknown"}'):
            abort(429, description='Too many submissions. Wait a moment and try again.')
        values = _form_values()
        errors = _validate(values, call)
        if not values['unit_choice'] and not request.form.get('raw_unit_name') and not request.form.get('department_name'):
            values['department_name'] = previous.department_name
            values['raw_unit_name'] = previous.raw_unit_name or ''
        if not request.form.get('contact'):
            values['contact'] = (values['email'] if previous.contact == previous.email
                                 else previous.contact)
        if not request.form.get('title'):
            values['title'] = previous.title or ''
        upload = request.files.get('proposal')
        document = previous.document
        if previous.requires_new_pdf and upload and not upload.filename.lower().endswith('.pdf'):
            errors['proposal'] = 'Choose a replacement PDF for this correction.'
        elif upload and upload.filename:
            try:
                if previous.requires_new_pdf:
                    original = docs.private_file((previous.document or {}).get('path'))
                    if original and original.is_file():
                        content = upload.stream.read(10 * 1024 * 1024 + 1)
                        upload.stream.seek(0)
                        if content == original.read_bytes():
                            raise ValueError('This PDF matches the previous version. Choose the corrected PDF.')
                document, extracted = save_document(upload)
                values['title'] = (request.form.get('title', '').strip()
                                   or extracted.get('title', '') or values['title'])
            except ValueError as exc:
                errors['proposal'] = str(exc)
        elif previous.requires_new_pdf:
            errors['proposal'] = 'A new PDF is required for this correction.'
        if not errors:
            proposal = _submission(call, values, document, previous=previous)
            notify_campus_coordinators(call.campus_id, 'Proposal revision resubmitted',
                workflow_message(f'{proposal.reference} v{proposal.version} from {proposal.department_name} is ready for review.',
                    'proposal', proposal.id, call.campus_id), 'workflow', commit=False)
            db.session.commit()
            return redirect(url_for('public.status', token=proposal.receipt_token))
    else:
        values = {key: getattr(previous, key, '') or '' for key in _TEXT_FIELDS}
        values['unit_id'] = previous.unit_id
        values['unit_choice'] = (str(previous.unit_id) if previous.unit_id else
                                 'affiliation:' + previous.college if previous.college and
                                 previous.college in campus_affiliations(db.session.get(Campus, call.campus_id)) else '')
        errors = {}
    return render_template('public/form.html',
                           **_form_context(call, values, errors,
                                           'Submit a Revised Proposal', previous,
                                           attempted=request.method == 'POST'))
