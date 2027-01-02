"""Local Chromium checks against disposable workflow records."""
from datetime import datetime
from types import SimpleNamespace

from playwright.sync_api import expect, sync_playwright

from app.models import db
from app.models.user import User
from tests.qa_batch_80 import server
from tests.test_consolidated_workflow import app, _endorsed_batch, login, make_masterlist, make_proposal


def test_overview_periods(app):
    for role in ('director', 'coordinator_a'):
        client = login(app.test_client(), app, role)
        overview = '/api/v1/workspaces/overview'
        for year, quarter in ((2026, 4), (2027, 1), (2026, 4), (2000, 1), (2100, 4)):
            result = client.get(overview, query_string=dict(year=year, quarter=quarter))
            assert result.status_code == 200 and result.json['period']['label'] == f'Q{quarter} {year}'
        assert client.get(overview).status_code == 200
        for invalid in ('year=1999', 'year=2101', 'year=9998', 'year=9999', 'quarter=0', 'year=bad'):
            assert client.get(overview + '?' + invalid).status_code == 400


def test_batch_90(app, server, monkeypatch):
    master, _ = _endorsed_batch(app)
    old = make_proposal(app, status='returned', receipt='correction', reference='DP-2026-0005')
    current = make_proposal(app, receipt='correction', reference=old.reference, version=2, replaces_id=old.id)
    draft = make_masterlist(app, [old])
    approved = make_proposal(app, status='confirmed')
    monkeypatch.setattr('app.services.aop_goals.choices', lambda campus: [
        SimpleNamespace(id=1, name='Past goal', expired=True),
        SimpleNamespace(id=2, name='Current goal', expired=False)])
    for uid in app.extra['users'].values():
        db.session.get(User, uid).first_use_guide_dismissed_at = datetime.utcnow()
    db.session.commit()
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        errors = []

        def start(role):
            user = db.session.get(User, app.extra['users'][role])
            cookie = app.session_interface.get_signing_serializer(app).dumps(
                dict(_user_id=str(user.id), _fresh=True, auth_version=user.auth_version))
            page = browser.new_page()
            page.context.add_cookies([dict(name='session', value=cookie, url=server)])
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.set_default_timeout(5000)
            return page

        director, coordinator = start('director'), start('coordinator_a')

        def widths(page, target):
            for width in (1366, 1440, 1920, 390, 320):
                page.set_viewport_size(dict(width=width, height=900))
                expect(target).to_be_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (page.url, width)
            page.set_viewport_size(dict(width=1366, height=900))

        director.goto(server + '/admin_dash')
        # Simulate cosmetic filters that hide advertising containers in Brave.
        director.add_style_tag(content='.ad-board, .ad-button, .ad-card { display: none !important }')
        add = director.get_by_role('button', name='+ Add User')
        widths(director, add)
        for width in (1366, 1440, 1920, 390, 320):
            director.set_viewport_size(dict(width=width, height=900))
            add.press('Enter')
            expect(director.locator('dialog[open] input[name=name]')).to_be_visible()
            director.keyboard.press('Escape')
            expect(director.locator('dialog[aria-label="Create account"]')).to_have_count(0)
            expect(add).to_be_focused()
        director.set_viewport_size(dict(width=1366, height=900))
        director.goto(f'{server}/workspaces/annual?tab=masterlist&year=2026&record={master.id}')
        upload = director.get_by_role('button', name='Add shared document', exact=True)
        widths(director, upload)
        director.get_by_label('Select all eligible matches', exact=False).check()
        identifier = director.locator('[name=approval_identifier]')
        identifier.fill('Unsaved reference')
        upload.press('Enter')
        director.locator('[name=document_reference]').fill('QA90')
        director.locator('dialog [name=shared_document]').set_input_files(
            dict(name='invalid.pdf', mimeType='application/pdf', buffer=b'invalid'))
        director.locator('dialog[open] button[type=submit]').click()
        expect(director.locator('dialog[open] [role=alert]')).to_be_focused()
        director.locator('dialog [name=shared_document]').set_input_files(
            dict(name='shared.pdf', mimeType='application/pdf', buffer=b'%PDF-1.4 sample'))
        director.locator('dialog[open] button[type=submit]').click()
        expect(director.get_by_text('Saved QA90', exact=False)).to_be_visible()
        expect(upload).to_be_focused()
        expect(identifier).to_have_value('Unsaved reference')
        expect(director.get_by_text('2 selected', exact=True)).to_be_visible()
        director.get_by_role('button', name='Discard changes').click()
        director.get_by_role('button', name='Apply shared approval proof').click()
        expect(director.locator('dialog select[name=batch_document_id]')).to_contain_text('QA90')
        director.keyboard.press('Escape')
        director.reload()
        expect(director.locator('select[name=batch_document_id]')).to_contain_text('QA90')
        for page in (director, coordinator):
            page.goto(server + '/workspace/follow-up?period=all&year=2026')
            widths(page, page.get_by_role('link', name='All open tasks'))
            page.get_by_role('link', name='Waiting for others').click()
            page.get_by_role('link', name='Completed reviews').click()
            page.go_back()
            assert 'queue_tab=waiting' in page.url
            page.go_forward()
            page.reload()
            assert 'review_tab=reviewed' in page.url
        coordinator.goto(f'{server}/workspaces/annual?tab=submissions&year=2026&record={current.id}')
        widths(coordinator, coordinator.get_by_text('Revision history', exact=False).first)
        coordinator.goto(f'{server}/workspaces/annual?tab=masterlist&year=2026&record={draft.id}')
        included = coordinator.get_by_text('Included revisions', exact=True).locator('..').locator('dd')
        expect(included).to_have_text('0')
        expect(coordinator.locator('input[name=proposal_id]:checked')).to_have_count(0)
        coordinator.goto(f'{server}/workspaces/activities?year=2026&compose={approved.id}&revision=1')
        coordinator.get_by_text('Optional activity settings', exact=True).click()
        past = coordinator.get_by_label('Past goal', exact=False)
        widths(coordinator, past)
        expect(past).to_be_disabled()
        expect(coordinator.get_by_label('Current goal', exact=False)).to_be_enabled()
        assert not errors
        browser.close()
