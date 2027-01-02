"""Focused checks for Simple Hub step 1: intake, masterlists, coverage, tracking."""
import io
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest
from flask import g

from app import create_app
from app.models import db
from app.models.event import Campus
from app.models.user import User
from app.models.simple_hub import (CallMemorandum, ProposalCall, DepartmentProposal,
                                   ProposalMasterlist, ProposalMasterlistItem, ApprovalDocument, ApprovalRecord,
                                   ImplementingUnit,
                                   WorkflowAction)
from app.services import hub_documents as docs
from app.services import hub_tracking as tracking


@pytest.fixture
def app(tmp_path):
    instance = create_app('testing')
    instance.config['PRIVATE_UPLOAD_FOLDER'] = str(tmp_path)
    instance.config['SERVER_NAME'] = 'localhost'
    with instance.app_context():
        db.create_all()
        campuses = Campus.query.order_by(Campus.id).limit(2).all()
        users = {}
        for key, role, campus_id in (('director', 'director', campuses[0].id),
                                     ('coordinator_a', 'coordinator', campuses[0].id),
                                     ('coordinator_b', 'coordinator', campuses[1].id),
                                     ('volunteer', 'volunteer', campuses[0].id)):
            user = User(name=key, email=f'{key}@test.com', role=role,
                        campus_id=campus_id, sex='male')
            user.set_password('a-strong-password')
            db.session.add(user)
            db.session.flush()
            users[key] = user.id
        instance.extra = dict(users=users, campus_a=campuses[0].id, campus_b=campuses[1].id)
        yield instance


def login(client, app, key=None):
    g.pop('_login_user', None)
    if key is None:
        return client
    user = db.session.get(User, app.extra['users'][key])
    with client.session_transaction() as session:
        session['_user_id'] = str(user.id)
        session['_fresh'] = True
        session['auth_version'] = user.auth_version
    return client


def pdf(name='proposal.pdf'):
    return (io.BytesIO(b'%PDF-1.4 sample'), name)


def make_call(app, opens=None, deadline=None, is_open=True):
    with app.app_context():
        memo = CallMemorandum(reference='MEM-2026-0001', title='Call for proposals',
                              target_campuses=[app.extra['campus_a']],
                              document={'path': 'memo.pdf', 'name': 'Memo.pdf'},
                              status='released')
        call = ProposalCall(reference='CALL-2026-0001', memorandum_id=memo.id,
                            campus_id=app.extra['campus_a'], opens_at=opens or datetime.utcnow() - timedelta(days=1),
                            deadline_at=deadline or datetime.utcnow() + timedelta(days=2),
                            public_token='public-token-1', is_open=is_open)
        db.session.add_all([memo, call])
        db.session.commit()
        return call.id, memo.id


def make_proposal(app, call_id, status='submitted', name='Office A', version=1,
                  replaces_id=None, receipt='receipt-a'):
    with app.app_context():
        call = db.session.get(ProposalCall, call_id)
        proposal = DepartmentProposal(reference=f'DP-{receipt}-{version:04d}', version=version,
            call_id=call_id, campus_id=call.campus_id, department_name=name,
            proponent='Juan', contact='123', email='a@psu.edu', status=status,
            replaces_id=replaces_id, receipt_token=receipt,
            document={'path': f'{receipt}.pdf', 'name': f'{name}.pdf'})
        db.session.add(proposal)
        db.session.flush()
        tracking.record_action(proposal.reference, version, status, 'Test setup',
                               actor_label=name)
        db.session.commit()
        folder = Path(app.config['PRIVATE_UPLOAD_FOLDER']) / 'proposals'
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f'{receipt}.pdf').write_bytes(b'%PDF-1.4 sample')
        return proposal.id


@pytest.mark.parametrize('status,expected', [
    ('draft', ['current', 'upcoming']),
    ('endorsed', ['done', 'current']),
    ('returned', ['blocked', 'upcoming']),
    ('confirmed', ['done', 'done']),
])
def test_proposal_progress_uses_exact_masterlist_membership(app, status, expected):
    call_id, _ = make_call(app)
    proposal_id = make_proposal(app, call_id, status='endorsed')
    batch = ProposalMasterlist(reference='PROGRESS', version=1, call_id=call_id,
        campus_id=app.extra['campus_a'], status=status,
        endorsed_at=datetime(2026, 12, 1), confirmed_at=datetime(2026, 12, 2))
    db.session.add(batch)
    db.session.flush()
    item = ProposalMasterlistItem(masterlist_id=batch.id, proposal_id=proposal_id, proposal_version=1)
    db.session.add(item)
    db.session.commit()
    coordinator = login(app.test_client(), app, 'coordinator_a')
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    query = f'/api/v1/workspaces/proposals?year={year}&tab=submissions&record={proposal_id}'
    progress = coordinator.get(query).json['selected']['progress']
    assert [step['state'] for step in progress] == expected
    if status in ('endorsed', 'confirmed'):
        assert progress[0]['date'] == '2026-12-01T00:00:00'
    if status == 'confirmed':
        assert progress[1]['date'] == '2026-12-02T00:00:00'
    item.proposal_version = 2
    db.session.commit()
    assert [step['state'] for step in coordinator.get(query).json['selected']['progress']] == ['upcoming', 'upcoming']


def test_proposal_progress_revision_and_draft_visibility(app):
    call_id, _ = make_call(app)
    old_id = make_proposal(app, call_id, status='endorsed')
    batch = ProposalMasterlist(reference='PROGRESS', call_id=call_id,
        campus_id=app.extra['campus_a'], status='returned')
    db.session.add(batch)
    db.session.flush()
    revised = ProposalMasterlist(reference='PROGRESS', version=2, call_id=call_id,
        campus_id=app.extra['campus_a'], status='draft', replaces_id=batch.id)
    db.session.add(revised)
    db.session.flush()
    db.session.add(ProposalMasterlistItem(masterlist_id=revised.id, proposal_id=old_id, proposal_version=1))
    db.session.commit()
    coordinator = login(app.test_client(), app, 'coordinator_a')
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    query = f'/api/v1/workspaces/proposals?year={year}&tab=submissions&record={old_id}'
    assert coordinator.get(query).json['selected']['progress'][0]['meta'] == 'Awaiting resubmission'
    new_id = make_proposal(app, call_id, status='confirmed', version=2, replaces_id=old_id)
    assert [step['state'] for step in coordinator.get(query.replace(f'record={old_id}', f'record={new_id}')).json['selected']['progress']] == ['upcoming', 'upcoming']
    director = login(app.test_client(), app, 'director')
    assert director.get(query).status_code == 404
    revised.status = 'endorsed'
    db.session.commit()
    assert director.get(query).json['selected']['progress'][0]['state'] == 'done'
    other = login(app.test_client(), app, 'coordinator_b')
    assert other.get(query).status_code == 404


