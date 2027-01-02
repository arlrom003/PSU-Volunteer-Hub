from flask import Blueprint, abort, current_app, jsonify, request, url_for
from flask_login import current_user
from sqlalchemy import case, extract, func, or_
from sqlalchemy.orm import selectinload

from app.models import db
from app.models.event import Attendance, Campus, Event, EventAnnouncement, ExternalParticipant, Milestone, Registration
from app.models.user import User
from app.models.simple_hub import (ApprovalRecord, DepartmentProposal, HubActivityLink,
                                   HubReport, HubReportItem)
from app.services import hub_reports
from app.services.roster_identity import occupied_slots
from app.services.activity_workflow import (schedule_version, attendance_close, attendance_open, attendance_start,
                                           external_registration_open, local_now)


api_v1_activities_bp = Blueprint('api_v1_activities', __name__, url_prefix='/api/v1')


@api_v1_activities_bp.get('/workspaces/activities')
def workspace_activities():
    if not current_user.is_authenticated:
        response = jsonify(error='Sign in to view this workspace.', sign_in_url=url_for('auth.login'))
        response.headers['Cache-Control'] = 'no-store'
        return response, 401
    role = current_user.role
    if role not in ('coordinator', 'director', 'admin'):
        abort(403)

    try:
        year = int(request.args.get('year') or local_now().year)
    except (TypeError, ValueError):
        abort(400, description='Year must be a calendar year.')
    if not 2000 <= year <= 9999:
        abort(400, description='Year must be a calendar year.')

    if request.args.get('record') and request.args.get('record', type=int) is None:
        abort(400, description='Record must be a valid activity ID.')

    tab = request.args.get('tab', 'all')
    if tab not in ('all', 'upcoming', 'ongoing', 'past', 'cancelled'):
        abort(400, description='Choose a valid activity status.')
    detail = request.args.get('detail', 'summary')
    if detail not in ('summary', 'participants', 'attendance', 'documents', 'results'):
        abort(400, description='Choose a valid activity view.')
    detail_page = request.args.get('detail_page', 1, type=int)
    if detail_page < 1:
        abort(400, description='Choose a valid activity detail page.')
    record = request.args.get('record', type=int)
    campus_id = None
    if role == 'coordinator':
        campus_id = current_user.campus_id
        if not campus_id:
            abort(403)
    elif request.args.get('campus'):
        campus_id = request.args.get('campus', type=int)
        if not campus_id or not db_campus_exists(campus_id):
            abort(400, description='Choose a listed campus.')

    now = local_now()
    query = Event.query.filter(extract('year', Event.date) == year)
    if campus_id is not None:
        query = query.filter(Event.campus_id == campus_id)
    # Director and Admin may see published activity records and their cancellations.
    if role in ('director', 'admin'):
        query = query.filter(Event.lifecycle_status.in_(('approved', 'cancelled')))
    categories = [name for name, in query.with_entities(Event.category).distinct()
                  .order_by(Event.category) if name]
    scheduled = query.filter(Event.lifecycle_status == 'approved', Event.end_date > Event.date)
    # A record outside the current filter can enter it when delivery starts or ends.
    boundary = scheduled.filter(Event.end_date > now).with_entities(
        func.min(case((Event.date > now, Event.date), else_=Event.end_date))).scalar()
    if tab == 'upcoming':
        query = scheduled.filter(Event.date > now)
    elif tab == 'ongoing':
        query = scheduled.filter(Event.date <= now, Event.end_date > now)
    elif tab == 'past':
        query = scheduled.filter(Event.end_date <= now)
    elif tab == 'cancelled':
        query = query.filter(Event.lifecycle_status == 'cancelled')

    category = request.args.get('category', '').strip()
    if category:
        query = query.filter(Event.category == category)
    total = query.count()
    limit = 250
    batch = request.args.get('batch', 1, type=int)
    last_batch = max(1, (total + limit - 1) // limit)
    batch = min(max(1, batch), last_batch)
    offset = (batch - 1) * limit
    events = query.order_by(Event.date.desc(), Event.id.desc()).offset(offset).limit(limit).all()
    selected = None
    if record:
        selected_query = Event.query.filter(Event.id == record, extract('year', Event.date) == year)
        if campus_id is not None:
            selected_query = selected_query.filter(Event.campus_id == campus_id)
        if role in ('director', 'admin'):
            selected_query = selected_query.filter(Event.lifecycle_status.in_(('approved', 'cancelled')))
        selected = selected_query.first()
    if record and selected is None:
        # Distinguish scope denial from a genuinely missing record without revealing existence.
        abort(404)

    workflow = None
    detail_data = None
    quarterly = {}
    if role == 'coordinator':
        for report in HubReport.query.filter_by(campus_id=campus_id, year=year, scope='quarterly').filter(
                HubReport.status != 'superseded').order_by(HubReport.id):
            quarterly[report.quarter] = report

    def readiness_for(event):
        state = activity_readiness(event, now)
        if role == 'coordinator' and state['ready']:
            quarter = (event.date.month - 1) // 3 + 1
            report = quarterly.get(quarter)
            label, note = 'Prepare quarterly report', f'No Q{quarter} report has been created.'
            if report:
                if report.status == 'draft':
                    label, note = 'Add to draft', f'This activity can be added to the Q{quarter} draft.'
                    if event.id in hub_reports.excluded_ids(report):
                        label, note = 'Review exclusions', 'This activity is excluded from the draft.'
                    elif any(item.activity_id == event.id for item in report.items):
                        label, note = 'Open draft', 'This activity is included in the draft.'
                elif report.status == 'returned':
                    label, note = 'Review returned report', 'Open the returned report to prepare a revised draft.'
                else:
                    included = any(row.get('activity_id') == event.id
                                   for row in (report.frozen or {}).get('activities', []))
                    label = 'View frozen report'
                    note = (f'This activity is included in the frozen Q{quarter} report.' if included else
                            f'This activity is outside the frozen Q{quarter} report. Contact the Director about a correction.')
            state.update(report_label=label, report_note=note, report_url=url_for(
                'workspaces.reports', tab='reports', year=event.date.year, quarter=quarter,
                record=report.id if report else None, view='react', activity=event.id))
        return state

    selected_readiness = readiness_for(selected) if selected else None
    if selected is not None:
        link = HubActivityLink.query.filter_by(event_id=selected.id).first()
        status = selected.lifecycle_status
        ended = selected_readiness['ended']
        requirements = []
        publish_blockers = []
        attendance_active = selected_readiness['attendance_open']
        attendance_missing = (len(selected_readiness['attendance_gaps'])
                              if status == 'approved' and (attendance_active or ended) else 0)
        evidence_missing = []
        if status == 'approved' and ended:
            evidence_missing = selected_readiness['evidence_gaps']
            if attendance_missing:
                requirements.append(
                    f'{attendance_missing} attendance outcome'
                    f'{"s are" if attendance_missing != 1 else " is"} not recorded.')
            requirements.extend(evidence_missing)
        elif status == 'approved' and (not selected.end_date or selected.end_date <= selected.date):
            requirements.append('An activity end time is required to assess report readiness.')

        if role == 'coordinator' and status == 'draft' and link:
            if link.campus_id != current_user.campus_id:
                publish_blockers.append('This activity is not owned by your campus.')
            else:
                from app.services import hub_activity
                source = hub_activity.approved_proposal(
                    link.proposal_id, current_user.campus_id, link.proposal_version)
                if source is None:
                    publish_blockers.append(
                        'The linked proposal is no longer approved. Recheck the masterlist.')
                elif hub_activity.published_activity(source).first():
                    publish_blockers.append('An activity is already posted for this proposal. Open it in Activities.')
            if selected.lifecycle_status != 'draft':
                publish_blockers.append('Only a draft activity can be published here.')
            if not selected.date or selected.date <= now:
                publish_blockers.append(
                    'The activity must start in the future before publication.')

        stage = {'draft': 'Preparation', 'cancelled': 'Cancelled'}.get(status, 'Scheduled')
        if status == 'approved' and ended:
            stage = 'Reporting Requirements' if requirements else 'Ready for Reporting'
        elif selected_readiness['schedule'] == 'unknown' and status == 'approved':
            stage = 'Incomplete schedule'
        elif selected_readiness['schedule'] == 'ongoing':
            stage = 'Delivery'
        workflow = dict(
            stage=stage, requirements=requirements,
            publish_blockers=publish_blockers,
            attendance_missing=attendance_missing,
            evidence_missing_count=len(evidence_missing),
            attendance_url=(url_for('workspaces.activities', tab='all', year=selected.date.year,
                                    record=selected.id, detail='attendance', view='react')
                            if role == 'coordinator' and status == 'approved' and (attendance_active or ended) else None),
            documents_url=(url_for('workspaces.activities', tab='all', year=selected.date.year,
                                   record=selected.id, detail='documents', view='react')
                           if role == 'coordinator' and status == 'approved' and ended else None),
            publish_url=(url_for('hub.activity_publish', link_id=link.id)
                         if role == 'coordinator' and status == 'draft' and link
                         and not publish_blockers else None),
            preview_url=(url_for('workspaces.activities', tab='all', year=selected.date.year,
                                 record=selected.id, detail='summary', preview='1', view='react')
                         if role == 'coordinator' and status == 'draft' and link else None),
            reference=link.reference if link else None,
        )
        if role == 'coordinator' and detail == 'summary' and status in ('approved', 'cancelled'):
            if status == 'approved' and (not selected.end_date or selected.end_date > now):
                workflow['cancel_url'] = url_for('workspace.cancel_activity', event_id=selected.id, schedule_version=schedule_version(selected))
            from app.routes.coordinator import _activity_form_context
            form = _activity_form_context(event=selected)
            workflow['edit'] = dict(
                readonly_reason=('Cancelled activities cannot be edited.' if status == 'cancelled' else
                    'Started activities cannot be edited. Only upcoming published activities can be edited.'
                    if selected.date <= now else None),
                registrations=occupied_slots(selected.id),
                action=url_for('coordinator.edit_activity', event_id=selected.id,
                               aop_version=form['aop_version'], schedule_version=form['schedule_version']),
                title=selected.title, description=selected.description, date=selected.date.isoformat(),
                end_date=selected.end_date.isoformat() if selected.end_date else None,
                location=selected.location, category=selected.category, department=selected.conducting_department,
                slots=selected.slots, max_slots=form['max_slots'], target=selected.target_participants,
                partner_target=(selected.audience or {}).get('expected_partner_participants'),
                withdrawal_days=(selected.date - (selected.cancellation_deadline or selected.date)).days,
                cover=selected.cover_image_name, categories=form['categories'],
                departments=sorted({*form['departments'], *([selected.conducting_department] if selected.conducting_department else [])}),
                skills=[dict(key=row.name, label=row.name) for row in form['skill_choices']],
                selected_skills=[row.name for row in selected.required_skills_rel],
                sdgs=[dict(key=str(row.id), label=f'SDG {row.number} · {row.name}') for row in form['sdgs']],
                selected_sdgs=[str(row.id) for row in selected.sdgs],
                goals=[dict(key=str(row.id), label=row.name) for row in form['aop_goals']],
                selected_goals=form['selected_aop_goals'])
        if link and detail == 'summary':
            from app.services.hub_calendar import configured
            calendar = configured()
            workflow['preparation'] = dict(
                proposal=link.proposal.reference if link.proposal else None,
                proposal_version=link.proposal_version, campus=link.campus,
                unit=link.unit, annual_cycle=link.annual_cycle,
                planning_alignment=link.planning_alignment,
                external_agency=link.is_external_agency,
                approval_reference=link.presidential_approval_reference,
                approval_date=link.presidential_approval_date.isoformat()
                    if link.presidential_approval_date else None,
                endorsement=link.endorsement_reference,
                deadline_note=link.report_deadline_note,
                clearances=link.participant_clearance or [],
                due_date=link.report_due_date.isoformat() if link.report_due_date else None,
                calendar_reference=link.calendar_reference,
                calendar_configured=calendar is not None,
                save_url=url_for('hub.external_agency_record', link_id=link.id)
                    if role == 'coordinator' and link.campus_id == campus_id else None)
        if detail in ('participants', 'attendance'):
            from app.services.attendance_state import default_condition, roster_filter, state
            roster_query = Registration.query.filter_by(event_id=selected.id)
            noncancelled = roster_query.filter(Registration.status != 'cancelled')
            aggregate = role != 'coordinator'
            eligible = Registration.certificate_statuses(selected, now)
            present = noncancelled.filter(Registration.attendance_record.has(Attendance.status == 'present'))
            summary = dict(registered=noncancelled.count(),
                external=noncancelled.filter(Registration.external_participant_id.isnot(None)).count(),
                present=present.count(),
                certificate_eligible=present.filter(Registration.status.in_(eligible)).count())
            full_roster = (detail == 'attendance' and role == 'coordinator'
                       and request.args.get('roster_view') == 'interactive')
            unified = aggregate or request.args.get('roster') == 'all'
            external_attendance = request.args.get('roster') == 'external'
            attendance_counts = None
            if detail == 'attendance':
                roster_query = noncancelled if unified else noncancelled.filter(Registration.external_participant_id.isnot(None)
                    if external_attendance else Registration.user_id.isnot(None))
                effective_status = case((default_condition(now), 'absent'), else_=Attendance.status)
                totals = (roster_query.join(Event, Event.id == Registration.event_id)
                          .outerjoin(Attendance, Attendance.registration_id == Registration.id)
                          .with_entities(effective_status, func.count(Registration.id))
                          .group_by(effective_status).all())
                attendance_counts = {status or 'unmarked': count for status, count in totals}
            roster_search = (request.args.get('roster_q') or request.args.get('volunteer_search') or '').strip()[:200]
            attendance_filter = request.args.get('attendance_status', '').strip()
            registration_filter = request.args.get('registration_status', '').strip()
            if registration_filter not in ('', 'pending', 'confirmed', 'completed', 'cancelled'):
                abort(400, description='Choose a valid registration filter.')
            if attendance_filter not in ('', 'present', 'absent', 'excused', 'unmarked'):
                abort(400, description='Choose a valid attendance filter.')
            if role != 'coordinator' and (roster_search or attendance_filter or registration_filter):
                abort(403)
            if registration_filter and not full_roster:
                roster_query = roster_query.filter(Registration.status == registration_filter)
            if roster_search and not full_roster:
                roster_query = roster_query.filter(or_(
                    Registration.user.has(or_(User.name.icontains(roster_search, autoescape=True),
                                               User.id_number.icontains(roster_search, autoescape=True),
                                               User.email.icontains(roster_search, autoescape=True))),
                    Registration.external_participant.has(or_(
                        ExternalParticipant.name.icontains(roster_search, autoescape=True),
                        ExternalParticipant.id_number.icontains(roster_search, autoescape=True),
                        ExternalParticipant.email.icontains(roster_search, autoescape=True)))))
            if attendance_filter and not full_roster:
                roster_query = roster_filter(roster_query, attendance_filter, selected, now)
            total = summary['registered'] if aggregate else roster_query.count()
            page_size = max(1, total) if full_roster or aggregate else 5
            if full_roster:
                roster_query = roster_query.options(selectinload(Registration.attendance_record),
                    selectinload(Registration.external_participant), selectinload(Registration.user))
            pages = max(1, (total + page_size - 1) // page_size)
            detail_page = min(detail_page, pages)
            registrations = [] if aggregate else roster_query.order_by(Registration.id.desc()).offset(
                (detail_page - 1) * page_size).limit(page_size).all()
            def registration_data(row):
                mark = state(row, now)
                return dict(id=row.id,
                    certificate_eligible=row.status in eligible and mark['status'] == 'present',
                    student_id=row.user.id_number if full_roster and not external_attendance and row.user else None,
                    external_reference=(row.external_participant.id_number if full_roster and unified and row.external_participant else None),
                    name=(row.participant.name if row.participant and row.participant.name else
                          'External participant' if row.external_participant_id else 'Volunteer'),
                    email=(row.participant.email if row.participant else None),
                    kind='External participant' if row.external_participant_id else 'PSU volunteer',
                    registration_status=row.status.replace('_', ' ').title(),
                    registered_at=row.registered_at.isoformat() if row.registered_at else None,
                    attendance_status=mark['status'] or '', attendance_default=mark['basis'] == 'system_default')
            detail_data = dict(total=total, page=detail_page, pages=pages,
                summary=summary, aggregate_only=aggregate,
                roster_q=roster_search, attendance_filter=attendance_filter, registration_filter=registration_filter,
                attendance_open=attendance_active,
                can_edit=(detail == 'attendance' and role == 'coordinator' and
                          attendance_active),
                submit_url=None if aggregate else (url_for('workspace.external', event_id=selected.id)
                    if external_attendance else url_for('coordinator.attendance')),
                attendance_counts=attendance_counts,
                external_attendance=external_attendance,
                registrations=[registration_data(row) for row in registrations])
            if detail == 'participants' and role == 'coordinator' and external_registration_open(selected, now):
                from app.models.workspace import PartnerAgency
                detail_data['external_form'] = dict(
                    action=url_for('workspace.external_new', event_id=selected.id),
                    mark_present=attendance_active,
                    agencies=[dict(id=row.id, label=row.name) for row in
                        PartnerAgency.query.filter_by(campus_id=campus_id).order_by(PartnerAgency.name)])
        elif detail == 'documents':
            from app.services.activity_documents import ANNOUNCEMENT_LABELS
            from app.services.activity_workflow import activity_ended, can_verify_evidence
            documents_locked = activity_ended(selected, now)
            from app.services.attendance_state import state as attendance_state
            from app.models.simple_hub import ActivityEvidenceDecision
            milestone_query = Milestone.query.filter_by(event_id=selected.id).order_by(
                Milestone.uploaded_at.desc(), Milestone.id.desc())
            announcement_query = EventAnnouncement.query.filter_by(event_id=selected.id).order_by(
                EventAnnouncement.created_at.desc(), EventAnnouncement.id.desc())
            milestone_count = milestone_query.count()
            announcement_count = announcement_query.count()
            pages = max(1, (max(milestone_count, announcement_count) + 24) // 25)
            if detail_page > pages:
                abort(404)
            offset = (detail_page - 1) * 25
            milestones = milestone_query.offset(offset).limit(25).all()
            announcements = announcement_query.offset(offset).limit(25).all()

            noncancelled = Registration.query.filter_by(event_id=selected.id).filter(
                Registration.status != 'cancelled')
            attendance_summary = dict(
                registered=noncancelled.count(),
                external=noncancelled.filter(Registration.external_participant_id.isnot(None)).count(),
                present=noncancelled.filter(Registration.attendance_record.has(
                    Attendance.status == 'present')).count())
            roster = []
            for row in noncancelled.order_by(Registration.id.desc()).limit(25).all():
                mark = attendance_state(row, now)
                roster.append(dict(id=row.id,
                    name=(row.participant.name if row.participant and row.participant.name else
                          'External participant' if row.external_participant_id else 'Volunteer'),
                    kind='External participant' if row.external_participant_id else 'PSU volunteer',
                    registration_status=row.status.replace('_', ' ').title(),
                    attendance_status=mark['status'] or '',
                    attendance_default=mark['basis'] == 'system_default'))

            from app.services.hub_reports import FORM_KINDS
            from app.services.hub_activity import proposal_attachment_key
            from app.services.hub_documents import private_file
            saved_decisions = {row.kind: row for row in ActivityEvidenceDecision.query.filter_by(
                activity_id=selected.id).order_by(ActivityEvidenceDecision.id)}
            decisions = []
            for kind in FORM_KINDS:
                row = saved_decisions.get(kind)
                document = row.document if row else None
                draft_option = None
                if document:
                    milestone = (db.session.get(Milestone, document.get('milestone_id'))
                                 if document.get('milestone_id') else None)
                    if milestone and (milestone.event_id != selected.id or milestone.category != kind):
                        milestone = None
                    if milestone is None:
                        milestone = Milestone.query.filter_by(
                            event_id=selected.id, category=kind).order_by(
                                Milestone.uploaded_at.desc(), Milestone.id.desc()).first()
                    if milestone:
                        if (role == 'coordinator' and kind == 'terminal_report' and row.status == 'required'
                                and not document.get('verified_at')
                                and document.get('milestone_id') in (None, milestone.id)
                                and can_verify_evidence(selected, kind, document, role, now)):
                            draft_option = hub_reports.terminal_draft_option(selected, milestone, now)
                        same_upload = document.get('milestone_id') == milestone.id
                        document = {**document, 'milestone_id': milestone.id,
                            'filename': milestone.filename,
                            'download_url': url_for('coordinator.download_milestone',
                                                    milestone_id=milestone.id),
                            'verified_at': document.get('verified_at') if same_upload else None,
                            'correction_requested_at': (document.get('correction_requested_at')
                                                        if same_upload else None),
                            'correction_reason': (document.get('correction_reason')
                                                  if same_upload else None)}
                    else:
                        document = None
                decisions.append(dict(kind=kind,
                    proposal_key=proposal_attachment_key(selected) if kind == 'proposal' and role == 'coordinator' else None,
                    can_reuse_proposal=bool(kind == 'proposal' and selected.proposal_document
                        and private_file(selected.proposal_document.get('path'))),
                    status=row.status if row else (
                        'unrecorded' if documents_locked and kind == 'proposal' else 'required'),
                    reason=row.reason if row else None,
                    document=document,
                    draft_option=draft_option,
                    can_verify=bool(row and row.status == 'required' and
                                    can_verify_evidence(selected, kind, row.document, role, now)),
                    decision_url=url_for('workspace.document_decision', event_id=selected.id),
                    verify_url=url_for('workspace.verify_activity_document', event_id=selected.id),
                    correction_request_url=url_for('workspace.request_activity_correction',
                                                   event_id=selected.id)))

            reports_query = HubReport.query.filter_by(campus_id=selected.campus_id)
            if role in ('director', 'admin'):
                reports_query = reports_query.filter(HubReport.status.in_(
                    ('endorsed', 'submitted', 'superseded')))
            item_query = HubReportItem.query.filter_by(activity_id=selected.id).filter(
                HubReportItem.report_id.in_(reports_query.with_entities(HubReport.id).statement)
            ).order_by(HubReportItem.id.desc())
            results = [dict(reference=item.report.reference, version=item.report.version,
                            status=item.report.status.replace('_', ' ').title(),
                            category=item.category, conducted=item.conducted,
                            participated=item.participated,
                            beneficiary_encounters=item.beneficiary_encounters,
                            category_codes=[hub_reports._code_parts(entry)[1]
                                            for entry in item.category_codes or []],
                            url=url_for('workspaces.reports', record=item.report_id,
                                        year=item.report.year, quarter=item.report.quarter or 0))
                       for item in item_query.limit(25).all()]

            detail_data = dict(
                page=detail_page, pages=pages,
                documents=[dict(id=row.id, filename=row.filename, category=row.category,
                    uploaded_at=row.uploaded_at.isoformat() if row.uploaded_at else None,
                    unavailable=(row.upload_path or '').startswith('uploads/'),
                    download_url=(url_for('coordinator.download_milestone', milestone_id=row.id)
                        if not (row.upload_path or '').startswith('uploads/') else None))
                    for row in milestones],
                announcements=[dict(id=row.id, kind=row.announcement_type.replace('_', ' ').title(),
                    message=row.message, created_at=row.created_at.isoformat() if row.created_at else None)
                    for row in announcements],
                upload_url=(url_for('workspace.document_upload', event_id=selected.id)
                    if role == 'coordinator' and status != 'cancelled' else None),
                announcement_url=(url_for('workspace.announcement_new', event_id=selected.id)
                    if role == 'coordinator' and status != 'cancelled' else None),
                announcement_types=ANNOUNCEMENT_LABELS,
                max_upload_bytes=current_app.config['MILESTONE_MAX_BYTES'],
                documents_locked=documents_locked,
                attendance_summary=attendance_summary,
                attendance_gaps=len(hub_reports.attendance_gaps(selected.id, now)),
                evidence_gaps=selected_readiness['evidence_gaps'],
                roster=roster,
                evidence_decisions=decisions,
                results=results,
                details=dict(location=selected.location,
                             department=selected.conducting_department,
                             campus=selected.campus.name if selected.campus else None,
                             reference=link.reference if link else None,
                             approval_reference=(link.presidential_approval_reference
                                                 if link else None)))
        elif detail == 'results':
            reports_query = HubReport.query.filter_by(campus_id=selected.campus_id)
            if role in ('director', 'admin'):
                reports_query = reports_query.filter(HubReport.status.in_(
                    ('endorsed', 'submitted', 'superseded')))
            item_query = HubReportItem.query.filter_by(activity_id=selected.id).filter(
                HubReportItem.report_id.in_(reports_query.with_entities(HubReport.id).statement)
            ).order_by(HubReportItem.id.desc())
            total = item_query.count()
            pages = max(1, (total + 24) // 25)
            if detail_page > pages:
                abort(404)
            items = item_query.offset((detail_page - 1) * 25).limit(25).all()
            detail_data = dict(page=detail_page, pages=pages,
                results=[dict(reference=item.report.reference,
                version=item.report.version, status=item.report.status.replace('_', ' ').title(),
                category=item.category, conducted=item.conducted, participated=item.participated,
                beneficiary_encounters=item.beneficiary_encounters,
                category_codes=[hub_reports._code_parts(entry)[1] for entry in item.category_codes or []],
                url=url_for('workspaces.reports', record=item.report_id,
                    year=item.report.year, quarter=item.report.quarter or 0))
                for item in items])

    rows = []
    for event in events:
        registered_query = Registration.query.filter_by(event_id=event.id).filter(
            Registration.status != 'cancelled')
        registered = registered_query.count()
        present = registered_query.filter(Registration.attendance_record.has(
            Attendance.status == 'present')).count()
        uploaded = Milestone.query.filter_by(event_id=event.id).count()
        state = selected_readiness if event is selected else readiness_for(event)
        evidence_gaps = state['evidence_gaps']
        attendance_gaps = len(state['attendance_gaps'])
        ended = state['ended']
        if event.lifecycle_status == 'cancelled':
            stage = 'Cancelled'
            next_action = 'Inspect record'
        elif event.lifecycle_status != 'approved':
            stage = 'Draft'
            next_action = 'Edit details'
        elif not event.end_date or event.end_date <= event.date:
            stage, next_action = 'Incomplete schedule', 'Review schedule'
        elif ended and (evidence_gaps or attendance_gaps):
            stage = 'Ended — Incomplete'
            next_action = 'Complete evidence'
        elif ended:
            stage = 'Report Ready'
            next_action = 'View report'
        else:
            stage = event.lifecycle_status.replace('_', ' ').title()
            next_action = 'Edit details'
        rows.append({
            'readiness': state,
            'id': event.id,
            'title': event.title,
            'date': event.date.isoformat() if event.date else None,
            'end_date': event.end_date.isoformat() if event.end_date else None,
            'status': event.lifecycle_status,
            'category': event.category,
            'department': event.conducting_department,
            'campus': event.campus.name if role in ('director', 'admin') and event.campus else None,
            'detail_url': url_for('workspace.activity', event_id=event.id),
            'summary': dict(registered=registered, present=present, uploaded=uploaded,
                            gaps=len(evidence_gaps) + attendance_gaps, stage=stage,
                            next_action=next_action),
        })
    compose_id = request.args.get('compose', type=int)
    start = None
    if role == 'coordinator':
        from app.services.hub_activity import posting_drafts, posting_key, posting_snapshot, published_activity
        drafts = posting_drafts()
        from app.models.simple_hub import ProposalCall
        from app.services.hub_tracking import call_cycle
        proposals = (DepartmentProposal.query.join(ProposalCall)
                     .filter(DepartmentProposal.campus_id == campus_id,
                             DepartmentProposal.status == 'confirmed', call_cycle() == year,
                             ~published_activity(DepartmentProposal).exists())
                     .order_by(DepartmentProposal.id.desc()).all())
        draft_links = {(row.proposal_id, row.proposal_version): row for row in HubActivityLink.query.join(Event,
            HubActivityLink.event_id == Event.id).filter(HubActivityLink.campus_id == campus_id,
                Event.lifecycle_status == 'draft').order_by(HubActivityLink.id).all()}
        start = dict(
            proposals=[dict(id=row.id, label=f'{row.reference} · {row.title or row.department_name}',
                            draft_activity_id=link.event_id if (link := draft_links.get((row.id, row.version))) else None,
                            draft_year=link.event.date.year if link else None)
                       for row in proposals],
            saved_ids=[row.id for row in proposals if posting_key(row) in drafts],
            saved_drafts_url=url_for('workspace.draft_list'), form=None)
        if request.args.get('compose'):
            proposal = next((item for item in proposals if item.id == compose_id), None)
            if not proposal:
                abort(404)
            draft = drafts.get(posting_key(proposal))
            payload = draft.payload if draft else {}
            if 'revision' in request.args and request.args.get('revision', type=int) != proposal.version:
                abort(409, description='The approved proposal changed. Start a new draft from the current version.')
            from pathlib import Path
            from app.services import hub_documents
            from app.models.event import SdgGoal
            from app.models.user import Skill
            from app.models.workspace import PartnerAgency
            from app.routes.coordinator import _activity_categories, _max_event_slots
            from app.routes.proposal import stored_record
            from app.routes.workspace import ACTIVITY_FIELDS, audience_departments
            from app.services.aop_goals import choices
            from app.services.hub_activity import posting_defaults, recurring_templates
            from app.services.proposal_record import POSTING_CAPTURE_KEYS, POSTING_RECORD_KEYS

            agencies = PartnerAgency.query.filter_by(campus_id=campus_id).order_by(PartnerAgency.name).all()
            goals = choices(campus_id)
            suggestions = {}
            pristine = not payload or payload.get('_posting_pristine')
            approved_values = posting_defaults(proposal, suggestions=suggestions if pristine else None)
            categories = _activity_categories()
            max_slots = _max_event_slots()
            if int(suggestions.get('slots', ['0'])[0]) > max_slots:
                suggestions.pop('slots')
            payload = payload or approved_values
            departments = audience_departments()
            record = stored_record(payload)
            source = proposal.document or {}
            name = Path(source.get('name') or '').name
            document = None
            if name and hub_documents.private_file(source.get('path')):
                token = hub_documents.make_token('proposal', proposal)
                document = dict(name=name, download_url=url_for('hub.document_download', token=token),
                                file_url=url_for('hub.document_file', token=token)
                                if name.lower().endswith('.pdf') else None)
            approval = ApprovalRecord.query.filter_by(proposal_id=proposal.id).order_by(
                ApprovalRecord.id.desc()).first()
            snapshot = posting_snapshot(proposal, draft)
            start['form'] = dict(
                posting_snapshot=snapshot,
                recovery_key=f"posting:{current_user.id}:{campus_id}:{proposal.id}:{proposal.version}:{snapshot}",
                approval_reference=(approval.approval_identifier if approval else None),
                approval_authority=(approval.approving_authority if approval else None),
                approval_date=(approval.decision_date.isoformat()
                               if approval and approval.decision_date else None),
                proposal_id=proposal.id, proposal_reference=proposal.reference,
                proposal_version=proposal.version, proposal_title=proposal.title or Path(name).stem,
                document=document,
                unit=proposal.department_name, action=url_for('hub.activity_start'),
                values={key: payload[key] for key in ACTIVITY_FIELDS - {'proposal_record'} if key in payload},
                suggestions=suggestions,
                approved_values={
                    **{key: approved_values[key] for key in ACTIVITY_FIELDS - {'proposal_record'}
                       if key in approved_values},
                    **({'title': [proposal.title]} if proposal.title else {}),
                    **({'conducting_department': [proposal.department_name]}
                       if proposal.department_name in departments else {}),
                },
                partnership={key: record[key] for key in POSTING_RECORD_KEYS if key in record},
                capture_checks=[key for key, value in payload.get('_capture', {}).items()
                                if key in POSTING_CAPTURE_KEYS and value.get('state') == 'Needs Review'],
                cover=(payload.get('_files', {}).get('cover_image') or {}).get('name'),
                categories=categories, max_slots=max_slots,
                pristine=bool(pristine),
                templates=recurring_templates(campus_id, now, categories, max_slots, agencies),
                departments=departments,
                sdgs=[dict(id=row.id, label=f'SDG {row.number} · {row.name}')
                      for row in SdgGoal.query.order_by(SdgGoal.number)],
                skills=[dict(id=row.id, label=row.name) for row in Skill.query.filter_by(
                    is_active=True).order_by(Skill.name)],
                goals=[dict(id=row.id, label=row.name, expired=row.expired) for row in goals],
                agencies=[dict(id=row.id, label=row.name) for row in agencies],
                agreements=[dict(id=agreement.id, agency_id=row.id,
                    label=f'{row.name} · {agreement.reference} ({agreement.valid_from} to {agreement.valid_until})')
                    for row in agencies for agreement in row.agreements])
    elif request.args.get('compose'):
        abort(403)

    selected_summary = None
    if selected is not None:
        selected_query = Registration.query.filter_by(event_id=selected.id).filter(
            Registration.status != 'cancelled')
        selected_summary = dict(
            registered=selected_query.count(),
            present=selected_query.filter(Registration.attendance_record.has(
                Attendance.status == 'present')).count(),
            uploaded=Milestone.query.filter_by(event_id=selected.id).count(),
            gaps=(len(selected_readiness['evidence_gaps'])
                  + len(hub_reports.attendance_gaps(selected.id, now))))

    if selected and workflow and role == 'coordinator':
        workflow['report_preparation_url'] = selected_readiness.get('report_url')

    result = {
        'year': year, 'tab': tab, 'campus_id': campus_id,
        'campus_name': (db.session.get(Campus, campus_id).name if campus_id else None),
        'campuses': ([{'id': campus.id, 'name': campus.name}
                      for campus in Campus.query.order_by(Campus.name).all()]
                     if role in ('director', 'admin') else []),
        'items': rows, 'total': total, 'truncated': total > len(rows),
        'batch': batch, 'offset': offset,
        'categories': categories,
        'schedule_transition_ms': int((boundary - now).total_seconds() * 1000) + 1 if boundary else None,
        'selected': ({'id': selected.id, 'title': selected.title,
                      'readiness': selected_readiness,
                      'date': selected.date.isoformat() if selected.date else None,
                      'end_date': selected.end_date.isoformat() if selected.end_date else None,
                      'status': selected.lifecycle_status, 'category': selected.category,
                      'department': selected.conducting_department,
                      'description': selected.description,
                      'location': selected.location,
                      'slots': selected.slots,
                       'summary': selected_summary,
                      'workflow': workflow,
                      'detail': detail,
                      'detail_data': detail_data,
                      'campus': selected.campus.name if selected.campus else None,
                      'detail_url': url_for('workspace.activity', event_id=selected.id)}
                     if selected else None),
        'session_activity_url': url_for('auth.session_activity'),
        'calendar_url': url_for('calendar_workspace.calendar'),
        'start': start,
    }
    response = jsonify(result)
    response.headers['Cache-Control'] = 'no-store'
    response.headers['Vary'] = 'Cookie'
    return response


def activity_readiness(event, now):
    """Use the same publication, end-time and gap checks as campus reporting."""
    cancelled = event.lifecycle_status == 'cancelled'
    published = event.lifecycle_status == 'approved'
    valid_schedule = bool(event.end_date and event.end_date > event.date)
    ended = published and valid_schedule and event.end_date <= now
    window_open = attendance_open(event, now)
    transition_ms = None
    if published and event.end_date and event.end_date > event.date:
        boundary = attendance_close(event) if window_open else attendance_start(event)
        if boundary > now:
            transition_ms = int((boundary - now).total_seconds() * 1000) + 1
    attendance = hub_reports.attendance_gaps(event.id, now)
    evidence = hub_reports.evidence_gaps(event.id, corrections_only=not ended)
    ready = published and ended and not attendance and not evidence
    pending = Registration.query.filter_by(event_id=event.id, status='pending').count()
    if cancelled:
        schedule = 'cancelled'
    elif not published or not valid_schedule:
        schedule = 'unknown'
    else:
        schedule = 'upcoming' if event.date > now else 'past' if ended else 'ongoing'
    link = HubActivityLink.query.filter_by(event_id=event.id).first()
    if cancelled:
        action, section, blocker = 'View cancellation', 'summary', event.cancellation_reason or 'Activity cancelled'
    elif not published:
        action, section, blocker = 'Review & publish', 'summary', 'Not yet published to volunteers'
    elif not valid_schedule:
        action, section, blocker = 'Review schedule', 'summary', 'Set an end time after the start before reporting.'
    elif ready and window_open:
        action, section, blocker = 'Prepare draft', 'results', 'You can prepare a draft. Endorsement opens when attendance locks at midnight Philippine time.'
    elif ready:
        action, section, blocker = 'View readiness', 'results', 'No outstanding requirements'
    elif (ended or window_open) and attendance:
        action = 'Record attendance' if window_open else 'Review attendance'
        section = 'attendance'
        blocker = f"{len(attendance)} attendance outcome{'s' if len(attendance) != 1 else ''} not recorded"
    elif ended and evidence:
        action, section, blocker = 'Complete evidence', 'documents', '; '.join(evidence)
    elif evidence:
        action, section, blocker = 'Review evidence', 'documents', evidence[0]
    elif pending:
        action, section, blocker = 'Review participants', 'participants', f'{pending} pending registrations'
    else:
        action, section, blocker = 'View details', 'summary', 'No action due before delivery' if schedule == 'upcoming' else 'Activity in progress'
    gaps = 0 if cancelled else (len(attendance) + len(evidence) if ended else len(attendance) if window_open else 1 if not published else 0)
    return dict(ready=ready, ended=ended, published=published, cancelled=cancelled,
                schedule=schedule, attendance_open=window_open, attendance_transition_ms=transition_ms,
                attendance_complete=not attendance,
                evidence_complete=ended and not evidence, attendance_gaps=attendance,
                evidence_gaps=evidence, pending=pending, gaps=gaps,
                needs_action=not cancelled and (section == 'documents' or not published or not valid_schedule or bool(pending)
                    or (ended and bool(attendance or evidence)) or (window_open and bool(attendance))),
                action=action, section=section, blocker=blocker,
                reference=link.reference if link else f'Activity #{event.id}',
                unit=(link.unit if link and link.unit else event.conducting_department),
                proposal=link.proposal.reference if link and link.proposal else None,
                proposal_version=link.proposal_version if link else None,
                annual_cycle=link.annual_cycle if link else None,
                cancellation_reason=event.cancellation_reason,
                cancelled_at=event.cancelled_at.isoformat() if event.cancelled_at else None)


def db_campus_exists(campus_id):
    return Campus.query.filter_by(id=campus_id).first() is not None
