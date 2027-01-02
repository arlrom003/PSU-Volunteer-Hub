"""Task views derived from campus handoffs and the current evidence."""
import json
from datetime import datetime, timedelta

from flask import url_for
from flask_login import current_user

from app.models import db
from app.models.notification import Notification, matches_guidance_evidence
from app.models.simple_hub import (ActivityEvidenceDecision, DepartmentProposal, HubReport,
                                   ProposalCall, ProposalMasterlist, WorkflowAction)
from app.models.user import User
from app.services import director_report_review, hub_reports, hub_tracking


def handoffs(data):
    waiting, completed = [], []
    director = current_user.role == 'director'
    if not director and current_user.role != 'coordinator':
        return waiting, completed
    allowed = {row['id'] for row in data['campus_chart']}
    campuses = {c.id: c.name for c in data['campuses']
                if c.id in allowed
                and (director or c.id == current_user.campus_id)}
    year = data['year']

    def records(model):
        return model.query.join(ProposalCall).filter(model.campus_id.in_(campuses),
            model.campus_id == ProposalCall.campus_id, hub_tracking.call_cycle() == year).all()

    masters = records(ProposalMasterlist)
    reports = HubReport.query.filter(HubReport.campus_id.in_(campuses), HubReport.year == year).all()
    returned_refs = {r.reference for r in masters + reports if r.status == 'returned'}
    returns = {(ref, version): at for ref, version, at in db.session.query(
        WorkflowAction.reference, WorkflowAction.version, db.func.max(WorkflowAction.created_at)
    ).filter(WorkflowAction.reference.in_(returned_refs),
             WorkflowAction.stage.in_(('returned', 'report_returned'))).group_by(
        WorkflowAction.reference, WorkflowAction.version)}

    def add(record, pending, actor, label, tab, when):
        if record.status == 'returned' and not isinstance(record, DepartmentProposal):
            when = returns.get((record.reference, record.version), when)
        url = None
        if not director:
            url = (url_for('workspaces.reports', year=year, record=record.id, quarter=record.quarter or 0)
                   if tab == 'reports' else url_for('workspaces.annual', year=year, tab=tab, record=record.id))
        (waiting if pending else completed).append(dict(
            code=f'{record.reference} v{record.version}', title=label, campus_name=campuses[record.campus_id],
            phase='annual', group='annual', stage_label='Awaiting response' if pending else 'Review complete',
            actor=actor, date_label=(when + timedelta(hours=8)).strftime('%d %b %Y') if when else 'Not recorded',
            url=url, action_label='View record' if url else 'Awaiting response' if pending else 'Review complete',
            event=None, has_coordinator=False))

    responded = {m.replaces_id for m in masters if m.status in ('endorsed', 'confirmed', 'returned')}
    for row in masters:
        if director:
            if row.status == 'returned' and row.id not in responded:
                add(row, True, 'Coordinator', 'Masterlist returned for correction', 'masterlist', row.endorsed_at)
        elif row.status in ('endorsed', 'confirmed', 'returned'):
            add(row, row.status == 'endorsed', 'Director', 'Masterlist ' + row.status,
                'masterlist', row.confirmed_at or row.endorsed_at)
    if not director:
        proposals = records(DepartmentProposal)
        revised = {p.replaces_id for p in proposals}
        for row in proposals:
            if row.status == 'returned':
                add(row, row.id not in revised, 'Department', 'Proposal returned for correction'
                    if row.id not in revised else 'Revised proposal received', 'submissions', row.decided_at)
            elif row.decided_at and row.status in ('accepted', 'endorsed', 'confirmed'):
                add(row, False, 'Coordinator', 'Proposal accepted', 'submissions', row.decided_at)
    revised = {r.replaces_id: r for r in reports if r.status in ('endorsed', 'returned', 'submitted', 'superseded')}
    pending_reports = {r['id'] for r in director_report_review.queue(year, None, data['campus_id'])} if reports else set()
    for row in reports:
        if data['start'] and row.quarter and not (
                (data['start'].year, data['start'].month) <= (year, row.quarter * 3) and
                (data['end'].year, data['end'].month) >= (year, row.quarter * 3 - 2)):
            continue
        if director and row.status in ('returned', 'superseded') and row.return_reason:
            response = revised.get(row.id)
            add(row, not response, 'Coordinator', 'Revised report received' if response else 'Report returned for correction',
                'reports', response.endorsed_at if response else row.endorsed_at)
        elif director and row.status in ('endorsed', 'submitted') and row.frozen and row.id not in pending_reports:
            add(row, False, 'Director', 'Campus report reviewed', 'reports', row.endorsed_at)
        elif not director and row.status in ('endorsed', 'returned', 'submitted', 'superseded'):
            add(row, row.id in pending_reports, 'Director',
                'Campus report ' + row.status, 'reports', row.endorsed_at)
    events = {r['event'].id: r['event'] for r in data['rows'] if r['event'].campus_id in campuses}
    decisions = ActivityEvidenceDecision.query.filter(ActivityEvidenceDecision.activity_id.in_(events),
        ActivityEvidenceDecision.kind.in_(hub_reports.FORM_KINDS), ActivityEvidenceDecision.document.isnot(None))
    for decision in decisions:
        doc = decision.document or {}
        requested = doc.get('correction_requested_at')
        replaced = doc.get('replaces_milestone_id')
        verified = doc.get('verified_at')
        if director:
            if not (requested or replaced or verified):
                continue
            pending = bool(requested)
            label = 'Correction requested' if requested else 'Document verified' if verified else 'Replacement received'
        else:
            if not replaced:
                continue
            pending = not (verified or requested)
            label = 'Replacement uploaded' if pending else 'Correction requested' if requested else 'Document verified'
        event = events[decision.activity_id]
        try:
            at = datetime.fromisoformat(requested or verified)
        except (ValueError, TypeError):
            at = decision.created_at
        (waiting if pending else completed).append(dict(
            code=hub_reports.FORM_LABELS.get(decision.kind, decision.kind), title=event.title,
            campus_name=campuses[event.campus_id], phase='annual', group='annual', stage_label=label,
            actor='Coordinator' if director and not verified else 'Director',
            date_label=(at + timedelta(hours=8)).strftime('%d %b %Y'),
            url=url_for('workspaces.activities', year=event.date.year, record=event.id, detail='documents',
                        evidence=decision.kind, view='react'), action_label='View document', event=None,
            has_coordinator=False))
    return waiting, completed