def test_returned_masterlist_requires_audited_correction_response(app):
    call_id, _ = make_call(app)
    proposal_id = make_proposal(app, call_id, status='accepted')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    assert coordinator.post('/hub/masterlists', data={
        'call_id': call_id, 'proposal_id': proposal_id}).status_code == 302
    batch = ProposalMasterlist.query.one()
    assert coordinator.post(f'/hub/masterlists/{batch.id}/endorse').status_code == 302
    director = login(app.test_client(), app, 'director')
    returned = director.post(f'/hub/masterlists/{batch.id}/return', data={'note': 'Correct campus coverage.'})
    assert returned.status_code == 302 and '/workspaces/annual?' in returned.location
    revised = ProposalMasterlist.query.filter_by(replaces_id=batch.id).one()
    coordinator = login(coordinator, app, 'coordinator_a')
    for note in ('', '  ', 'ab', 'x' * 2001):
        assert coordinator.post(f'/hub/masterlists/{revised.id}/endorse',
            data={'correction_response': note}).status_code == 400
        db.session.refresh(revised)
        assert revised.status == 'draft'
    note = 'Reviewed and corrected campus coverage.'
    assert coordinator.post(f'/hub/masterlists/{revised.id}/endorse',
        data={'correction_response': note}).status_code == 302
    review = WorkflowAction.query.filter_by(reference=revised.reference,
        version=revised.version, action='Coordinator correction response').one()
    assert review.reason == note and review.actor_id == app.extra['users']['coordinator_a']
    director = login(director, app, 'director')
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    selected = director.get(f'/api/v1/workspaces/proposals?year={year}&tab=masterlist&record={revised.id}').json['selected']
    assert selected['correction_response'] == note
    assert selected['previous_return_note'] == 'Correct campus coverage.'


def test_revised_membership_keeps_carried_and_replaces_with_latest_accepted(app):
    call_id, _ = make_call(app)
    old_id = make_proposal(app, call_id, status='accepted', receipt='carried')
    other_id = make_proposal(app, call_id, status='endorsed', receipt='unrelated')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    coordinator.post('/hub/masterlists', data={'call_id': call_id, 'proposal_id': old_id})
    original = ProposalMasterlist.query.one()
    assert coordinator.post(f'/hub/masterlists/{original.id}/endorse').status_code == 302
    director = login(app.test_client(), app, 'director')
    assert director.post(f'/hub/masterlists/{original.id}/return', data={'note': 'Use latest revision.'}).status_code == 302
    revised = ProposalMasterlist.query.filter_by(replaces_id=original.id).one()
    coordinator = login(coordinator, app, 'coordinator_a')
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    query = f'/api/v1/workspaces/proposals?year={year}&tab=masterlist&record={revised.id}'
    options = coordinator.get(query).json['selected']['membership_options']
    assert {row['id'] for row in options} == {old_id}
    assert next(row for row in options if row['id'] == old_id)['selectable']
    save = f'/hub/masterlists/{revised.id}/items'
    assert coordinator.post(save, data={'proposal_id': old_id, 'expected_membership': f'{old_id}:1'}).status_code == 302
    assert coordinator.post(save, data={'proposal_id': [old_id, other_id]}).status_code == 400
    assert coordinator.post(save, data={'proposal_id': []}).status_code == 400
    new_id = make_proposal(app, call_id, status='submitted', version=2,
                           replaces_id=old_id, receipt='carried')
    coordinator = login(coordinator, app, 'coordinator_a')
    payload = coordinator.get(query).json
    assert payload['selected']['previous_return_note'] == 'Use latest revision.'
    assert not next(row for row in payload['selected']['membership_options'] if row['id'] == old_id)['selectable']
    assert new_id not in {row['id'] for row in payload['selected']['membership_options']}
    assert next(row for row in payload['rows'] if row['id'] == revised.id)['item_count'] == 0
    assert coordinator.post(save, data={'proposal_id': old_id}).status_code == 409
    db.session.get(DepartmentProposal, new_id).status = 'accepted'
    db.session.commit()
    options = coordinator.get(query).json['selected']['membership_options']
    assert {row['id'] for row in options} == {old_id, new_id}
    assert coordinator.post(save, data={'proposal_id': new_id, 'expected_membership': f'{old_id}:1'}).status_code == 302
    db.session.expire_all()
    assert {item.proposal_id for item in original.items} == {old_id}
    assert {item.proposal_id for item in revised.items} == {new_id}
    assert coordinator.post(f'/hub/masterlists/{revised.id}/endorse').status_code == 400
    assert coordinator.post(f'/hub/masterlists/{revised.id}/endorse',
        data={'correction_response': 'Replaced with accepted revision two.'}).status_code == 302


