"""Queue reminders and roster refinements preserve recorded evidence."""
from datetime import timedelta
import pytest
from werkzeug.datastructures import MultiDict
from app.models import db
from app.models.event import Event, Registration, Attendance, ExternalParticipant
from app.models.user import User
from app.models.notification import Notification
from app.models.finding_review import FindingReview, FindingReviewEvent
from app.services.activity_workflow import local_now
from tests.test_workspace_overhaul import app, client, actors, sign_in
from tests.test_attendance_rosters_ui import ongoing
from tests.test_finding_reviews import active, post, review_case
from tests.test_ui_reimagining import screen
from tests.html_helpers import parse_html, form_values


def reminder_form(client, waiting=False):
    path = '/workspace/follow-up?period=all&review_group=attendance'
    page=parse_html(client.get(path + ('&queue_tab=waiting' if waiting else '')).text)
    return next(form for form in page.all('form') if any(b.text=='Remind Coordinator' for b in form.all('button')))


@pytest.mark.parametrize('enabled',[False,True])
def test_queue_dates_category_and_single_reminder(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director')
    response=client.get('/workspace/follow-up?period=all&review_group=attendance')
    assert response.status_code==200
    page=parse_html(response.text)
    assert len(page.all('select',name='review_group'))==1
    assert not page.all('select',name='finding_type')
    assert 'Advanced Filters in Reports' not in page.text
    assert 'Start:' in page.text and 'End:' in page.text and 'Philippine time' in page.text
    event=db.session.get(Event,1)
    assert event.date.strftime('%d %b %Y, %I:%M %p') in page.text
    assert event.end_date.strftime('%d %b %Y, %I:%M %p') in page.text
    form=reminder_form(client)
    assert len(form.all('button'))==1
    assert client.get('/workspace/overview?period=all').status_code==200
    assert 'Advanced Filters in Reports' in client.get('/workspace/overview?period=all').text
    if enabled:
        assert not page.all('a',**{'class':'btn btn--outline'}) or 'Review Ongoing Activity' not in page.text


@pytest.mark.parametrize('enabled',[False,True])
def test_quick_reminder_native_post_and_duplicate(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director')
    from app.services.director_activities import attention_counts
    event = db.session.get(Event, 1)
    director = db.session.get(User, actors['director'])
    overview = '/api/v1/workspaces/overview?campus_id=1'
    assert any(row['code'] == 'record_attendance' for row in client.get(overview).json['queue'])
    def activity_count():
        from flask_login import login_user
        with app.test_request_context():
            login_user(director)
            return attention_counts([event], director, local_now())[event.id]

    count = activity_count()
    for attempt in range(2):
        form=reminder_form(client, waiting=bool(attempt))
        response=client.post(form.attrs['action'],data=MultiDict(form_values(form)))
        assert response.status_code==302
        assert response.location.startswith('/workspace/follow-up?period=all&review_group=attendance')
        assert Notification.query.filter_by(notification_type='campus_guidance').count()==1
        assert not active(client, app, 'record_attendance')
        assert active(client, app, 'record_attendance', queue_tab='waiting')
    assert all(row['code'] != 'record_attendance' for row in client.get(overview).json['queue'])
    assert activity_count() == count - 1
    if enabled:assert FindingReviewEvent.query.filter_by(action='follow_up_sent').count()==1
    sign_in(client,actors)
    page=client.get('/notifications').text
    assert 'guidance message is unavailable' not in page
    assert '/workspace/activities/1' in page


@pytest.mark.parametrize('enabled', [False, True])
def test_changed_roster_reopens_task_and_allows_one_new_reminder(client, app, actors, ongoing, enabled):
    app.config['FINDING_REVIEWS_ENABLED'] = enabled
    sign_in(client, actors, 'director')

    def send(waiting=False):
        form = reminder_form(client, waiting)
        assert client.post(form.attrs['action'], data=MultiDict(form_values(form))).status_code == 302

    send()
    assert not active(client, app, 'record_attendance')
    extra = ExternalParticipant(name='Second attendee', id_number='QA81-2')
    db.session.add(extra)
    db.session.flush()
    db.session.add(Registration(event_id=1, external_participant_id=extra.id, status='confirmed'))
    db.session.commit()
    assert active(client, app, 'record_attendance')
    assert not active(client, app, 'record_attendance', queue_tab='waiting')
    assert not active(client, app, 'record_attendance', review_tab='reviewed')
    send()
    assert not active(client, app, 'record_attendance')
    send(waiting=True)
    assert Notification.query.filter_by(notification_type='campus_guidance').count() == 2
    assert FindingReviewEvent.query.filter_by(action='follow_up_sent').count() == (2 if enabled else 0)


@pytest.mark.parametrize('enabled', [False, True])
def test_annual_reminder_moves_only_that_campus_to_waiting(client, app, actors, enabled):
    app.config['FINDING_REVIEWS_ENABLED'] = enabled
    sign_in(client, actors, 'director')
    year = local_now().year
    scope = dict(year=year, campus_id=1)
    item = active(client, app, 'no_targets', **scope)[0]
    if enabled:
        result = post(client, item, 'follow_up')
    else:
        result = client.post('/director/campus-follow-up', data=dict(
            follow_up_campus_id=1, goal_year=year, guidance_kind='no_targets'))
    assert result.status_code == 302
    assert not active(client, app, 'no_targets', **scope)
    assert len(active(client, app, 'no_targets', queue_tab='waiting', **scope)) == 1
    assert active(client, app, 'no_targets', campus_id=2, year=year)
    assert active(client, app, 'no_targets', campus_id=1, year=year + 1)
    sign_in(client, actors)
    client.post('/notifications/read-all')
    sign_in(client, actors, 'director')
    if enabled:
        # Request Plan requires the plan or an explicit completion.
        assert active(client, app, 'no_targets', queue_tab='waiting', **scope)
    else:
        assert active(client, app, 'no_targets', review_tab='reviewed', **scope)


def test_schedule_reminder_stays_in_its_reporting_period(client, app, actors):
    import json
    app.config['FINDING_REVIEWS_ENABLED'] = False
    sign_in(client, actors, 'director')
    Event.query.filter_by(campus_id=1).update({'lifecycle_status': 'cancelled'})
    db.session.commit()
    now = local_now()
    scope = dict(year=str(now.year), period='annual', campus_id='1')
    assert active(client, app, 'no_activities', **scope)
    response = client.post('/director/campus-follow-up', data=dict(
        follow_up_campus_id=1, goal_year=now.year, guidance_kind='no_activities',
        report_scope=json.dumps({key: [value] for key, value in scope.items()})))
    assert response.status_code == 302
    assert not active(client, app, 'no_activities', **scope)
    assert active(client, app, 'no_activities', queue_tab='waiting', **scope)
    scope.update(period='quarterly', segment=str((now.month - 1) // 3 + 1))
    assert active(client, app, 'no_activities', **scope)


def test_quick_reminder_preserves_assessment_and_recommendation(client,app,actors,ongoing):
    app.config['FINDING_REVIEWS_ENABLED']=True
    sign_in(client,actors,'director')
    item=active(client,app,'record_attendance')[0]
    assert post(client,item,'save',assessment='Keep this authored assessment.').status_code==302
    form=reminder_form(client)
    assert client.post(form.attrs['action'],data=MultiDict(form_values(form))).status_code==302
    row=FindingReview.query.one()
    assert row.assessment=='Keep this authored assessment.' and row.recommendation=='review_future_targets'
    assert row.status=='follow_up_sent'


@pytest.mark.parametrize('enabled',[False,True])
def test_stale_reminder_after_midnight_never_sends(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director');form=reminder_form(client)
    event = db.session.get(Event, 1)
    event.date = local_now() - timedelta(days=2)
    event.end_date = local_now() - timedelta(days=1)
    db.session.commit()
    response=client.post(form.attrs['action'],data=MultiDict(form_values(form)))
    assert response.status_code in (302,400,409)
    assert Notification.query.filter_by(notification_type='campus_guidance').count()==0
    assert FindingReviewEvent.query.count()==0


@pytest.mark.parametrize('enabled',[False,True])
def test_missing_coordinator_and_invalid_category(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    db.session.get(User,actors['coordinator'])._is_active=False;db.session.commit()
    sign_in(client,actors,'director')
    page=parse_html(client.get('/workspace/follow-up?period=all&review_group=attendance').text)
    button=next(b for b in page.all('button') if b.text=='Remind Coordinator')
    assert 'disabled' in button.attrs
    assert 'No active Coordinator' in client.get('/workspace/follow-up?period=all').text
    assert client.get('/workspace/follow-up?review_group=bad').status_code==400
    assert client.get('/workspace/follow-up?review_group=attendance&review_group=annual').status_code==400


def test_review_history_schedule_uses_saved_snapshot(client,app,review_case):
    event,_=review_case;start,end=event.date,event.end_date
    item=active(client,app)[0];assert post(client,item).status_code==302
    occurrence=FindingReviewEvent.query.filter_by(action='closed').one()
    event.date+=timedelta(days=4);event.end_date+=timedelta(days=4);db.session.commit()
    html=client.get('/workspace/follow-up?period=all&review_tab=reviewed').text
    detail=client.get(f'/workspace/finding-reviews/{item["key"]}?occurrence={occurrence.id}').text
    for body in [html,detail]:
        assert start.strftime('%d %b %Y, %I:%M %p') in body
        assert end.strftime('%d %b %Y, %I:%M %p') in body


@pytest.mark.parametrize('external',[False,True])
def test_attendance_choices_bulk_and_legacy_preservation(client,actors,ongoing,external,monkeypatch):
    monkeypatch.setattr('app.ui.vite_entry', lambda source: None)
    sign_in(client,actors)
    reg=db.session.get(Registration,ongoing)
    if external:
        person=ExternalParticipant(name='Legacy community attendee',id_number='EXT-LEGACY')
        db.session.add(person);db.session.flush()
        reg=Registration(event_id=1,external_participant_id=person.id,status='confirmed')
        db.session.add(reg);db.session.flush()
    path='/workspace/activities/1/external' if external else '/attendance?event_id=1'
    data={'action':'attendance'} if external else {'event_id':'1'}
    data.update(registration_id=str(reg.id),status='excused')
    assert client.post(path,data=data).status_code==400
    db.session.add(Attendance(registration_id=reg.id,event_id=1,user_id=reg.user_id,status='excused'));db.session.commit()
    page=parse_html(client.get(path).text)
    select=page.one('select',name='status')
    assert [o.attrs['value'] for o in select.all('option')]==['','present','absent']
    assert 'Excused (Existing Record)' in select.text and 'Attended' in select.text
    button=page.one('button',**{'data-attendance-bulk':'present'})
    assert button.text=='All Attended' and 'hidden' in button.attrs
    assert client.post(path,data=data).status_code==409
    data['original_status']='excused'
    assert client.post(path,data=data).status_code==302
    db.session.expire_all();assert db.session.get(Registration,reg.id).attendance_record.status=='excused'
    assert client.post(path,data=dict(data,status='')).status_code==302
    db.session.expire_all();assert db.session.get(Registration,reg.id).attendance_record.status=='excused'
    data['status']='present';assert client.post(path,data=data).status_code==302
    db.session.expire_all();assert db.session.get(Registration,reg.id).attendance_record.status=='present'
    assert client.post(path,data=dict(data,status='excused',original_status='present')).status_code==400


def test_recognition_entry_is_report_card(client,actors):
    sign_in(client,actors,'director')
    page=parse_html(client.get('/workspace/reports').text)
    nav=page.one('nav',**{'aria-label':'Annual Recognition Reports'})
    link=nav.one('a')
    assert link.one('h3').text=='Outstanding Recognition' and link.one('span').text=='Open Report'
    assert link.attrs['href'].startswith('/workspace/recognition')


@pytest.mark.parametrize('enabled',[False,True])
def test_category_filters_before_pagination_and_replaces_legacy_scope(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director')
    event=db.session.get(Event,1)
    for i in range(27):
        another=Event(title=f'Attendance queue fixture {i}',date=event.date,end_date=event.end_date,
                      campus_id=1,lifecycle_status='approved',description='Synthetic')
        db.session.add(another);db.session.flush()
        db.session.add(Registration(event_id=another.id,user_id=actors['volunteer'],status='confirmed'))
    db.session.commit()
    response,context=screen(client,app,'/workspace/follow-up?period=all&review_group=attendance&page=2')
    if enabled:
        assert context['total']==28 and len(context['items'])==5
    else:
        assert context['total']==28 and len(context['items'])==5
    page=parse_html(client.get('/workspace/follow-up?period=all&finding_type=record_attendance').text)
    assert 'Clear Finding Type' in page.text
    category=next(f for f in page.all('form') if f.all('select',name='review_group'))
    assert 'finding_type' not in form_values(category) and 'page' not in form_values(category)
    assert FindingReview.query.count()==FindingReviewEvent.query.count()==0


@pytest.mark.parametrize('enabled',[False,True])
def test_reminder_final_timing_check_rolls_back(client,app,actors,ongoing,monkeypatch,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director');form=reminder_form(client)
    calls=[]
    def open_then_ended(event,now=None):
        calls.append(event.id)
        return len(calls)==1
    monkeypatch.setattr('app.services.activity_workflow.attendance_open',open_then_ended)
    response=client.post(form.attrs['action'],data=MultiDict(form_values(form)))
    assert response.status_code in (302,400)
    assert len(calls)==2
    assert Notification.query.filter_by(notification_type='campus_guidance').count()==0
    assert FindingReview.query.count()==FindingReviewEvent.query.count()==0


@pytest.mark.parametrize('enabled',[False,True])
def test_reminder_csrf_and_role_checks(client,app,actors,ongoing,enabled):
    app.config['FINDING_REVIEWS_ENABLED']=enabled
    sign_in(client,actors,'director');form=reminder_form(client)
    app.config['WTF_CSRF_ENABLED']=True
    data=MultiDict(form_values(form));data.pop('csrf_token',None)
    assert client.post(form.attrs['action'],data=data).status_code==400
    app.config['WTF_CSRF_ENABLED']=False
    sign_in(client,actors)
    assert client.post(form.attrs['action'],data=data).status_code==403
    assert Notification.query.filter_by(notification_type='campus_guidance').count()==0


@pytest.mark.parametrize('value',['//outside.invalid','/workspace/follow-up\\evil','/workspace/reports','https://outside.invalid'])
def test_queue_return_rejects_unrelated_destinations(client,app,value):
    from app.ui import follow_up_return
    with app.test_request_context():assert follow_up_return(value) is None


@pytest.mark.parametrize('enabled', [False, True])
@pytest.mark.parametrize('bulk', [False, True])
def test_coordinator_read_finishes_only_the_director_reminder(client, app, actors, ongoing, enabled, bulk):
    app.config['FINDING_REVIEWS_ENABLED'] = enabled
    sign_in(client, actors, 'director')
    form = reminder_form(client)
    assert client.post(form.attrs['action'], data=MultiDict(form_values(form))).status_code == 302
    note = Notification.query.filter_by(notification_type='campus_guidance').one()
    path = f'/notifications/{note.id}/read'
    sign_in(client, actors, 'other')
    client.post(path)
    assert not note.is_read
    sign_in(client, actors)
    assert client.post('/notifications/read-all' if bulk else path).status_code == 302
    assert active(client, app, 'record_attendance')
    sign_in(client, actors, 'director')
    assert not active(client, app, 'record_attendance')
    assert not active(client, app, 'record_attendance', queue_tab='waiting')
    rows = active(client, app, 'record_attendance', review_tab='reviewed')
    assert len(rows) == 1 and rows[0]['stage_label'] == 'Reminder read'
    assert not FindingReviewEvent.query.filter_by(action='closed').count()


def test_coordinator_can_complete_a_director_followup(client, app, actors, ongoing):
    app.config['FINDING_REVIEWS_ENABLED'] = True
    sign_in(client, actors, 'director')
    form = reminder_form(client)
    client.post(form.attrs['action'], data=MultiDict(form_values(form)))
    sign_in(client, actors)
    item = active(client, app, 'record_attendance')[0]
    values = {key: item[key] for key in ('key', 'token', 'revision', 'version')}
    values.update(assessment='The campus has responded.', closure_reason='follow_up_no_longer_required')
    assert client.post('/workspace/finding-reviews/complete', data=values).status_code == 302
    assert FindingReview.query.one().status == 'closed'
    for role in ('coordinator', 'director'):
        sign_in(client, actors, role)
        assert not active(client, app, 'record_attendance', queue_tab='waiting')
        assert len(active(client, app, 'record_attendance', review_tab='reviewed')) == 1