def reminders(data, rows, stored):
    """Pair the newest delivery per recipient with its campus, scope and evidence."""
    campuses = {row['id'] for row in data['campus_chart']}
    events = {r['event'].id for r in data['rows']}
    notes = db.session.query(Notification, User.campus_id).join(User, User.id == Notification.user_id).filter(
        Notification.notification_type == 'campus_guidance', User.role == 'coordinator',
        User.campus_id.in_(campuses), db.or_(Notification.related_event_id.is_(None),
                                           Notification.related_event_id.in_(events))).order_by(Notification.id.desc())
    deliveries = {}
    for note, campus in notes:
        try:
            payload = json.loads(note.message)
            identity = payload['identity']
            if identity['campus_id'] != campus or not isinstance(payload['text'], str):
                continue
            if stored:
                if payload['version'] != 2:
                    continue
                key = (campus, identity['review_key'], identity['fingerprint'])
            else:
                if payload['version'] != 1 or identity['goal_year'] != data['year']:
                    continue
                if identity['rule'] == 'no_activities':
                    scope = identity['scope']
                    if scope.get('start_date') != [str(data['start'])] or scope.get('end_date') != [str(data['end'])]:
                        continue
                key = (campus, identity['rule'], identity.get('event_id'))
            deliveries.setdefault(key, {}).setdefault(note.user_id, (note, payload))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    pending, waiting, completed = [], [], []

    def finish(code, title, campus, sent, changed):
        completed.append(dict(code=code, title=title, campus_name=campus, phase='annual',
            stage_label='Evidence updated' if changed else 'Reminder read',
            date_label='Sent ' + (sent + timedelta(hours=8)).strftime('%d %b %Y'),
            actor='Coordinator', url=None, action_label='Follow-up complete'))

    for row in rows:
        if stored:
            saved = row['saved']
            if not saved or saved.status != 'follow_up_sent':
                pending.append(row)
                continue
            key = (saved.campus_id, saved.finding_key, saved.fingerprint)
            snap = saved.snapshot
            code, title, campus = snap['code'], snap['title'], snap['campus']
        else:
            if 'evidence' not in row:
                pending.append(row)
                continue
            code, title = row['code'], row['title']
            campus = row['campus'].name if row['campus'] else None
            key = (row['campus'].id if campus else None, code, row['event'].id if row['event'] else None)
        matched = [note for note, payload in deliveries.get(key, {}).values()
                   if stored or code == 'no_activities' or matches_guidance_evidence(payload, row['evidence'])]
        if matched or not stored:
            deliveries.pop(key, None)
        changed = stored and row['changed']
        if changed and row['detected']:
            pending.append(row)
            continue
        needs_update = stored and code in ('no_targets', 'remaining_goals', 'no_activities')
        if not changed and (needs_update or not any(note.is_read for note in matched)):
            (waiting if matched or stored else pending).append(row)
            continue
        finish(code, title, campus, matched[0].created_at if matched else saved.updated_at, changed)
    if not stored:
        from app.services.staff_overview import FINDING_LABELS
        names = {c.id: c.name for c in data['campuses']}
        sources = {r['event'].id: r['event'].campus_id for r in data['rows']}
        for (campus, code, event_id), recipients in deliveries.items():
            if code not in FINDING_LABELS or campus not in names:
                continue
            if event_id is not None and sources.get(event_id) != campus:
                continue
            if code in ('no_targets', 'remaining_goals') and not data.get('show_annual_findings', True):
                continue
            if code == 'no_activities' and not data.get('allow_scheduling'):
                continue
            note, _ = next(iter(recipients.values()))
            finish(code, FINDING_LABELS[code], names[campus], note.created_at, True)
    return pending, waiting, completed