def test_director_planning_preview_is_private_and_never_publishes(app):
    from reportlab.pdfgen.canvas import Canvas
    from zipfile import ZipFile

    url = '/hub/calls/planning-suggestions'
    assert login(app.test_client(), app, 'coordinator_a').post(url).status_code == 403
    director = login(app.test_client(), app, 'director')
    folder = Path(app.config['PRIVATE_UPLOAD_FOLDER']) / 'proposals'
    before = set(folder.glob('*'))

    def preview(*lines):
        stream = io.BytesIO()
        document = Canvas(stream)
        for index, line in enumerate(lines):
            document.drawString(50, 790 - index * 22, line)
        document.save()
        stream.seek(0)
        response = director.post(url, data={'planning_reference_document': (stream, 'agenda.pdf')})
        assert response.cache_control.no_store
        return response.json['values']

    assert preview('Planning reference ID: PLAN-27', 'University activity target: 100') == {
        'planning_reference_id': 'PLAN-27', 'university_target': '100'}
    assert preview('Planning reference ID: A', 'Extension agenda ID: B', 'University target: 0') == {}
    assert preview('University target: 10', 'University activity target: 20', 'Campus commitment: 10') == {}
    assert preview('University target: 1.5', 'Planning reference ID: A', 'continued') == {}
    stream = io.BytesIO()
    with ZipFile(stream, 'w') as archive:
        archive.writestr('word/document.xml',
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:p><w:r><w:t>Extension agenda identifier: REI-27</w:t></w:r></w:p></w:document>')
    stream.seek(0)
    assert director.post(url, data={'planning_reference_document': (stream, 'agenda.docx')}).json == {
        'values': {'planning_reference_id': 'REI-27'}}
    assert not CallMemorandum.query.count()
    assert set(folder.glob('*')) == before


def test_campus_memo_suggestions_do_not_open_call(app):
    from reportlab.pdfgen.canvas import Canvas

    director = login(app.test_client(), app, 'director')
    director.post('/hub/calls/new', data={'title': 'Annual call', 'year': '2026', 'university_target': '40'})
    memo = CallMemorandum.query.first()
    url = f'/hub/calls/{memo.id}/memo-suggestions'
    assert director.post(url, data={'campus_memorandum': pdf()}).status_code == 403
    client = login(app.test_client(), app, 'coordinator_a')

    def preview(*lines):
        stream = io.BytesIO()
        document = Canvas(stream)
        for index, line in enumerate(lines):
            document.drawString(50, 790 - index * 22, line)
        document.save()
        stream.seek(0)
        response = client.post(url, data={'campus_memorandum': (stream, 'campus.pdf')})
        assert response.cache_control.no_store
        return response.json['values']

    assert preview('Submission period (days): 30', 'Campus commitment: 12') == {
        'close_in_days': 30, 'campus_commitment': 12}
    assert preview('Submission period (days): 366', 'Campus commitment: 0') == {}
    assert preview('Submission period (days): 1', 'Campus commitment: 10',
                   'Campus commitment: 12') == {'close_in_days': 1}
    assert preview('University target: 40', 'Submission period: 30') == {}
    assert not ProposalCall.query.filter_by(memorandum_id=memo.id, is_open=True).first()


def test_intake_deadline_and_file_validation(app):
    client = login(app.test_client(), app, 'director')
    response = client.post('/hub/calls/new', data={
        'title': 'Call for proposals', 'year': '2026',
        'university_target': '10'}, content_type='multipart/form-data')
    assert response.status_code == 302
    memo = CallMemorandum.query.first()
    assert memo.status == 'released'
    coordinator = login(app.test_client(), app, 'coordinator_a')
    response = coordinator.post(f'/hub/calls/{memo.id}/open', data={
        'memo_confirmed': '1', 'close_in_days': '1', 'campus_commitment': '3'})
    assert response.status_code == 302
    call = ProposalCall.query.filter_by(memorandum_id=memo.id,
                                        campus_id=app.extra['campus_a']).first()
    assert call.is_open and call.public_token
    anonymous = login(app.test_client(), app, None)
    page = anonymous.get(f'/public/proposals/{call.public_token}')
    assert page.status_code == 200
    bad = anonymous.post(f'/public/proposals/{call.public_token}', data={
        'proponent': 'Juan', 'email': '',
        'proposal': pdf()}, content_type='multipart/form-data')
    assert bad.status_code == 200
    assert 'Enter a valid contact email' in bad.get_data(as_text=True)
    good = anonymous.post(f'/public/proposals/{call.public_token}', data={
        'department_name': 'Office A', 'proponent': 'Juan', 'contact': '123',
        'email': 'a@psu.edu', 'proposal': pdf()}, content_type='multipart/form-data')
    assert good.status_code == 200
    assert 'Submission Received' in good.get_data(as_text=True)
    assert DepartmentProposal.query.count() == 1


def test_short_public_submission_and_document_reuse(app):
    call_id, _ = make_call(app)
    call = db.session.get(ProposalCall, call_id)
    unit = ImplementingUnit(campus_id=call.campus_id, kind='department',
                            name='Budget Office', is_verified=True)
    db.session.add(unit)
    db.session.commit()
    client = app.test_client()
    form = client.get(f'/public/proposals/{call.public_token}').get_data(as_text=True)
    assert 'Planning alignment' not in form
    assert 'Contact number or address' not in form
    assert 'College (if applicable)' not in form
    assert 'Proposal title (optional)' not in form

    submitted = client.post(f'/public/proposals/{call.public_token}', data={
        'unit_id': str(unit.id), 'proponent': 'Maria', 'email': 'maria@psu.edu',
        'proposal': pdf('budget.pdf')}, content_type='multipart/form-data')
    assert submitted.status_code == 200
    proposal = DepartmentProposal.query.filter_by(unit_id=unit.id).first()
    assert proposal.department_name == 'Budget Office'
    assert proposal.contact == proposal.email == 'maria@psu.edu'

    proposal.status = 'returned'
    proposal.requires_new_pdf = False
    db.session.commit()
    revised = client.post(f'/public/proposals/status/{proposal.receipt_token}/revise', data={
        'unit_id': str(unit.id), 'proponent': 'Maria', 'email': 'maria@psu.edu'},
        content_type='multipart/form-data')
    assert revised.status_code == 302
    latest = DepartmentProposal.query.filter_by(receipt_token=proposal.receipt_token).order_by(
        DepartmentProposal.version.desc()).first()
    assert latest.version == 2 and latest.document == proposal.document


def test_unlisted_unit_needs_no_name_field(app):
    call_id, _ = make_call(app)
    call = db.session.get(ProposalCall, call_id)
    client = app.test_client()
    form = client.get(f'/public/proposals/{call.public_token}').get_data(as_text=True)
    assert 'name="raw_unit_name"' not in form

    response = client.post(f'/public/proposals/{call.public_token}', data={
        'proponent': 'Maria', 'email': 'maria@psu.edu',
        'proposal': pdf('other.pdf')}, content_type='multipart/form-data')
    assert response.status_code == 200
    proposal = DepartmentProposal.query.filter_by(email='maria@psu.edu').one()
    assert proposal.department_name == 'Other / not listed'
    assert proposal.unit_id is None and proposal.uncatalogued and not proposal.unit_verified

    proposal.status = 'returned'
    proposal.requires_new_pdf = False
    db.session.commit()
    revised = client.post(f'/public/proposals/status/{proposal.receipt_token}/revise', data={
        'proponent': 'Maria', 'email': 'maria@psu.edu'}, content_type='multipart/form-data')
    assert revised.status_code == 302
    latest = DepartmentProposal.query.filter_by(receipt_token=proposal.receipt_token).order_by(
        DepartmentProposal.version.desc()).first()
    assert latest.department_name == proposal.department_name and latest.uncatalogued


def test_lingayen_affiliations_are_campus_scoped_proposal_choices(app):
    call_id, _ = make_call(app)
    call = db.session.get(ProposalCall, call_id)
    assert db.session.get(Campus, call.campus_id).name == 'Lingayen'
    client = app.test_client()
    form = client.get(f'/public/proposals/{call.public_token}').get_data(as_text=True)
    assert 'College of Computing Sciences (CCS)' in form
    assert 'College of Engineering and Architecture (CEA)' not in form

    foreign = client.post(f'/public/proposals/{call.public_token}', data={
        'unit_id': 'affiliation:College of Engineering and Architecture (CEA)',
        'proponent': 'Maria', 'email': 'maria@psu.edu', 'proposal': pdf('foreign.pdf')},
        content_type='multipart/form-data')
    assert 'Choose a unit listed for this campus.' in foreign.get_data(as_text=True)
    assert DepartmentProposal.query.count() == 0

    selected = client.post(f'/public/proposals/{call.public_token}', data={
        'unit_id': 'affiliation:College of Computing Sciences (CCS)',
        'proponent': 'Maria', 'email': 'maria@psu.edu', 'proposal': pdf('lingayen.pdf')},
        content_type='multipart/form-data')
    assert selected.status_code == 200
    proposal = DepartmentProposal.query.one()
    assert proposal.department_name == proposal.college == 'College of Computing Sciences (CCS)'
    assert proposal.uncatalogued and not proposal.unit_verified


def test_revision_uses_full_philippine_day_and_requires_replacement(app, monkeypatch):
    now = datetime(2026, 12, 14, 23, 59, 59)
    monkeypatch.setattr('app.routes.simple_hub.local_now', lambda: now)
    monkeypatch.setattr('app.services.activity_workflow.local_now', lambda: now)
    call_id, _ = make_call(app, deadline=datetime(2026, 1, 1))
    proposal_id = make_proposal(app, call_id)
    original = db.session.get(DepartmentProposal, proposal_id)
    original.call.year = 2026
    db.session.commit()
    staff = login(app.test_client(), app, 'coordinator_a')
    path = f'/hub/proposals/{proposal_id}'
    assert staff.post(path + '/return', data=dict(note='Fix budget', needs_new_pdf='yes',
        return_deadline='2026-12-14')).status_code == 302
    assert staff.post(path + '/accept').status_code == 409
    client = login(app.test_client(), app, None)
    status = '/public/proposals/status/receipt-a'
    api = '/api/v1/public/status/receipt-a'
    assert client.get(api).json['revision_open']
    assert '11:59 PM Philippine time' in client.get(status).text
    assert '11:59 PM Philippine time' in client.get(status + '/revise').text
    same = client.post(status + '/revise', data=dict(
        department_name='Office A', proponent='Juan', email='a@psu.edu', proposal=pdf('renamed.pdf')))
    assert 'matches the previous version' in same.text
    original.return_deadline = datetime(2026, 12, 14)
    db.session.commit()
    assert client.get(api).json['revision_open']
    original.call.is_open = False
    db.session.commit()
    assert client.get(status + '/revise').status_code == 410
    original.call.is_open = True
    db.session.commit()
    now = datetime(2026, 12, 15)
    assert not client.get(api).json['revision_open']
    assert client.post(status + '/revise', data={'proposal': pdf()}).status_code == 410


def test_return_and_revision_keep_history(app, monkeypatch):
    now = datetime(2026, 12, 10, 12)
    monkeypatch.setattr('app.routes.simple_hub.local_now', lambda: now)
    monkeypatch.setattr('app.services.activity_workflow.local_now', lambda: now)
    call_id, _ = make_call(app, opens=now - timedelta(days=1), deadline=now + timedelta(days=2))
    db.session.get(ProposalCall, call_id).year = now.year
    db.session.commit()
    proposal_id = make_proposal(app, call_id)
    client = login(app.test_client(), app, 'coordinator_a')
    result = client.post(f'/hub/proposals/{proposal_id}/return', data={
        'note': 'Fix the budget page', 'needs_new_pdf': 'yes',
        'return_deadline': (now.date() + timedelta(days=3)).isoformat()})
    assert result.status_code == 302
    original = db.session.get(DepartmentProposal, proposal_id)
    assert original.status == 'returned'
    assert original.decision_note == 'Fix the budget page A new PDF is required.'
    assert original.requires_new_pdf is True
    assert original.return_deadline is not None
    anonymous = login(app.test_client(), app, None)
    status_url = f'/public/proposals/status/{original.receipt_token}'
    status_page = anonymous.get(status_url).text
    assert status_page.index('Fix the budget page') < status_page.index('Submit a Revision')
    assert status_page.index('Correction deadline') < status_page.index('Submit a Revision')
    revision_page = anonymous.get(status_url + '/revise').text
    assert 'Replacement PDF required' in revision_page and 'Fix the budget page' in revision_page
    revised = anonymous.post(status_url + '/revise', data={
        'department_name': 'Office A', 'proponent': 'Juan', 'contact': '123',
        'email': 'a@psu.edu', 'proposal': (io.BytesIO(b'%PDF-1.4 corrected budget'), 'revised.pdf')},
        content_type='multipart/form-data')
    assert revised.status_code == 302
    versions = DepartmentProposal.query.filter_by(receipt_token=original.receipt_token).order_by(
        DepartmentProposal.version).all()
    assert [row.version for row in versions] == [1, 2]
    assert versions[1].replaces_id == original.id
    assert versions[1].reference == original.reference
    client = login(client, app, 'coordinator_a')
    result = client.get(f'/api/v1/workspaces/proposals?tab=submissions&year=2026&record={versions[1].id}').json
    assert result['submission_total'] == result['filter_counts']['all'] == 1
    assert [row['id'] for row in result['rows']] == [versions[1].id]
    history = result['selected']['workflow']['history']
    assert {row['version'] for row in history} == {1, 2}
    assert 'proposal file' in history[-1]['reason']
    assert any('Fix the budget' in (row['reason'] or '') for row in history)
    assert original.status == 'returned'
    assert len(WorkflowAction.query.filter_by(reference=original.reference).all()) >= 2


def test_acceptance_verifies_unit_and_tabs_share_membership(app):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id)
    make_proposal(app, call_id, receipt='other', name='Office B')
    client = login(app.test_client(), app, 'coordinator_a')
    assert client.post(f'/hub/proposals/{first}/accept').status_code == 302
    assert db.session.get(DepartmentProposal, first).unit_verified
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    query = f'/api/v1/workspaces/proposals?year={year}&call_id={call_id}&tab='
    detail = query + f'submissions&record={first}'
    include = client.get(detail).json['selected']['include_action']
    assert client.post(include).status_code == 302
    submissions = client.get(detail).json
    assert not submissions['selected']['include_action']
    assert not next(row for row in submissions['rows'] if row['id'] == first)['include']
    lists = client.get(query + 'masterlist').json
    for data in (submissions, lists):
        assert data['submission_total'] == 2 and data['masterlist_total'] == 1
    assert lists['selected']['unit_coverage'] == '1 / 1 units verified'
    assert lists['selected']['readiness']['can_endorse']


