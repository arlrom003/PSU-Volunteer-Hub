"""Small, same-origin JSON contracts for the React workspace shell."""
from calendar import monthrange
from datetime import date

from flask import Blueprint, jsonify, request, url_for
from flask_login import current_user
from werkzeug.datastructures import MultiDict

from app.models.event import Campus
from app.models.simple_hub import HubReport
from app.services import hub_analytics, hub_reports, hub_tracking
from app.services.activity_workflow import local_now

api_v1_bp = Blueprint('api_v1', __name__, url_prefix='/api/v1')


def _error(message, status):
    response = jsonify(error=message,
                       sign_in_url=url_for('auth.login') if status == 401 else None)
    response.status_code = status
    response.headers['Cache-Control'] = 'no-store'
    return response


def _url(value, filters, include_quarter=True):
    """Keep the selected reporting period when an overview link is followed."""
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

    parts = urlsplit(value)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query['year'] = str(filters['year'])
    if include_quarter:
        query['quarter'] = str(filters['quarter'])
    else:
        query.pop('quarter', None)
    if filters.get('campus_id'):
        query['campus_id'] = str(filters['campus_id'])
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment))


@api_v1_bp.get('/workspaces/overview')
def workspace_overview():
    if not current_user.is_authenticated:
        return _error('Sign in to view this workspace.', 401)
    if current_user.role not in ('coordinator', 'director', 'admin'):
        return _error('This workspace is not available for this account.', 403)

    now = local_now()
    try:
        year = int(request.args.get('year') or now.year)
        quarter = int(request.args.get('quarter') or ((now.month - 1) // 3 + 1))
    except (TypeError, ValueError):
        return _error('Choose a valid year and quarter.', 400)
    if not 2000 <= year <= 2100:
        return _error('Choose an overview year from 2000 to 2100.', 400)
    if quarter not in (1, 2, 3, 4):
        return _error('Choose a valid year and quarter.', 400)

    campus_id = None
    if current_user.role == 'coordinator':
        campus_id = current_user.campus_id
        if not campus_id:
            return _error('Your account is not assigned to a campus.', 403)
    else:
        raw_campus = request.args.get('campus_id')
        if raw_campus:
            try:
                campus_id = int(raw_campus)
            except (TypeError, ValueError):
                return _error('Choose a valid campus.', 400)
            if not db_campus_exists(campus_id):
                return _error('Choose a valid campus.', 400)

    filters = hub_analytics.parse_filters({
        'year': str(year), 'quarter': str(quarter),
        'campus_id': str(campus_id) if campus_id else '',
    })
    live = hub_analytics.live_metrics(filters, campus_id)
    endorsed = hub_analytics.endorsed_metrics(filters, campus_id)
    attention = hub_analytics.needs_attention_metrics(
        filters, campus_id, live=live, endorsed=endorsed)
    quarter_comparison = hub_analytics.comparison_metrics(
        filters, campus_id, live=live, endorsed=endorsed)

    annual_filters = hub_analytics.parse_filters({'year': str(year), 'quarter': '0',
        'campus_id': str(campus_id) if campus_id else ''})
    annual_live = hub_analytics.live_metrics(annual_filters, campus_id)
    annual_endorsed = hub_analytics.endorsed_metrics(annual_filters, campus_id)
    annual_comparison = hub_analytics.comparison_metrics(
        annual_filters, campus_id, live=annual_live, endorsed=annual_endorsed)

    scope_ids = ([campus_id] if campus_id else
                 [row.id for row in Campus.query.order_by(Campus.name).all()])
    ready_activities = [activity for item in scope_ids
        for activity in hub_reports.eligible_activities(item, year, quarter, now=now)]
    ready_count = len(ready_activities)
    reporting_rows = attention['reporting_completeness']
    report_query = HubReport.query.filter(
        HubReport.year == year, HubReport.quarter == quarter,
        HubReport.status.in_(('endorsed', 'submitted')))
    if campus_id:
        report_query = report_query.filter_by(campus_id=campus_id)
    current_reports = hub_reports.current_reports(report_query.all())
    reports_by_campus = {}
    for report in current_reports:
        existing = reports_by_campus.get(report.campus_id)
        if existing is None or (report.version, report.id) > (existing.version, existing.id):
            reports_by_campus[report.campus_id] = report

    operational_source = live['activities'][0]
    quarterly_source = quarter_comparison['accomplishment']
    annual_source = annual_comparison['accomplishment']
    annual_reference = (annual_comparison['target'] if campus_id is None
                        else annual_comparison['commitment_sum'])
    metrics = [
        dict(key='report-ready', label='Report-ready activities', value=ready_count,
             unit='activities', source_url='#report-ready-source',
             note='Derived from all applicable attendance and evidence requirements.'),
        dict(key='endorsed', label='Activities in endorsed reports',
             value=quarterly_source['value'], unit='activities',
             source_url=_url(quarterly_source['url'], filters),
             note=quarterly_source['note']),
        dict(key='follow-up', label='Needs Attention items',
             value=None, unit='items', source_url='#needs-attention-source',
             note='Same queue shown on Needs Attention.'),
        dict(key='annual', label='Annual endorsed accomplishments',
             value=annual_source['value'], unit='activities',
             comparison_label=annual_reference['label'],
             comparison_value=annual_reference['value'],
             source_url=_url(annual_source['url'], annual_filters, include_quarter=False),
             note=annual_source['note']),
    ]

    campus_name = (Campus.query.filter_by(id=campus_id).with_entities(Campus.name).scalar()
                   if campus_id else None)

    # Build the same quarter-scoped findings used by /workspace/follow-up.
    # Existing services enforce Coordinator campus scope and Director campus filters.
    quarter_start = date(year, (quarter - 1) * 3 + 1, 1)
    quarter_end_month = quarter * 3
    quarter_end = date(year, quarter_end_month, monthrange(year, quarter_end_month)[1])
    queue_args = MultiDict([
        ('year', str(year)), ('period', 'custom'),
        ('start_date', quarter_start.isoformat()), ('end_date', quarter_end.isoformat()),
    ])
    if campus_id:
        queue_args.add('campus_id', str(campus_id))
    from app.routes.workspace import report_data
    from app.services.workspace_reports import follow_up_items
    queue_data = report_data(queue_args)
    from app.services import finding_reviews, task_queue
    if finding_reviews.available() and current_user.role != 'coordinator':
        findings = finding_reviews.active_items(queue_data)
        if current_user.role == 'director':
            findings, _, _ = task_queue.reminders(queue_data, findings, True)
            findings.sort(key=lambda item: (
                (not item['can_follow_up'], not item['changed']),
                item['snapshot']['campus'].casefold(),
                item['snapshot']['title'].casefold()))
        serialized_findings = [dict(
            title=item['snapshot']['title'], campus=item['snapshot']['campus'],
            evidence=item['snapshot']['evidence'], code=item['snapshot']['code'],
            url=url_for('finding_reviews.detail', key=item['key'], source=item['token']))
            for item in findings]
    else:
        findings = follow_up_items(queue_data)
        if current_user.role == 'director':
            findings, _, _ = task_queue.reminders(queue_data, findings, False)
        if finding_reviews.available() and current_user.role == 'coordinator':
            from app.models.finding_review import FindingReview
            for item, entry in zip(findings, finding_reviews.generated(queue_data)):
                item['key'] = entry['key']
            closed = {row.finding_key for row in FindingReview.query.filter_by(
                status='closed', campus_id=current_user.campus_id).all()}
            findings = [item for item in findings if item.get('key') not in closed]
        serialized_findings = []
        for item in findings:
            serialized_findings.append(dict(
                title=item['title'], campus=item['campus'].name if item.get('campus') else 'Unassigned',
                evidence=item['evidence'], code=item['code'], url=item['url']))
    queue_url = url_for('workspace.follow_up', year=year, period='custom',
        start_date=quarter_start.isoformat(), end_date=quarter_end.isoformat(),
        campus_id=campus_id or '')
    metrics[2]['value'] = len(serialized_findings)
    metrics[2]['source_url'] = '#needs-attention-source'
    queue_url = _url(queue_url, filters)

    ready_sources = []
    for activity in ready_activities:
        ready_sources.append(dict(title=activity.title,
            campus=activity.campus.name if activity.campus else 'University',
            reference=hub_tracking.reference_for_activity(activity.id),
            date=activity.date.date().isoformat() if hasattr(activity.date, 'date') else activity.date.isoformat(),
            url=url_for('workspace.activity', event_id=activity.id)))

    campuses = []
    if current_user.role in ('director', 'admin'):
        campuses = [dict(id=row.id, name=row.name)
                    for row in Campus.query.order_by(Campus.name).all()]
    reporting = []
    campuses_by_name = {row.name: row.id for row in Campus.query.all()}
    for row in reporting_rows:
        report = reports_by_campus.get(campuses_by_name.get(row['campus']))
        status = ({'endorsed': 'Endorsed', 'submitted': 'Submitted to OVPREI'}.get(
            report.status, 'No endorsed report in scope') if report else
            'No endorsed report in scope')
        reporting.append(dict(campus=row['campus'], status=status,
            deadline=row['deadline'], url=_url(row['url'], filters)))

    from app.services.coordinator_home import attendance_reminders
    reminders = attendance_reminders(campus_id, now) if current_user.role == 'coordinator' else []
    response = jsonify(
        role=current_user.role, attendance_reminders=reminders,
        scope=dict(campus_id=campus_id, campus_name=campus_name,
                   label=campus_name or 'All campuses'),
        period=dict(year=year, quarter=quarter, label=f'Q{quarter} {year}',
                    annual_label=str(year)),
        metrics=metrics,
        operations=dict(activity_count=operational_source['value'],
            activity_source_url=_url(operational_source['url'], filters)),
        queue=serialized_findings[:8], queue_total=len(serialized_findings), queue_url=queue_url,
        ready_sources=ready_sources,
        reporting=reporting, campuses=campuses,
        unconfigured=[dict(label=row['label'], value=row['value'], note=row['note'])
                      for row in attention['unconfigured'][:2]],
    )
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Vary'] = 'Cookie'
    return response


def db_campus_exists(campus_id):
    return Campus.query.filter_by(id=campus_id).with_entities(Campus.id).scalar() is not None
