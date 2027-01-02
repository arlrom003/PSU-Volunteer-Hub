"""Authorized review reads and explicit Director-only transactional decisions."""
from flask import Blueprint,abort,request,render_template,redirect,url_for,flash,g
from flask_login import login_required,current_user
from sqlalchemy.exc import SQLAlchemyError,IntegrityError
from datetime import timedelta
import csv
import io
from flask import Response
from app.models import db
from app.models.finding_review import FindingReview,FindingReviewEvent
from app.models.event import Event
from app.services import finding_reviews as service
from app.utils.decorators import roles_required,role_required

finding_reviews_bp=Blueprint('finding_reviews',__name__,url_prefix='/workspace/finding-reviews')


@finding_reviews_bp.app_context_processor
def review_helpers():
    return dict(review_workflow_available=service.available)


@finding_reviews_bp.app_template_filter('review_pht')
def review_pht(value):
    return (value+timedelta(hours=8)).strftime('%d %b %Y, %I:%M %p Philippine time')


@finding_reviews_bp.app_template_filter('review_schedule')
def review_schedule(value):
    from datetime import datetime
    try:
        return datetime.fromisoformat(value) if isinstance(value,str) else value
    except ValueError:
        return None


def source_available(snapshot):
    event=db.session.get(Event,snapshot.get('event_id')) if snapshot.get('event_id') else None
    return bool(event and (current_user.role!='coordinator' or event.campus_id==current_user.campus_id))


def reviewed_rows(query, actions, year, offset, limit):
    from sqlalchemy import literal, null
    from app.models.simple_hub import WorkflowAction
    from app.models.user import User

    if query is not None:
        findings = query.with_entities(FindingReviewEvent.id.label('id'),
            FindingReviewEvent.created_at.label('at'), literal('finding').label('kind'),
            null().label('record_id'), null().label('status'), null().label('campus'))
        actions = findings.union_all(actions)
    sources = actions.subquery()
    rows = db.session.query(sources).order_by(sources.c.at.desc(), sources.c.id.desc(),
        sources.c.kind).offset(offset).limit(limit).all()
    events = {event.id: event for event in query.filter(FindingReviewEvent.id.in_(
        [row.id for row in rows if row.kind == 'finding']))} if query is not None else {}
    workflow = {event.id: (event, name or event.actor_label) for event, name in
        db.session.query(WorkflowAction, User.name).outerjoin(User, User.id == WorkflowAction.actor_id)
        .filter(WorkflowAction.id.in_([row.id for row in rows if row.kind != 'finding']))}
    results = []
    for row in rows:
        if row.kind == 'finding':
            results.append(events[row.id])
            continue
        action, actor = workflow[row.id]
        ref = f'{action.reference} v{action.version}'
        visible = row.status in ('confirmed', 'endorsed')
        results.append(dict(code=ref, title=action.action, campus_name=row.campus,
            phase='annual', stage_label='Campus masterlist' if row.kind == 'masterlist' else 'Proposal',
            date_label=review_pht(row.at), actor=actor,
            action_label=('View masterlist' if row.kind == 'masterlist' else 'View proposal') if visible else 'Returned to campus',
            url=url_for('workspaces.annual', tab=row.kind, year=year, record=row.record_id) if visible else None))
    return results