def test_director_dashboard_shortcut_only_for_one_pending_masterlist(app):
    from urllib.parse import parse_qs, urlsplit
    from tests.html_helpers import parse_html

    call_id, _ = make_call(app)
    year = tracking.cycle_for(db.session.get(ProposalCall, call_id))
    campus = app.extra['campus_a']
    pending = ProposalMasterlist(reference='ML-PENDING', call_id=call_id, campus_id=campus)
    other = ProposalMasterlist(reference='ML-OTHER', call_id=call_id, campus_id=campus)
    db.session.add_all([pending, other])
    db.session.commit()
    client = login(app.test_client(), app, 'director')

    def shortcuts(period=year, scope=campus):
        response = client.get(f'/workspace/overview?year={period}&campus_id={scope}')
        assert response.status_code == 200
        links = parse_html(response.text).all('a')
        return [parse_qs(urlsplit(link.attrs['href']).query) for link in links
                if link.text.startswith('Review ') and link.text.endswith(' masterlist')]

    assert not shortcuts()
    pending.status = 'endorsed'
    db.session.commit()
    link, = shortcuts()
    assert link == dict(tab=['masterlist'], year=[str(year)], record=[str(pending.id)], campus_id=[str(campus)])
    assert not shortcuts(year - 1)
    assert not shortcuts(scope=app.extra['campus_b'])
    other.status = 'endorsed'
    db.session.commit()
    assert not shortcuts()
    pending.status = 'confirmed'
    db.session.commit()
    assert shortcuts()[0]['record'] == [str(other.id)]
    login(client, app, 'coordinator_a')
    assert not shortcuts()


def test_masterlist_endorsement_freezes_versions(app):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id, status='accepted', name='Office A')
    second = make_proposal(app, call_id, status='accepted', name='Office B', receipt='receipt-b')
    client = login(app.test_client(), app, 'coordinator_a')
    result = client.post('/hub/masterlists', data={'call_id': str(call_id),
        'proposal_id': [str(first), str(second)]})
    assert result.status_code == 302
    masterlist = ProposalMasterlist.query.first()
    assert [item.proposal_version for item in masterlist.items] == [1, 1]
    assert client.post(f'/hub/masterlists/{masterlist.id}/endorse').status_code == 302
    assert masterlist.status == 'endorsed'
    assert all(db.session.get(DepartmentProposal, item.proposal_id).status == 'endorsed'
               for item in masterlist.items)


def test_masterlist_rejects_superseded_revision_at_selection_and_endorsement(app):
    call_id, _ = make_call(app)
    old_id = make_proposal(app, call_id, status='accepted')
    client = login(app.test_client(), app, 'coordinator_a')
    assert client.post('/hub/masterlists', data={
        'call_id': str(call_id), 'proposal_id': str(old_id)}).status_code == 302
    masterlist = ProposalMasterlist.query.one()
    make_proposal(app, call_id, status='submitted', version=2,
                  replaces_id=old_id)
    assert client.post(f'/hub/masterlists/{masterlist.id}/endorse').status_code == 409
    assert masterlist.status == 'draft'
    assert client.post('/hub/masterlists', data={
        'call_id': str(call_id), 'proposal_id': str(old_id)}).status_code == 409
    assert client.post(f'/hub/masterlists/{masterlist.id}/items', data={
        'proposal_id': str(old_id)}).status_code == 409


def test_masterlist_return_retains_version(app):
    call_id, _ = make_call(app)
    proposal_id = make_proposal(app, call_id, status='accepted', name='Office A')
    client = login(app.test_client(), app, 'coordinator_a')
    client.post('/hub/masterlists', data={'call_id': str(call_id),
                                          'proposal_id': [str(proposal_id)]})
    masterlist = ProposalMasterlist.query.first()
    client.post(f'/hub/masterlists/{masterlist.id}/endorse')
    director = login(app.test_client(), app, 'director')
    result = director.post(f'/hub/masterlists/{masterlist.id}/return',
                           data={'note': 'Attach the missing endorsement'})
    assert result.status_code == 302
    assert masterlist.status == 'returned'
    client = login(client, app, 'coordinator_a')
    revised = client.post(f'/hub/masterlists/{masterlist.id}/revise')
    assert revised.status_code == 302
    versions = ProposalMasterlist.query.filter_by(reference=masterlist.reference).order_by(
        ProposalMasterlist.version).all()
    assert [row.version for row in versions] == [1, 2]
    assert versions[1].replaces_id == masterlist.id
    assert masterlist.status == 'returned'


def test_approval_coverage_gates_confirmation(app):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id, status='accepted', name='Office A')
    second = make_proposal(app, call_id, status='accepted', name='Office B', receipt='receipt-b')
    client = login(app.test_client(), app, 'coordinator_a')
    client.post('/hub/masterlists', data={'call_id': str(call_id),
        'proposal_id': [str(first), str(second)]})
    masterlist = ProposalMasterlist.query.first()
    client.post(f'/hub/masterlists/{masterlist.id}/endorse')
    director = login(app.test_client(), app, 'director')
    assert director.post(f'/hub/masterlists/{masterlist.id}/confirm',
                         data={'confirmation_reference': 'C-1'}).status_code == 409
    result = director.post(f'/hub/masterlists/{masterlist.id}/approval', data={
        'proposal_id': str(first), 'approving_authority': 'Office of the President',
        'approval_identifier': 'APP-1', 'decision_date': '2026-11-20',
        'covered_revision': '1', 'supporting_document': pdf('support.pdf')},
        content_type='multipart/form-data')
    assert result.status_code == 302
    assert ApprovalRecord.query.count() == 1
    assert director.post(f'/hub/masterlists/{masterlist.id}/confirm',
                         data={'confirmation_reference': 'C-1'}).status_code == 409
    assert director.post(f'/hub/masterlists/{masterlist.id}/approval', data={
        'proposal_id': str(second), 'approving_authority': 'Office of the President',
        'approval_identifier': 'APP-2', 'decision_date': '2026-11-21',
        'covered_revision': '1', 'supporting_document': pdf('support2.pdf')},
        content_type='multipart/form-data').status_code == 302
    assert director.post(f'/hub/masterlists/{masterlist.id}/confirm',
                         data={'confirmation_reference': 'C-1'}).status_code == 302
    assert ProposalMasterlist.query.first().status == 'confirmed'
    assert ProposalMasterlist.query.first().confirmation_reference == 'C-1'
    assert all(db.session.get(DepartmentProposal, item.proposal_id).status == 'confirmed'
               for item in masterlist.items)