def queue_view(args):
    data=service.canonical(args)
    tab=args.get('review_tab','reviewed' if current_user.role=='coordinator' else 'active')
    queue_tab = 'reviewed' if tab == 'reviewed' else args.get('queue_tab', 'active')
    if queue_tab == 'reviewed' and tab == 'active' and current_user.role == 'director':
        tab = 'reviewed'
    if queue_tab == 'your_action' and current_user.role in ('director', 'coordinator'):
        queue_tab = 'active'
    if queue_tab not in ('active', 'your_action', 'waiting', 'reviewed'):
        abort(400, description='Choose a listed queue view.')
    group=args.get('review_group','')
    code=args.get('finding_type','')
    if (tab not in ('active','reviewed') or group not in ('',*service.GROUPS) or code not in ('',*service.FINDING_LABELS)
            or len(args.getlist('review_group'))>1 or len(args.getlist('finding_type'))>1):abort(400)
    if current_user.role=='coordinator' and tab!='reviewed':abort(403)
    page=args.get('page',1,type=int)
    if page is None or page<1:abort(400)
    director=current_user.role=='director'
    from app.services import task_queue
    handoffs, completed = task_queue.handoffs(data)
    action_count=0
    page_size=5 if current_user.role in ('director','coordinator') else 25
    presentation={}
    if director:
        active_rows=service.active_items(data)
        history=service.history_query(data)
        actions=service.proposal_history(data)
        action_count=actions.count()
        pending, waiting, acknowledged = task_queue.reminders(data, active_rows, True)
        completed.extend(acknowledged)
        for row in handoffs:
            row.update(snapshot=dict(code=row['code'], campus=row['campus_name'], title=row['title'],
                                     scope=str(data['year']), evidence=row['stage_label']),
                       status='waiting', can_follow_up=False, changed=False, detected=False)
        waiting.extend(handoffs)
        active_rows = waiting if queue_tab == 'waiting' else pending
        presentation['tab_counts']=dict(active=len(pending),reviewed=history.count()+action_count+len(completed))
        queue_counts = dict(active=len(pending), your_action=len(pending), waiting=len(waiting))
        if tab=='active':
            presentation['category_counts']={key:sum(row['group']==key for row in active_rows) for key in service.GROUPS}
        else:
            presentation['category_counts']={key:history.filter(FindingReview.finding_type.in_(codes)).count() for key,(_,codes) in service.GROUPS.items()}
            presentation['category_counts']['annual']+=action_count
        sort=args.get('sort','actionable')
        if sort not in ('actionable','campus','title','newest','oldest'):abort(400,description='Choose a listed review order.')
        presentation['sort']=sort
    if tab=='active':
        items=active_rows if director else service.active_items(data)
        if group:items=[i for i in items if i['group']==group]
        if code:items=[i for i in items if i['snapshot']['code']==code]
        if director:
            items.sort(key=lambda row: ((not row['can_follow_up'],not row['changed']) if sort=='actionable' else ()) +
                ((row['snapshot']['campus'].casefold(),row['snapshot']['title'].casefold()) if sort!='title' else
                 (row['snapshot']['title'].casefold(),row['snapshot']['campus'].casefold())))
            if sort in ('newest', 'oldest'):
                items.sort(key=lambda row: row['snapshot'].get('activity_date') or str(data['year']),
                           reverse=sort == 'newest')
            presentation['reminder_count']=sum(row['can_follow_up'] and row['detected'] for row in items)
            presentation['missing_coordinator_count']=sum(row['detected'] and not row.get('has_coordinator',True) for row in items)
            export_items=items
        total=len(items);pages=max(1,(total+page_size-1)//page_size);page=min(page,pages)
        items=items[(page-1)*page_size:page*page_size]
    else:
        query=service.history_query(data)
        if not director:
            presentation['tab_counts']={'reviewed':query.count()+len(completed)}
            presentation['category_counts']={key:query.filter(FindingReview.finding_type.in_(codes)).count() for key,(_,codes) in service.GROUPS.items()}
        for row in completed:
            row['group'] = row.get('group') or service.group_for(row['code'])
            presentation['category_counts'][row['group']] += 1
        completed = [row for row in completed if (not group or row['group'] == group) and (not code or row['code'] == code)]
        if group:query=query.filter(FindingReview.finding_type.in_(service.GROUPS[group][1]))
        if code:query=query.filter(FindingReview.finding_type==code)
        include_actions=action_count > 0 and not code and group in ('','annual')
        total=len(completed)+query.count()+(action_count if include_actions else 0)
        pages=max(1,(total+page_size-1)//page_size);page=min(page,pages)
        ordered=query.order_by(FindingReviewEvent.created_at.desc(),FindingReviewEvent.id.desc())
        offset = (page-1)*page_size
        items = completed[offset:offset+page_size]
        offset = max(0, offset-len(completed))
        limit = page_size-len(items)
        if limit:
            items.extend(reviewed_rows(query, actions, data['year'], offset, limit)
                         if include_actions else ordered.offset(offset).limit(limit).all())
        if director:
            presentation['reminder_count']=0
            if args.get('export'):
                export_items=completed + (reviewed_rows(query, actions, data['year'], 0, total) if include_actions else ordered.all())
    if director and args.get('export'):
        if args['export']!='csv':abort(400,description='Choose CSV for finding exports.')
        stream=io.StringIO()
        writer=csv.writer(stream)
        writer.writerow(['Campus', 'Finding', 'Activity', 'Scope', 'Evidence', 'Review Status',
                         'Record type', 'Reference', 'Reviewed by', 'Reviewed on (PHT)'])
        from app.reports import csv_safe
        for row in export_items:
            if tab=='reviewed' and isinstance(row,dict):
                writer.writerow([csv_safe(value) for value in (
                    row['campus_name'], row['title'], '', data['year'], '', 'Reviewed',
                    row['stage_label'], row['code'], row['actor'], row['date_label'])])
                continue
            snap=row['snapshot'] if tab=='active' else row.content['snapshot']
            values=[snap['campus'],snap['title'],snap.get('event_title',''),snap['scope'],snap['evidence'],
                    row['status'].replace('_',' ').title() if tab=='active' else 'Reviewed']
            values.extend(['Finding', '', row.actor_name if tab == 'reviewed' else '',
                           review_pht(row.created_at) if tab == 'reviewed' else ''])
            writer.writerow([csv_safe(value) for value in values])
        return Response(stream.getvalue().encode('utf-8-sig'),mimetype='text/csv',headers={'Content-Disposition':f'attachment; filename="needs-attention-{data["year"]}-{tab}.csv"'})
    review_keys={row.id:row.finding_key for row in FindingReview.query.filter(FindingReview.id.in_([i.review_id for i in items if not isinstance(i,dict)])).all()} if tab=='reviewed' else {}
    if current_user.role in ('director', 'coordinator'):
        if not director:
            active_generated = service.generated(data)
            closed = {(row.finding_key, row.fingerprint) for row in FindingReview.query.filter_by(
                status='closed', campus_id=current_user.campus_id)}
            count = sum((row['key'], row['fingerprint']) not in closed for row in active_generated)
            queue_counts = dict(active=count, your_action=count, waiting=len(handoffs))
        from app.services.activity_workflow import local_now
        now = local_now()
        events = {row['event'].id: row['event'] for row in data['rows']}
        normalized = []
        for row in items:
            if isinstance(row, dict) and 'stage_label' in row:
                normalized.append(row)
                continue
            snap = row['snapshot'] if tab == 'active' else row.content['snapshot']
            href = (url_for('finding_reviews.detail', key=row['key'], source=row['token'], return_to=request.full_path.rstrip('?'))
                    if tab == 'active' else url_for('finding_reviews.detail', key=review_keys[row.review_id], occurrence=row.id, return_to=request.full_path.rstrip('?')))
            phase = ('annual' if snap['code'] in service.ANNUAL else
                     'past' if (snap.get('activity_date') or '') < now.isoformat() else 'current')
            board_item = dict(row) if tab == 'active' else {}
            board_item.update(code=snap['code'], title=snap['title'], event=events.get(snap.get('event_id')),
                saved_schedule=snap if tab == 'reviewed' and snap.get('event_id') else None,
                campus_name=snap['campus'], has_coordinator=board_item.get('has_coordinator', True), phase=phase,
                date_label=snap.get('activity_date') or snap['scope'], url=href,
                action_label='View assessment' if tab == 'reviewed' else 'Inspect')
            normalized.append(board_item)
        return render_template('workspace/follow_up.html', **data, items=items, board_items=normalized,
            finding_type=code, finding_label=service.FINDING_LABELS.get(code), reviews_ready=True,
            reviewed_count=presentation['tab_counts']['reviewed'], queue_counts=queue_counts, queue_tab=queue_tab,
            review_group=group, groups=service.GROUPS, finding_labels=service.FINDING_LABELS,
            category_counts=presentation['category_counts'], total=total, page=page, pages=pages,
            missing_coordinator_count=presentation.get('missing_coordinator_count', 0),
            first_row=(page-1)*page_size+1 if total else 0, last_row=min(page*page_size,total), page_size=page_size,
            tab_counts=presentation['tab_counts'])
    template='workspace/review_queue.html'
    return render_template(template,**data,review_tab=tab,review_group=group,review_keys=review_keys,finding_labels=service.FINDING_LABELS,
        finding_type=code,groups=service.GROUPS,items=items,total=total,page=page,pages=pages,page_size=page_size,reasons=service.REASONS,**presentation)


@finding_reviews_bp.route('/<string:key>',methods=['GET','POST'])
@login_required
@roles_required('director','admin','coordinator')
def detail(key):
    if not service.available():abort(503,description='Review management is unavailable. Return to Tasks and reviews.')
    occurrence=request.args.get('occurrence',type=int)
    if occurrence:
        event=db.session.get(FindingReviewEvent,occurrence)
        if not event or event.action!='closed':abort(404)
        row=db.session.get(FindingReview,event.review_id)
        if not row or row.finding_key!=key:abort(404)
        service.authorized(event,completed=True)
        if request.method=='POST':abort(403)
        return render_template('workspace/review_detail.html',item=None,occurrence=event,
            history=[],history_page=1,history_pages=1,reasons=service.REASONS,recommendations=service.RECOMMENDATIONS,error=None,submitted={},source_event_available=source_available(event.content['snapshot']))
    if current_user.role=='coordinator':abort(403)
    item=service.resolve(key,request.values.get('source',''))
    error=None;status=200
    submitted=request.form if request.method=='POST' else {}
    if request.method=='POST':
        if current_user.role!='director':abort(403)
        try:
            service.mutate(item,request.form.get('action',''),request.form)
            db.session.commit()
            action=request.form.get('action')
            message=('An equivalent unread reminder already exists.' if g.get('finding_reminder_reused') else 'Reminder sent to the campus Coordinator(s).') if action=='follow_up' else 'Review decision saved. Original evidence is unchanged.'
            flash(message,'info' if g.get('finding_reminder_reused') else 'success')
            from app.ui import follow_up_return
            destination=follow_up_return(request.form.get('queue_return')) if action=='follow_up' else None
            if destination:return redirect(destination)
            return redirect(url_for('finding_reviews.detail',key=key,source=item['token'],return_to=request.args.get('return_to') or None))
        except ValueError as exc:
            db.session.rollback();error=str(exc);status=400
        except IntegrityError:
            db.session.rollback();error='Another Director saved this review. Compare the latest evidence before saving.';status=409
        except SQLAlchemyError:
            db.session.rollback();error='The review could not be saved. Your entered assessment is retained; try again.';status=503
        except Exception as exc:
            if getattr(exc,'code',None)!=409:raise
            db.session.rollback();error=str(exc.description);status=409
    saved=item['saved']
    history_page=request.args.get('history_page',1,type=int)
    if history_page is None or history_page<1:abort(400)
    history_query=FindingReviewEvent.query.filter_by(review_id=saved.id) if saved else None
    history_pages=max(1,((history_query.count() if saved else 0)+24)//25)
    history_page=min(history_page,history_pages)
    history=history_query.order_by(FindingReviewEvent.id.desc()).offset((history_page-1)*25).limit(25).all() if saved else []
    return render_template('workspace/review_detail.html',item=item,occurrence=None,history=history,
        reasons=service.REASONS,recommendations=service.RECOMMENDATIONS,error=error,submitted=submitted,history_page=history_page,history_pages=history_pages,source_event_available=source_available(item['snapshot'])),status


@finding_reviews_bp.route('/complete',methods=['POST'])
@login_required
@role_required('coordinator')
def complete():
    """A Coordinator marks an own-campus generated finding complete."""
    if not service.available():abort(503,description='Review management is unavailable. Return to Tasks and reviews.')
    key=request.form.get('key','')
    item=service.resolve(key,request.form.get('token',''),completed=True)
    snapshot=item['snapshot']
    if snapshot.get('campus_id')!=current_user.campus_id or not item['detected']:abort(404)
    try:
        service.mutate(item,'complete',request.form)
        db.session.commit()
        flash('Task marked complete.','success')
    except ValueError as exc:
        db.session.rollback();flash(str(exc),'error')
    except IntegrityError:
        db.session.rollback();flash('Another review saved this finding. Reload before completing it.','error')
    except SQLAlchemyError:
        db.session.rollback();flash('The completion could not be saved. Try again.','error')
    return redirect(url_for('workspace.follow_up',**request.args.to_dict(flat=False)))