@pytest.mark.parametrize('inline', [False, True])
def test_shared_group_saves_only_selected_revisions_and_keeps_one_confirmation(app, inline, monkeypatch):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id, status='accepted')
    second = make_proposal(app, call_id, status='accepted', receipt='receipt-b', version=2)
    third = make_proposal(app, call_id, status='accepted', receipt='receipt-c')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    assert coordinator.post('/hub/masterlists', data={
        'call_id': call_id, 'proposal_id': [first, second, third],
    }).status_code == 302
    masterlist = ProposalMasterlist.query.one()
    path = f'/hub/masterlists/{masterlist.id}'
    assert coordinator.post(path + '/endorse').status_code == 302
    assert coordinator.post(path + '/approval-group').status_code == 403

    director = login(app.test_client(), app, 'director')
    fields = dict(approving_authority='Office of the President',
                  approval_identifier='APP-1', decision_date='2026-11-20')
    headers = {'Accept': 'application/json'}
    if not inline:
        assert director.post(path + '/approval-document', data={
            'document_reference': 'SHARED-1', 'shared_document': pdf('shared.pdf'),
        }).status_code == 302
        fields['batch_document_id'] = ApprovalDocument.query.one().id

    def evidence(filename='shared.pdf'):
        return dict(document_reference='SHARED-1', shared_document=pdf(filename)) if inline else {}

    folder = Path(app.config['PRIVATE_UPLOAD_FOLDER']) / 'proposals'
    original_files = set(folder.glob('*'))
    for invalid, status in [([], 400), ([f'{first}:1', f'{first}:1'], 400),
                            ([f'{first}:1', f'{second}:1'], 409),
                            ([f'{first}:1', '9999:1'], 409)]:
        assert director.post(path + '/approval-group', data=dict(fields, revision=invalid, **evidence()),
                             headers=headers).status_code == status
        assert ApprovalRecord.query.count() == 0
        assert ApprovalDocument.query.count() == (0 if inline else 1)
        assert set(folder.glob('*')) == original_files
    revisions = [f'{first}:1', f'{second}:2']
    if inline:
        assert director.post(path + '/approval-group', data=dict(
            fields, revision=revisions, **evidence('shared.docx')), headers=headers).status_code == 400

        def fail_to_record(*args, **kwargs):
            raise RuntimeError('Test tracking failure')

        with monkeypatch.context() as patch:
            patch.setattr(tracking, 'record_action', fail_to_record)
            with pytest.raises(RuntimeError, match='Test tracking failure'):
                director.post(path + '/approval-group', data=dict(fields, revision=revisions, **evidence()))
        assert ApprovalDocument.query.count() == ApprovalRecord.query.count() == 0
        assert set(folder.glob('*')) == original_files

    assert director.post(path + '/approval-group', data=dict(
        fields, revision=revisions, **evidence())).status_code == 302
    document = ApprovalDocument.query.one()
    assert docs.private_file(document.document['path']).is_file()
    fields['batch_document_id'] = document.id
    records = ApprovalRecord.query.order_by(ApprovalRecord.proposal_id).all()
    assert [(r.proposal_id, r.covered_revision, r.batch_document_id) for r in records] == [
        (first, 1, document.id), (second, 2, document.id)]
    assert masterlist.status == 'endorsed'
    assert director.post(path + '/confirm', data={'confirmation_reference': 'C-1'}).status_code == 409
    assert director.post(path + '/approval-group', data=dict(fields, approval_identifier='OTHER',
        revision=[f'{first}:1', f'{third}:1']), headers=headers).status_code == 409
    assert ApprovalRecord.query.count() == 2
    assert records[0].approval_identifier == 'APP-1'

    assert director.post(path + '/approval', data={
        'proposal_id': third, 'approving_authority': 'Separate authority',
        'approval_identifier': 'APP-2', 'decision_date': '2026-11-21',
        'covered_revision': '1', 'supporting_document': pdf('individual.pdf'),
    }).status_code == 302
    assert director.post(path + '/confirm', data={'confirmation_reference': 'C-1'}).status_code == 302
    assert masterlist.status == 'confirmed'
    assert WorkflowAction.query.filter_by(reference=masterlist.reference, stage='confirmed').count() == 1
    assert director.post(path + '/approval-group', data=dict(
        fields, revision=[f'{first}:1']), headers=headers).status_code == 409


def test_approval_pdf_preview_is_director_only_and_never_saves_evidence(app):
    from reportlab.pdfgen.canvas import Canvas

    call, _ = make_call(app)
    proposal = make_proposal(app, call, status='accepted')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    coordinator.post('/hub/masterlists', data={'call_id': call, 'proposal_id': [proposal]})
    masterlist = ProposalMasterlist.query.one()
    path = f'/hub/masterlists/{masterlist.id}'
    url = path + '/approval-suggestions'
    assert coordinator.post(url).status_code == 403
    director = login(app.test_client(), app, 'director')
    assert director.post(url).status_code == 409
    login(coordinator, app, 'coordinator_a').post(path + '/endorse')
    login(director, app, 'director')

    def preview(*lines):
        stream = io.BytesIO()
        pdf_file = Canvas(stream)
        for index, line in enumerate(lines):
            pdf_file.drawString(50, 790 - index * 22, line)
        pdf_file.save()
        stream.seek(0)
        return director.post(url, data={'document': (stream, 'approval.pdf')}).json['values']

    assert preview('Approving Authority: President', 'Authorization ID: A-123',
                   'Decision Date: 20 November 2026') == {
        'approving_authority': 'President', 'approval_identifier': 'A-123', 'decision_date': '2026-11-20'}
    assert preview('Approval ID: A', 'Approval Identifier: B', 'Decision Date: 01/02/2026') == {}
    assert director.post(url, data={'document': pdf()}).json['values'] == {}
    assert not ApprovalDocument.query.count() and not ApprovalRecord.query.count()
    assert masterlist.status == 'endorsed'


@pytest.mark.parametrize('reviews', [False, True])
def test_director_history_and_coverage_after_confirmation(app, reviews):
    app.config['FINDING_REVIEWS_ENABLED'] = reviews
    call_id, memo_id = make_call(app)
    call = db.session.get(ProposalCall, call_id)
    call.memorandum_id = memo_id
    db.session.commit()
    year = tracking.cycle_for(call)
    pid = make_proposal(app, call_id, 'accepted')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    coordinator.post('/hub/masterlists', data=dict(call_id=call_id, proposal_id=pid))
    batch = ProposalMasterlist.query.one()
    path = f'/hub/masterlists/{batch.id}'
    history = f'/workspace/follow-up?period=all&year={year}&review_tab=reviewed'
    director = login(app.test_client(), app, 'director')
    assert batch.reference not in director.get(history).text
    login(coordinator, app, 'coordinator_a')
    assert coordinator.post(path+'/endorse').status_code == 302
    login(director, app, 'director')
    fields = dict(proposal_id=pid, approving_authority='Board', approval_identifier='AUTH-1',
                  decision_date='2026-11-20')
    assert director.post(path+'/approval', data=fields).status_code == 400
    assert director.post(path+'/approval', data=dict(fields, supporting_document=pdf())).status_code == 302
    assert director.post(path+'/confirm', data=dict(confirmation_reference='AUTH-1')).status_code == 302
    result = director.get(history)
    assert 'Confirmed institutional approval' in result.text
    assert 'Recorded institutional approval evidence' in result.text
    assert 'Created masterlist from accepted proposals' in director.get(history+'&page=2').text
    assert batch.reference not in director.get(history.replace(f'year={year}',f'year={year+1}')).text
    assert batch.reference not in director.get(history+f'&campus_id={app.extra["campus_b"]}').text
    if reviews:
        import csv
        from io import StringIO
        rows = list(csv.DictReader(StringIO(director.get(history+'&export=csv').text)))
        confirmed = next(row for row in rows if row['Finding'] == 'Confirmed institutional approval')
        assert confirmed['Record type'] == 'Campus masterlist'
        assert confirmed['Reference'] == f'{batch.reference} v{batch.version}'
        assert confirmed['Reviewed by'] and confirmed['Reviewed on (PHT)']
        assert not confirmed['Evidence'] and not confirmed['Activity']
    api = f'/api/v1/workspaces/proposals?year={year}'
    coverage = director.get(api+'&tab=call').json['rows'][0]['coverage'][0]
    assert coverage['status'] == 'confirmed' and coverage['covered'] == coverage['total'] == 1
    login(coordinator, app, 'coordinator_a')
    selected = coordinator.get(api+f'&tab=masterlist&record={batch.id}').json['selected']
    assert selected['status'] == 'Confirmed' and selected['coverage'] == dict(covered=1,total=1)


def test_confirm_with_evidence_is_atomic_and_cannot_repeat(app):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id, status='accepted')
    second = make_proposal(app, call_id, status='accepted', receipt='receipt-b', version=2)
    coordinator = login(app.test_client(), app, 'coordinator_a')
    assert coordinator.post('/hub/masterlists', data={
        'call_id': call_id, 'proposal_id': [first, second]}).status_code == 302
    masterlist = ProposalMasterlist.query.one()
    path = f'/hub/masterlists/{masterlist.id}'
    assert coordinator.post(path + '/endorse').status_code == 302
    fields = dict(approving_authority='Board', approval_identifier='AUTH-1',
                  decision_date='2026-11-20', confirm_masterlist='1')
    assert coordinator.post(path + '/approval', data=fields).status_code == 403
    director = login(app.test_client(), app, 'director')
    folder = Path(app.config['PRIVATE_UPLOAD_FOLDER']) / 'proposals'
    before = set(folder.glob('*'))
    assert director.post(path + '/approval', data=dict(fields, proposal_id=first,
        covered_revision=1, supporting_document=pdf('partial.pdf'))).status_code == 409
    assert not ApprovalRecord.query.count()
    assert set(folder.glob('*')) == before
    assert masterlist.status == 'endorsed'
    for expected in (302, 409):
        assert director.post(path + '/approval-group', data=dict(fields,
            uncovered_revision=[f'{first}:1', f'{second}:2'], document_reference='AUTH-1',
            shared_document=pdf('all.pdf'))).status_code == expected
    assert masterlist.status == 'confirmed' and masterlist.confirmation_reference == 'AUTH-1'
    destination = director.get(path)
    assert destination.status_code == 302 and f'record={masterlist.id}' in destination.location
    assert 'call_id=' not in destination.location
    assert ApprovalRecord.query.count() == 2
    assert director.post(path + '/confirm', data={'confirmation_reference': 'again'}).status_code == 409
    assert WorkflowAction.query.filter_by(reference=masterlist.reference, stage='confirmed').count() == 1
    coordinator = login(coordinator, app, 'coordinator_a')
    assert f'call_id={call_id}' in coordinator.get(path).location


def test_group_save_for_all_checks_exact_uncovered_revisions(app):
    call_id, _ = make_call(app)
    first = make_proposal(app, call_id, status='accepted')
    second = make_proposal(app, call_id, status='accepted', receipt='receipt-b', version=2)
    third = make_proposal(app, call_id, status='accepted', receipt='receipt-c')
    coordinator = login(app.test_client(), app, 'coordinator_a')
    assert coordinator.post('/hub/masterlists', data={
        'call_id': call_id, 'proposal_id': [first, second, third],
    }).status_code == 302
    masterlist = ProposalMasterlist.query.one()
    path = f'/hub/masterlists/{masterlist.id}'
    assert coordinator.post(path + '/endorse').status_code == 302

    director = login(app.test_client(), app, 'director')
    fields = dict(approving_authority='Office of the President',
                  approval_identifier='AUTH-SHARED', decision_date='2026-11-20')
    assert director.post(path + '/approval', data=dict(fields, proposal_id=first, covered_revision=1,
        approval_identifier='AUTH-INDIVIDUAL', supporting_document=pdf('individual.pdf'))).status_code == 302

    def save_all(snapshot):
        return director.post(path + '/approval-group', data=dict(fields, coverage_scope='all_uncovered',
            uncovered_revision=snapshot, document_reference='AUTH-SHARED', shared_document=pdf('shared.pdf')),
            headers={'Accept': 'application/json'})

    assert save_all([f'{first}:1', f'{second}:2', f'{third}:1']).status_code == 409
    assert save_all([f'{second}:2']).status_code == 409
    assert ApprovalDocument.query.count() == 0
    assert ApprovalRecord.query.count() == 1
    saved = save_all([f'{second}:2', f'{third}:1'])
    assert saved.status_code == 200 and saved.json == {'saved': True}
    document = ApprovalDocument.query.one()
    mappings = ApprovalRecord.query.filter_by(batch_document_id=document.id).all()
    assert {row.proposal_id: row.covered_revision for row in mappings} == {second: 2, third: 1}
    assert masterlist.status == 'endorsed'
    assert director.post(path + '/confirm', data={'confirmation_reference': 'C-1'}).status_code == 302
    assert WorkflowAction.query.filter_by(reference=masterlist.reference, stage='confirmed').count() == 1


def test_public_sample_proposal_download_carries_supported_fields(app):
    from app.services.proposal_record import capture_proposal

    make_call(app)
    client = app.test_client()
    path = '/static/guides/sample-volunteer-proposal.pdf'
    intake = client.get('/public/proposals/public-token-1')
    assert intake.status_code == 200 and path in intake.get_data(as_text=True)
    download = client.get(path)
    assert download.status_code == 200 and download.mimetype == 'application/pdf'
    record, fields, _, readable = capture_proposal(download.data, 'sample.pdf', posting=True)
    assert readable
    assert set(fields) == {'title', 'description', 'location', 'date', 'end_date', 'slots', 'sdg_numbers'}
    assert fields['sdg_numbers'] == ['4']
    assert record['beneficiary_count'] == '30' and record['volunteer_count'] == '10'
    assert record['beneficiary_groups'] == ['Youth and Students (5\u201319 years old)']
    assert record['outcomes'] == ['Improved Skills & Knowledge']
    assert record['expected_services'] == 'Small-group reading workshops and guided reading practice'


def test_expected_services_capture_requires_one_explicit_value():
    from reportlab.pdfgen.canvas import Canvas
    from app.services.proposal_record import capture_proposal

    def capture(*lines):
        stream = io.BytesIO()
        document = Canvas(stream)
        for index, line in enumerate(lines):
            document.drawString(45, 770 - 24 * index, line)
        document.save()
        return capture_proposal(stream.getvalue(), 'plan.pdf', posting=True)[0].get('expected_services')

    assert capture('Expected Services: Reading sessions', 'Actual Services: Tutoring') == 'Reading sessions'
    assert capture('Expected Services: Reading', 'Expected Services: Tutoring') is None
    assert capture('Expected Services:', 'Actual Services: Reading') is None
    assert capture('Expected Services: ______') is None
    assert capture('Public Activity Description: Reading sessions') is None


def test_public_json_context_uses_call_token(app):
    make_call(app)
    response = app.test_client().get('/api/v1/public/submission/public-token-1')
    assert response.status_code == 200
    assert response.json['open'] is True
    assert response.json['submit_url'].endswith('/public/proposals/public-token-1')


def test_public_json_status_and_revision_use_latest_version(app):
    call_id, memo_id = make_call(app)
    make_proposal(app, call_id, status='returned', version=1, receipt='receipt-latest')
    make_proposal(app, call_id, status='returned', version=2, receipt='receipt-latest')
    client = app.test_client()
    status = client.get('/api/v1/public/status/receipt-latest')
    assert status.status_code == 200
    assert status.json['version'] == 2
    assert status.json['call_token'] == 'public-token-1'
    assert len(status.json['versions']) == 2

    response = client.post('/public/proposals/status/receipt-latest/revise', data={
        'department_name': 'Office A', 'proponent': 'Juan', 'contact': '123',
        'email': 'a@psu.edu', 'title': 'Revised', 'planning_alignment': 'Priority 1',
        'proposal': pdf('revised.pdf')}, content_type='multipart/form-data')
    assert response.status_code == 302
    with app.app_context():
        versions = DepartmentProposal.query.filter_by(receipt_token='receipt-latest').order_by(
            DepartmentProposal.version).all()
        assert [row.version for row in versions] == [1, 2, 3]
        assert versions[-1].reference == versions[0].reference
        assert versions[-1].status == 'submitted'


def test_tracking_state_is_derived(app):
    call_id, memo_id = make_call(app, deadline=datetime.utcnow() - timedelta(days=1))
    proposal_id = make_proposal(app, call_id)
    with app.app_context():
        call = db.session.get(ProposalCall, call_id)
        proposal = db.session.get(DepartmentProposal, proposal_id)
        state = tracking.tracking_state(proposal)
        assert state['stage'] == 'Coordinator Review'
        assert state['responsible'] == 'coordinator'
        assert state['waiting_since'] is not None
        assert state['next_action']
        assert not proposal.is_approved
        call_state = tracking.tracking_state(call)
        assert call_state['stage'] == 'Open for Submission' and call_state['overdue'] is True
        call.is_open = False
        db.session.commit()
        assert tracking.tracking_state(call)['overdue'] is False
        covered = tracking.coverage(ProposalMasterlist(reference='ML-X', call_id=call_id,
                                                       campus_id=app.extra['campus_a']))
        assert covered['complete'] is False


def test_role_campus_authorization_and_document_access(app):
    call_id, memo_id = make_call(app)
    proposal_id = make_proposal(app, call_id)
    other_id = make_proposal(app, call_id, name='Office B', receipt='receipt-b')
    with app.app_context():
        other = db.session.get(DepartmentProposal, other_id)
        other.campus_id = app.extra['campus_b']
        db.session.commit()
    token = docs.make_token('proposal', db.session.get(DepartmentProposal, proposal_id))
    client = login(app.test_client(), app, 'coordinator_b')
    assert client.get(f'/hub/proposals/{proposal_id}').status_code == 403
    assert client.get(f'/hub/documents/view/{token}').status_code == 403
    director = login(app.test_client(), app, 'director')
    assert director.get(f'/hub/documents/file/{token}').status_code == 403
    volunteer = login(app.test_client(), app, 'volunteer')
    assert volunteer.get('/hub/tracking').status_code == 403
    own = login(app.test_client(), app, 'coordinator_a')
    viewer = own.get(f'/hub/documents/view/{token}')
    assert viewer.status_code == 200
    assert 'Version 1' in viewer.get_data(as_text=True)
    inline = own.get(f'/hub/documents/file/{token}')
    assert inline.mimetype == 'application/pdf'
    assert inline.headers['Content-Disposition'].startswith('inline;')
    assert inline.headers['X-Frame-Options'] == 'SAMEORIGIN'
    download = own.get(f'/hub/documents/file/{token}/download')
    assert download.headers['Content-Disposition'].startswith('attachment;')
    assert 'receipt-a.pdf' not in token and 'proposals/' not in token
    anonymous = login(app.test_client(), app, None)
    public_token = docs.make_token('proposal', db.session.get(DepartmentProposal, proposal_id),
                                   public=True)
    assert anonymous.get(f'/hub/documents/view/{public_token}').status_code == 200
    assert anonymous.get(f'/public/proposals/status/{db.session.get(DepartmentProposal, proposal_id).receipt_token}').status_code == 200
