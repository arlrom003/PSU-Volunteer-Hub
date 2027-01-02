import { focusStep } from '../shared/focusStep';
import { readTabDraft, writeTabDraft } from '../shared/tabDraft';
import React, { useCallback, useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ActionForm } from '../shared/ActionForm';
import { evidenceLabel, readableRequirement } from '../shared/evidenceLabels';
import { PdfPreview } from '../shared/PdfPreview';
import { ActivityNavigationGuard } from './ActivityNavigationGuard';
import { CoordinatorActivityEdit } from './CoordinatorActivityEdit';
import './activities.css';
import './coordinator.css';

const LIST_PAGE_SIZE = 5;
const COORDINATOR_PAGE_SIZE = 10;

const attendanceHours = 'Attendance opens 30 minutes before the start and closes at midnight after the scheduled end date (Philippine time).';

type QuarterlyDraftOption = { year: number; quarter: number; activity_count: number };

type Readiness = { attendance_open: boolean; attendance_transition_ms: number | null; deadline?: number;
  report_url?: string; report_label?: string; report_note?: string; ready: boolean; ended: boolean; published: boolean; cancelled: boolean;
  schedule: string; attendance_complete: boolean; evidence_complete: boolean;
  attendance_gaps: string[]; evidence_gaps: string[]; pending: number; gaps: number;
  needs_action: boolean; action: string; section: string; blocker: string;
  reference: string; unit: string | null; proposal: string | null; proposal_version: number | null;
  annual_cycle: number | null; cancellation_reason: string | null; cancelled_at: string | null };

type Item = { id: number; title: string; date: string | null; end_date: string | null;
  status: string; category: string | null; department: string | null; campus: string | null;
  detail_url: string;
  readiness?: Readiness;
  summary?: { registered: number; present: number; uploaded: number; gaps: number;
    stage: string; next_action: string } };
type Preparation = { proposal: string | null; proposal_version: number; campus: string | null;
  unit: string | null; annual_cycle: number | null; planning_alignment: string | null;
  external_agency: boolean; approval_reference: string | null; approval_date: string | null;
  endorsement: string | null; deadline_note: string | null; clearances: string[];
  due_date: string | null; calendar_reference: string | null; calendar_configured: boolean;
  save_url: string | null };
export type EditableActivity = {
  action: string; title: string; description: string; date: string; end_date: string | null;
  location: string | null; category: string | null; department: string | null; slots: number;
  max_slots: number; target: number | null; partner_target: number | null; withdrawal_days: number;
  cover: string | null; departments: string[]; categories: string[];
  skills: Choice[]; selected_skills: string[]; sdgs: Choice[]; selected_sdgs: string[];
  goals: Choice[]; selected_goals: string[];
  readonly_reason?: string | null; registrations?: number;
};
type Choice = { key: string; label: string };
type Selected = Item & { description: string; location: string | null; slots: number;
  summary: { registered: number; present: number; uploaded: number; gaps: number };
  workflow: { stage: string; requirements: string[];
  publish_blockers: string[]; attendance_missing: number; evidence_missing_count: number;
  attendance_url: string | null; documents_url: string | null; publish_url: string | null;
  preview_url: string | null; report_preparation_url?: string | null;
  reference: string | null; preparation?: Preparation; edit?: EditableActivity; cancel_url?: string };
  detail: string; detail_data?: {
    total?: number; can_edit?: boolean; attendance_open?: boolean; submit_url?: string; attendance_counts?: Record<string, number>;
    roster_q?: string; attendance_filter?: string; registration_filter?: string;
    aggregate_only?: boolean; external_attendance?: boolean;
    summary?: { registered: number; external: number; present: number; certificate_eligible: number };
    external_form?: { action: string; mark_present: boolean; agencies: Option[] };
    registrations?: Array<{ id: number; name: string; external_reference?: string | null; student_id?: string | null; email: string | null; kind: string;
      certificate_eligible: boolean; registration_status: string; registered_at: string | null; attendance_status: string; attendance_default: boolean }>;
    page?: number; pages?: number;
    documents?: Array<{ id: number; filename: string; category: string; uploaded_at: string | null;
      unavailable: boolean; download_url: string | null }>;
    announcements?: Array<{ id: number; kind: string; message: string; created_at: string | null }>;
    upload_url?: string | null; announcement_url?: string | null;
    announcement_types?: Record<string, string>; max_upload_bytes?: number;
    results?: Array<{ reference: string; version: number; status: string; category: string;
      conducted: boolean; participated: boolean; beneficiary_encounters: number | null; category_codes: string[]; url: string }>;
    attendance_summary?: { registered: number; external: number; present: number };
    documents_locked?: boolean;
    attendance_gaps?: number; evidence_gaps?: string[];
    roster?: Array<{ id: number; name: string; kind: string; registration_status: string;
      attendance_status: string; attendance_default: boolean }>;
    evidence_decisions?: Array<{ kind: string; status: string; reason: string | null; can_reuse_proposal?: boolean; proposal_key?: string; can_verify: boolean;
      document: { milestone_id?: number; filename?: string; download_url?: string;
        verified_at?: string | null; replaces_milestone_id?: number; correction_requested_at?: string | null;
        correction_reason?: string | null } | null;
      decision_url?: string; verify_url?: string; correction_request_url?: string;
      draft_option?: QuarterlyDraftOption | null }>;
    details?: { location: string | null; department: string | null; campus: string | null;
      reference: string | null; approval_reference: string | null };
  } };
type Option = { id: number; label: string; expired?: boolean; draft_activity_id?: number | null; draft_year?: number | null };
type RecurringTemplate = {
  title: string; date: string; location: string; category: string | null;
  slots: number | null; participant_type: string | null; sdg_ids: number[]; agency_id: number | null;
};

function frequent<T extends string | number>(items: T[]) {
  const counts = new Map<T, number>();
  for (const item of items) counts.set(item, (counts.get(item) || 0) + 1);
  return [...counts.keys()].sort((a, b) => counts.get(b)! - counts.get(a)!);
}

type Compose = {
  pristine: boolean;
  templates: RecurringTemplate[];
  recovery_key: string; posting_snapshot: string;
  proposal_id: number; proposal_reference: string; proposal_version: number; proposal_title: string;
  document: { name: string; file_url: string | null; download_url: string } | null;
  unit: string; action: string; categories: string[]; max_slots: number; departments: string[];
  approval_reference?: string | null; approval_authority?: string | null; approval_date?: string | null;
  suggestions?: Record<string, string[]>;
  values: Record<string, string[]>; approved_values: Record<string, string[]>;
  partnership: { partnership_status?: string; agency_id?: string; additional_agency_ids?: string[] };
  capture_checks: string[]; cover: string | null;
  sdgs: Option[]; skills: Option[]; goals: Option[]; agencies: Option[];
  agreements: Array<Option & { agency_id: number }>;
};
type Payload = { batch: number; offset: number; categories: string[]; schedule_transition_ms: number | null; scheduleDeadline?: number;
  year: number; tab: string; campus_id: number | null;
  campus_name?: string | null;
  campuses: Array<{ id: number; name: string }>; items: Item[]; total: number; truncated: boolean;
  selected: Selected | null; calendar_url: string | null;
  start: { proposals: Option[]; saved_ids: number[]; saved_drafts_url: string;
    form: Compose | null } | null };
type Failure = { message: string; signIn?: string };
const root = document.getElementById('activities-root');

function activityState(item: Item) {
  const ready = item.readiness;
  if (ready?.cancelled || item.status === 'cancelled') return 'Cancelled';
  if (item.status === 'draft') return ready?.proposal ? 'Approved · Unpublished' : 'Unpublished';
  if (ready?.schedule === 'unknown') return 'Incomplete schedule';
  if (ready?.ready) return ready.attendance_open ? 'Ready to draft' : 'Report ready';
  if (ready?.ended) return 'Ended · Incomplete';
  return ready?.schedule === 'ongoing' ? 'Published · Ongoing' : 'Published';
}

function listPage(pages: number) {
  const page = Number(new URL(location.href).searchParams.get('page'));
  return Number.isInteger(page) ? Math.min(Math.max(1, page), pages) : 1;
}

function useActivitySearch(q: string) {
  const [searchInput, setSearchInput] = useState(q);
  const [debouncedSearch, setDebouncedSearch] = useState(q);
  useEffect(() => { setSearchInput(q); setDebouncedSearch(q); }, [q]);
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSearch(searchInput), 300);
    return () => clearTimeout(timer);
  }, [searchInput]);
  function search(value: string) {
    setSearchInput(value);
    const next = new URL(location.href);
    value ? next.searchParams.set('q', value) : next.searchParams.delete('q');
    next.searchParams.delete('page');
    history.replaceState(history.state, '', next);
  }
  return { searchInput, search, debouncedSearch };
}

function ActivityBatches({ payload }: { payload: Payload }) {
  if (!payload.truncated) return null;
  const end = payload.offset + payload.items.length;
  function url(batch: number) {
    const next = new URL(location.href);
    for (const key of ['page', 'detail_page', 'detail', 'record', 'evidence']) next.searchParams.delete(key);
    clearRosterFilters(next);
    next.searchParams.set('batch', String(batch));
    next.searchParams.set('view', 'react');
    return next.toString();
  }
  return <nav className="activities-detail-pager ac-list-pager" aria-label="Activity date ranges">
    {payload.batch > 1 && <a href={url(payload.batch - 1)}>Newer activities</a>}
    <span>Records {payload.offset + 1}–{end} of {payload.total}. Search and counts cover this range.</span>
    {end < payload.total && <a href={url(payload.batch + 1)}>Older activities</a>}
  </nav>;
}

function DirectorActivitiesBoard({ payload, filters, apply, tabUrl, openRecord, recordUrl, detailUrl, listUrl }: {
  payload: Payload; filters: ReturnType<typeof stateFromUrl>;
  apply: (event: React.FormEvent<HTMLFormElement>) => void;
  tabUrl: (tab: string) => string;
  openRecord: (id: number) => void;
  recordUrl: (id: number, detail?: string) => string;
  detailUrl: (detail: string, page?: number) => string;
  listUrl: (page: number) => string;
}) {
  const items = payload.items || [];
  const detailPanel = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const heading = detailPanel.current?.querySelector<HTMLElement>('.av-head h2');
    if (!heading) return;
    heading.tabIndex = -1;
    heading.focus({ preventScroll: true });
    heading.scrollIntoView({ block: 'center', behavior: 'instant' });
  }, [payload.selected?.id, payload.selected?.detail]);
  const { searchInput, search, debouncedSearch } = useActivitySearch(filters.q);
  const query = debouncedSearch.trim().toLowerCase();
  const filteredItems = query ? items.filter(item =>
    item.title.toLowerCase().includes(query) ||
    (item.campus || '').toLowerCase().includes(query) ||
    (item.category || '').toLowerCase().includes(query) ||
    (item.department || '').toLowerCase().includes(query) ||
    (item.status || '').toLowerCase().includes(query)) : items;
  const pages = Math.max(1, Math.ceil(filteredItems.length / LIST_PAGE_SIZE));
  const page = listPage(pages);
  const visible = filteredItems.slice((page - 1) * LIST_PAGE_SIZE, page * LIST_PAGE_SIZE);
  const categories = Array.from(new Set([...payload.categories, filters.category].filter(Boolean)));
  const states = [['all', 'All schedule states'], ['upcoming', 'Upcoming'], ['ongoing', 'Ongoing'],
    ['past', 'Ended'], ['cancelled', 'Cancelled']];
  const role = root?.dataset.role || 'director';
  return <div className="ac-board">
    <header className="ac-head">
      <div><p className="ac-eyebrow">
        <span>{payload.campus_id ? (payload.campuses.find(c => c.id === payload.campus_id)?.name || 'Campus') : 'University-Wide'} · {filters.year} annual cycle</span></p>
        <h1>Activities</h1><p>What is scheduled, what has ended, and what needs completion.</p></div>
      <div className="ac-header-actions">
        <nav className="ac-view" aria-label="Activity views">
          <a href={tabUrl('all')} aria-current="page">List</a>
          {payload.calendar_url && <a href={payload.calendar_url}>Calendar</a>}
        </nav>
        <span className="ac-badge">Authorized read-only records</span>
      </div>
    </header>
    <form key={JSON.stringify([filters.year, filters.tab, filters.campus, filters.category])}
      className="ac-filters" onSubmit={apply} aria-label="Activity filters">
      <label>Year<input type="number" name="year" min="2000" max="9999" required defaultValue={filters.year} /></label>
      <label>Campus<select name="campus" defaultValue={filters.campus}>
        <option value="">All campuses</option>
        {payload.campuses.map(campus => <option key={campus.id} value={campus.id}>{campus.name}</option>)}
      </select></label>
      <label>Schedule state<select name="tab" defaultValue={filters.tab}>
        {states.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></label>
      <label>Category<select name="category" defaultValue={filters.category}><option value="">All categories</option>
        {categories.map(category => <option key={category} value={category}>{category}</option>)}
      </select></label>
      <button className="ac-button" type="submit">Apply filters</button>
      <span className="ac-hint">{role === 'director' || role === 'admin' ? 'Director view excludes unpublished drafts.' : 'Campus view shows authorized records only.'}</span>
    </form>
    <div className="ac-live-search">
      <input type="search" aria-label="Search activities" placeholder="Search activities (live)…"
        value={searchInput} onChange={event => search(event.target.value)} />
      {searchInput && <button type="button" className="ac-button ac-button--quiet" onClick={() => search('')}>Clear</button>}
      {query && <span className="ac-hint" role="status">{filteredItems.length} match{filteredItems.length === 1 ? '' : 'es'}</span>}
    </div>
    <div className="ac-table-wrap" tabIndex={0} role="region" aria-label="Activity records">
      <table><thead><tr><th scope="col">Activity title</th><th scope="col">Unit</th><th scope="col">Schedule range</th>
        <th scope="col">Workflow state</th><th scope="col">Evidence</th><th scope="col">Next action</th></tr></thead>
        <tbody>{visible.length ? visible.map(item => <tr key={item.id} onClick={event => {
          if (!(event.target as HTMLElement).closest('a,button,input,select,textarea')) openRecord(item.id);
        }}>
          <th scope="row"><span className="ac-row-title">{item.title}</span>
            <span className="ac-row-meta">{item.campus || 'Campus not recorded'} · {item.department || item.category || 'Unit not recorded'}</span></th>
          <td>{item.department || item.category || 'Not recorded'}</td>
          <td>{item.date ? `${formatDate(item.date)}${item.end_date ? `–${formatDate(item.end_date)}` : ''}` : 'Not recorded'}</td>
          <td><span className={`ac-badge ac-badge--${item.status.toLowerCase().replace(/[^a-z]/g, '-')}`}>{activityState(item)}</span></td>
          <td><a className="ac-action" href={recordUrl(item.id, "documents")}>Documents</a></td>
          <td><a className="ac-action" data-activity={item.id} href={recordUrl(item.id)}>Open record</a></td>
        </tr>) : <tr><td colSpan={6}>No activities match these filters.</td></tr>}</tbody>
      </table>
    </div>
    <ActivityBatches payload={payload} />
    <ActivityListPager page={page} pages={pages} total={filteredItems.length} url={listUrl} />
    {payload.selected ? <div className="ac-inline-detail" ref={detailPanel}>
      <ActivityDetailScreen key={payload.selected.id + '-' + filters.detail} selected={payload.selected} detail={filters.detail}
        csrf={root?.dataset.csrfToken || ''} role={root?.dataset.role || 'director'}
        detailUrl={detailUrl} backUrl={tabUrl(filters.tab)} page={Number(filters.detailPage)} />
    </div> : <div className="ac-detail-placeholder" role="status">
      <span className="ac-placeholder-icon" aria-hidden="true">calendar_month</span>
      <h2>Select an activity to open its record</h2>
      <p>Details, participants, documents and results open in place without leaving the schedule.</p>
    </div>}
  </div>;
}

function clearRosterFilters(url: URL) {
  for (const key of ['roster', 'roster_q', 'volunteer_search', 'attendance_status', 'registration_status']) {
    url.searchParams.delete(key);
  }
}

function stateFromUrl(href: string = location.href) {
  const params = new URL(href).searchParams;
  const requestedTab = params.get('tab') || 'all';
  const detailTab = ['details', 'participants', 'attendance', 'documents', 'results'].includes(requestedTab);
  const year = params.get('year') || '';
  const coordinator = root?.dataset.role === 'coordinator';
  const queue = coordinator && requestedTab === 'cancelled' ? 'cancelled' : params.get('queue') || 'all';
  const detail = params.get('detail') || (detailTab ? requestedTab : 'summary');
  return { year: /^[2-9][0-9]{3}$/.test(year) ? year : new Intl.DateTimeFormat('en-US', {year: 'numeric', timeZone: 'Asia/Manila'}).format(new Date()),
    tab: coordinator && queue === 'cancelled' ? 'all' : ['upcoming', 'ongoing', 'past', 'cancelled'].includes(requestedTab) ? requestedTab : 'all', campus: params.get('campus') || '', category: params.get('category') || '',
    record: params.get('record') || '',
    q: params.get('q') || '', queue: ['needs-action', 'report-ready', 'cancelled'].includes(queue) ? queue : 'all',
    detail: ['participants', 'attendance', 'documents', 'results'].includes(detail) ? detail : 'summary',
    detailPage: params.get('detail_page') || '1', page: params.get('page') || '1', compose: params.get('compose') || '',
    preview: params.get('preview') === '1', roster: params.get('roster') || 'psu' };
}

function CoordinatorActivitiesBoard({ payload, filters, apply, tabUrl, recordUrl, detailUrl, onPrepare, listUrl }: {
  payload: Payload; filters: ReturnType<typeof stateFromUrl>;
  apply: (event: React.FormEvent<HTMLFormElement>) => void;
  tabUrl: (tab: string) => string;
  recordUrl: (id: number, detail?: string, year?: string) => string;
  openRecord: (id: number) => void;
  detailUrl: (detail: string, page?: number) => string;
  onPrepare: (id: number) => void;
  listUrl: (page: number) => string;
}) {
  const items = payload.items || [];
  const { searchInput, search, debouncedSearch } = useActivitySearch(filters.q);
  const [proposalId, setProposalId] = useState(String(payload.start?.saved_ids[0] || payload.start?.proposals[0]?.id || ''));
  const listScroll = useRef(0);
  const detailPanel = useRef<HTMLDivElement>(null);
  useEffect(() => { setProposalId(String(payload.start?.saved_ids[0] || payload.start?.proposals[0]?.id || '')); }, [payload.year]);
  useEffect(() => { if (!filters.record) window.scrollTo({ top: listScroll.current, behavior: 'instant' }); }, [filters.record]);
  useEffect(() => {
    if (payload.start?.form) {
      const title = document.querySelector<HTMLElement>('.ac-compose-record h1');
      title?.focus({preventScroll: true});
      window.scrollTo({top: 0, behavior: 'instant'});
      return;
    }
    if (!filters.record || payload.selected?.detail !== filters.detail) return;
    const heading = detailPanel.current?.querySelector<HTMLElement>('.av-head h2');
    if (heading) { heading.tabIndex = -1; heading.focus({ preventScroll: true }); heading.scrollIntoView({ block: 'start', behavior: 'instant' }); }
  }, [payload.selected?.id, payload.selected?.detail, payload.start?.form?.proposal_id]);
  const query = debouncedSearch.trim().toLowerCase();
  const matches = items.filter(item => (!filters.category || item.category === filters.category)
    && (!query || [item.title, item.readiness?.reference, item.readiness?.unit, item.department, item.status]
      .some(value => value?.toLowerCase().includes(query))));
  function inQueue(queue: string) {
    return matches.filter(({ readiness }) => {
      if (queue === 'cancelled') return readiness?.cancelled;
      if (filters.tab !== 'all' && readiness?.schedule !== filters.tab) return false;
      if (queue === 'needs-action') return readiness?.needs_action;
      if (queue === 'report-ready') return readiness?.ready;
      return true;
    });
  }
  const filteredItems = inQueue(filters.queue);
  const pages = Math.max(1, Math.ceil(filteredItems.length / COORDINATOR_PAGE_SIZE));
  const page = listPage(pages);
  const visible = filteredItems.slice((page - 1) * COORDINATOR_PAGE_SIZE, page * COORDINATOR_PAGE_SIZE);
  const currentIndex = filteredItems.findIndex(item => item.id === payload.selected?.id);
  const pending = (item: Item) => item.id !== payload.selected?.id && item.readiness?.needs_action &&
    !item.readiness.cancelled && !item.readiness.ready;
  const nextActivity = payload.selected?.readiness?.ready && searchInput === debouncedSearch
    ? filteredItems.slice(currentIndex + 1).find(pending) || filteredItems.find(pending) : undefined;
  const categories = Array.from(new Set([...payload.categories, filters.category].filter(Boolean)));
  const schedule = [['all', 'All schedules'], ['upcoming', 'Upcoming'], ['ongoing', 'Ongoing'], ['past', 'Ended']];
  const start = payload.start;
  const chosen = start?.proposals.find(row => String(row.id) === proposalId);
  const draftActivityId = chosen?.draft_activity_id;
  const resumableProposal = start?.saved_ids.includes(Number(proposalId));
  const queueTabs = [['all', 'All activities'], ['needs-action', 'Needs action'],
    ['report-ready', 'Report ready'], ['cancelled', 'Cancelled']];
  function queueUrl(queue: string) {
    const next = new URL(tabUrl(queue === 'cancelled' ? 'all' : filters.tab));
    next.searchParams.delete('page');
    next.searchParams.set('queue', queue);
    return next.toString();
  }
  function clearUrl() {
    const next = new URL(tabUrl('all')); ['page', 'queue', 'q', 'category', 'batch'].forEach(key => next.searchParams.delete(key)); return next.toString();
  }
  if (start?.form) return <div className="ac-board ac-refined">
    <ActivityComposer key={`${start.form.proposal_id}:${start.form.proposal_version}`} data={start.form} csrf={root?.dataset.csrfToken || ''}
      backUrl={tabUrl(filters.tab)} />
  </div>;
  return <div className="ac-board ac-refined" onClickCapture={event => {
    if (!filters.record && (event.target as Element).closest('a[href*="record="]')) listScroll.current = window.scrollY;
  }}>
    <header className="ac-head">
      <div><p className="ac-eyebrow"><span>{payload.campus_name || 'Campus'} · {filters.year} annual cycle</span></p>
        <h1>Activities</h1><p>What is scheduled, what has ended, and what needs your action.</p></div>
      <div className="ac-header-actions">
        <div className="ac-view-row">
          <nav className="ac-view" aria-label="Activity views">
            <a href={tabUrl('all')} aria-current="page">List</a>
            {payload.calendar_url && <a href={payload.calendar_url}>Calendar</a>}
          </nav>
          {start?.proposals?.length ? <form className="ac-prepare" onSubmit={event => {
            event.preventDefault();
            const id = Number(new FormData(event.currentTarget).get('compose'));
            if (draftActivityId) location.assign(recordUrl(draftActivityId, undefined, String(chosen?.draft_year ?? filters.year))); else if (id) onPrepare(id);
          }}>
          <label htmlFor="activity-proposal">Confirmed proposal
            <select id="activity-proposal" name="compose" required value={proposalId} onChange={event => setProposalId(event.target.value)}>
              {start.proposals.map(row => <option key={row.id} value={row.id}>{row.label}</option>)}
            </select></label>
            <button className="ac-button" type="submit">{draftActivityId ? 'Open unpublished activity' : resumableProposal ? 'Continue editing' : 'Prepare Activity'}</button>
          </form> : <div className="ac-proposal-empty"><span>Confirmed proposal</span><p className="ac-hint">No confirmed proposals available for the selected annual cycle.</p></div>}
          {start && start.saved_ids.length > 0 && <a className="ac-action" href={start.saved_drafts_url}>Open saved drafts</a>}
        </div>
      </div>
    </header>
    <AttendanceReminders items={items} recordUrl={recordUrl} />
    <nav className="ac-queue-tabs" aria-label="Activity queues">{queueTabs.map(([key, label]) =>
      <a key={key} href={queueUrl(key)} aria-current={filters.queue === key ? 'page' : undefined}>{label} <span>{inQueue(key).length}</span></a>)}</nav>
    <form key={`${filters.year}-${filters.tab}-${filters.category}`} className="ac-filters" onSubmit={apply} aria-label="Activity filters">
      <label>Year<input type="number" name="year" min="2000" max="9999" required defaultValue={filters.year} /></label>
      <label>Schedule<select name="tab" defaultValue={filters.tab}>
        {schedule.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
      </select></label>
      <label>Category<select name="category" defaultValue={filters.category}>
        <option value="">All categories</option>{categories.map(category => <option key={category} value={category}>{category}</option>)}
      </select></label>
      <button className="ac-button" type="submit">Apply</button><span className="ac-match-count" role="status">{filteredItems.length} matching activities</span>
    </form>
    <div className="ac-live-search">
      <label htmlFor="ac-search">Search title, activity reference, or implementing unit</label>
      <input id="ac-search" type="search" placeholder="Search title, activity reference, or implementing unit…" autoComplete="off"
        value={searchInput} onChange={event => search(event.target.value)} />
      <button type="button" className="ac-button ac-button--quiet" onClick={() => search('')}>Clear search</button>
    </div>
    <div className={`ac-table-wrap${!visible.length ? ' ac-table-wrap--empty' : ''}`} tabIndex={0} role="region" aria-label="Activity records">
      <table>{visible.length > 0 && <thead><tr><th scope="col">Activity title and reference</th><th scope="col">Implementing unit</th>
        <th scope="col">Schedule range</th><th scope="col">Status &amp; blocker</th><th scope="col">Next action</th></tr></thead>}
        <tbody>{visible.length ? visible.map(item => {
          const summary = item.summary || { registered: 0, present: 0, uploaded: 0, gaps: 0, stage: item.status, next_action: 'Edit details' };
          const ready = item.readiness;
          const state = activityState(item);
          return <tr key={item.id} className={filters.record === String(item.id) ? 'ac-selected' : undefined}>
            <th scope="row"><a data-activity={item.id} href={recordUrl(item.id, ready?.needs_action ? ready.section : undefined)} aria-current={filters.record === String(item.id) ? 'true' : undefined}><span className="ac-row-title">{item.title}</span>
              <span className="ac-row-meta">{ready?.reference || `Activity #${item.id}`} · {ready?.cancelled ? 'Cancelled' : !ready?.published ? 'Draft' : ready.schedule === 'past' ? 'Ended' : ready.schedule === 'ongoing' ? 'Ongoing' : ready.schedule === 'upcoming' ? 'Upcoming' : 'Check schedule'}</span></a>
              {ready?.published && !ready.cancelled && <div className="ac-record-links">
                {ready.section !== 'participants' && <a href={recordUrl(item.id, 'participants')} aria-label={`Participants for ${item.title}`}>Participants</a>}
                {ready.section !== 'documents' && <a href={recordUrl(item.id, 'documents')} aria-label={`Documents for ${item.title}`}>Documents</a>}
              </div>}
            </th>
            <td>{ready?.unit || item.department || 'Not recorded'}</td>
            <td>{item.date ? `${formatDate(item.date)}${item.end_date && formatDate(item.end_date) !== formatDate(item.date) ? ` – ${formatDate(item.end_date)}` : ''}` : 'Not recorded'}</td>
            <td><span className={`ac-badge ${ready?.ready ? 'ac-ready' : ready?.cancelled ? 'ac-cancelled' : item.status === 'draft' ? 'ac-unpublished' : 'ac-warning'}`}>{state}</span><p className="ac-blocker">{ready?.blocker}</p></td>
            <td><a className={`ac-action ${ready?.needs_action ? 'ac-primary-link' : ''}`} href={ready?.report_url || recordUrl(item.id, ready?.section)}>{item.status === 'draft' ? 'Review activity before posting' : ready?.report_url ? ready.report_label : ready?.ready ? 'View readiness' : ready?.cancelled ? 'View cancellation' : ready?.action || summary.next_action}</a></td>
          </tr>;
        }) : <tr><td colSpan={5}><div className="ac-empty"><svg width="32" height="32" viewBox="0 0 32 32" fill="none" aria-hidden="true"><rect x="6" y="7" width="20" height="21" rx="2" stroke="currentColor" strokeWidth="1.5"/><path d="M6 13h20M11 4v6M21 4v6M13 18l6 6m0-6-6 6" stroke="currentColor" strokeWidth="1.5"/></svg><h2>{items.length ? 'No matching activities' : `No activities for the ${filters.year} annual cycle`}</h2>
          <p>{items.length ? 'Adjust the schedule, category, queue, or search.' : 'Activities appear after preparing a confirmed proposal.'}</p>
          {items.length ? <a className="ac-button ac-button--quiet" aria-label="Clear filters and search" href={clearUrl()}>Clear filters</a> : <a className="ac-button" href={`/workspaces/annual?tab=call&year=${filters.year}`}>View campus call</a>}</div></td></tr>}</tbody>
      </table>
    </div>
    <div className="ac-table-foot"><span>{visible.length} of {filteredItems.length} activities · {payload.campus_name || 'Assigned'} campus</span>
      <span>Attendance records physical presence; impact is recorded separately.</span></div>
    <ActivityBatches payload={payload} />
    <ActivityListPager page={page} pages={pages} total={filteredItems.length} url={listUrl} pageSize={COORDINATOR_PAGE_SIZE} />
    {payload.selected ? <div className="ac-inline-detail" ref={detailPanel}>
      <ActivityDetailScreen key={payload.selected.id} selected={payload.selected} detail={filters.detail}
        csrf={root?.dataset.csrfToken || ''} role={root?.dataset.role || 'coordinator'}
        nextActivity={nextActivity && { title: nextActivity.title, href: recordUrl(nextActivity.id, nextActivity.readiness?.section) }}
        detailUrl={detailUrl} backUrl={tabUrl(filters.tab)} page={Number(filters.detailPage)} />
    </div> : filteredItems.length > 0 && <div className="ac-detail-placeholder" role="status">
      <span className="ac-placeholder-icon" aria-hidden="true">calendar_month</span>
      <h2>Select an activity to open its record</h2>
      <p>Details, participants, documents and results open in place without leaving the schedule.</p>
    </div>}
  </div>;
}

function ActivitiesApp() {
  const [filters, setFilters] = useState<ReturnType<typeof stateFromUrl>>(stateFromUrl);
  const previousRecord = useRef<number | undefined>(undefined);
  const [searchInput, setSearchInput] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  useEffect(() => {
    const timer = setTimeout(() => setDebouncedSearch(searchInput), 300);
    return () => clearTimeout(timer);
  }, [searchInput]);
  const [searchPage, setSearchPage] = useState(1);
  useEffect(() => { setSearchPage(1); }, [debouncedSearch]);
  const [payload, setPayload] = useState<Payload | null>(null);
  useEffect(() => {
    const previous = previousRecord.current;
    previousRecord.current = payload?.selected?.id;
    if (!previous || payload?.selected || filters.record || payload?.start?.form) return;
    const link = root?.querySelector<HTMLAnchorElement>(`.ac-table-wrap a[data-activity="${previous}"]`);
    link?.focus();
  }, [payload]);
  const [failure, setFailure] = useState<Failure | null>(null);
  const [busy, setBusy] = useState(true);
  const [navigation, setNavigation] = useState(0);
  useEffect(() => {
    const onPop = () => { setFilters(stateFromUrl()); setNavigation(value => value + 1); };
    window.addEventListener('popstate', onPop);
    return () => window.removeEventListener('popstate', onPop);
  }, []);

  const apply = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const next = new URL(location.href);
    clearRosterFilters(next);
    next.searchParams.delete('batch');
    next.searchParams.set('year', String(values.get('year') || filters.year));
    const tab = values.get('tab');
    if (tab !== null) next.searchParams.set('tab', String(tab));
    if (filters.queue === 'cancelled' && root?.dataset.role === 'coordinator') {
      if (tab === 'all') next.searchParams.set('queue', 'cancelled');
      else next.searchParams.delete('queue');
    }
    const campus = values.get('campus');
    if (campus !== null) campus ? next.searchParams.set('campus', String(campus)) : next.searchParams.delete('campus');
    const category = values.get('category');
    if (category !== null) category ? next.searchParams.set('category', String(category)) : next.searchParams.delete('category');
    next.searchParams.delete('record'); next.searchParams.delete('detail'); next.searchParams.delete('detail_page');
    next.searchParams.delete('evidence');
    next.searchParams.delete('page');
    next.searchParams.set('view', 'react');
    go(next.toString());
  };
  const go = useCallback((raw: string) => {
    const url = new URL(raw, location.href);
    const navigate = () => {
      history.pushState(null, '', url.toString());
      setFilters(stateFromUrl(url.toString())); setNavigation(value => value + 1);
    };
    if (window.dispatchEvent(new CustomEvent('activity:navigate', { cancelable: true, detail: navigate }))) navigate();
  }, []);

  useEffect(() => {
    if (!root?.dataset.apiUrl) return;
    const controller = new AbortController();
    setBusy(true);
    setFailure(null);
    const api = new URL(root.dataset.apiUrl, location.origin);
    const page = new URL(location.href);
    for (const key of ['year', 'batch', 'tab', 'campus', 'category', 'record', 'detail', 'detail_page', 'compose', 'revision', 'roster',
      'roster_q', 'attendance_status', 'registration_status']) {
      const value = page.searchParams.get(key);
      if (value !== null) api.searchParams.set(key, value);
    }
    api.searchParams.set('year', filters.year);
    api.searchParams.set('tab', filters.tab);
    api.searchParams.set('detail', filters.detail);
    if (root.dataset.role !== 'coordinator' || !['attendance', 'participants'].includes(filters.detail)) {
      clearRosterFilters(api);
    }
    if (root.dataset.role === 'coordinator') { api.searchParams.set('tab', 'all'); api.searchParams.delete('category'); }
    if (root.dataset.role === 'coordinator' && api.searchParams.get('detail') === 'attendance') {
      api.searchParams.set('roster_view', 'interactive');
      api.searchParams.set('roster', 'all');
    }
    let sessionExpired = false;
    fetch(api, { credentials: 'same-origin', signal: controller.signal, headers: { Accept: 'application/json' } })
      .then(async response => {
        sessionExpired = response.status === 401;
        if (!response.ok) throw new Error(sessionExpired ? 'Your session has expired. Sign in again.' : 'The activity record could not be loaded. Try again.');
        return response.json() as Promise<Payload>;
      })
      .then(data => {
        if (controller.signal.aborted) return;
        const received = Date.now();
        if (data.schedule_transition_ms != null) data.scheduleDeadline = received + data.schedule_transition_ms;
        for (const item of [...data.items, data.selected]) {
          const ready = item?.readiness;
          if (ready?.attendance_transition_ms != null) ready.deadline = received + ready.attendance_transition_ms;
        }
        setPayload(data); setBusy(false);
      })
      .catch(error => {
        if (controller.signal.aborted) return;
        setFailure({ message: error.message, signIn: sessionExpired ? root?.dataset.sessionUrl : undefined });
        setBusy(false);
      });
    return () => controller.abort();
  }, [navigation]);

  useEffect(() => {
    if (!payload || payload.start?.form || failure || busy) return;
    const records = payload.selected ? [...payload.items, payload.selected] : payload.items;
    const attendance = records.map(row => row.readiness?.deadline ?? Infinity);
    const next = Math.min(payload.scheduleDeadline ?? Infinity, ...attendance);
    if (!Number.isFinite(next)) return;
    let timer: number;
    function check() {
      window.clearTimeout(timer);
      const delay = next - Date.now();
      if (delay > 0) timer = window.setTimeout(check, Math.min(delay, 86400000));
      else if (document.querySelector('.ac-refined form[data-inline-dirty="true"], .ac-refined form[aria-busy="true"]')) {
        timer = window.setTimeout(check, 5000);
      } else {
        document.removeEventListener('visibilitychange', check);
        setNavigation(value => value + 1);
      }
    }
    document.addEventListener('visibilitychange', check);
    check();
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('visibilitychange', check);
    };
  }, [payload, failure, busy]);

  function tabUrl(tab: string) {
    const next = new URL(location.href);
    clearRosterFilters(next);
    next.searchParams.delete('compose');
    next.searchParams.delete('revision');
    next.searchParams.set('tab', tab);
    next.searchParams.set('view', 'react');
    next.searchParams.delete('record');
    next.searchParams.delete('detail');
    next.searchParams.delete('detail_page');
    next.searchParams.delete('evidence');
    if (!filters.record || tab !== filters.tab) next.searchParams.delete('page');
    return next.toString();
  }

  function listUrl(page: number) {
    const next = new URL(location.href);
    if (page > 1) next.searchParams.set('page', String(page)); else next.searchParams.delete('page');
    next.searchParams.set('view', 'react');
    return next.toString();
  }

  function detailUrl(detail: string, page = 1) {
    const next = new URL(location.href);
    if (detail !== filters.detail) clearRosterFilters(next);
    next.searchParams.set('detail', detail);
    next.searchParams.set('detail_page', String(page));
    next.searchParams.set('view', 'react');
    return next.toString();
  }

  function recordUrl(id: number, detail?: string, year = filters.year) {
    const next = new URL(location.href);
    clearRosterFilters(next);
    next.searchParams.set('year', year);
    next.searchParams.set('tab', filters.tab);
    if (root?.dataset.role === 'coordinator') next.searchParams.set('queue', filters.queue);
    next.searchParams.set('record', String(id));
    next.searchParams.set('view', 'react');
    next.searchParams.delete('compose');
    next.searchParams.delete('revision');
    next.searchParams.delete('detail');
    next.searchParams.delete('detail_page');
    next.searchParams.delete('evidence');
    if (detail) next.searchParams.set('detail', detail);
    return next.toString();
  }

  function composeUrl(id: number) {
    const next = new URL(location.href);
    clearRosterFilters(next);
    next.searchParams.set('year', filters.year);
    next.searchParams.delete('revision');
    next.searchParams.set('compose', String(id));
    next.searchParams.set('view', 'react');
    next.searchParams.delete('record');
    next.searchParams.delete('detail');
    next.searchParams.delete('detail_page');
    next.searchParams.delete('evidence');
    return next.toString();
  }

  const openRecord = (id: number, detail?: string) => go(recordUrl(id, detail));

  useEffect(() => {
    if (!root) return;
    function onClick(event: MouseEvent) {
      const anchor = (event.target as HTMLElement).closest('a');
      if (!anchor) return;
      if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (anchor.target && anchor.target !== '_self') return;
      if (anchor.hasAttribute('download')) return;
      const url = new URL(anchor.href, location.href);
      if (url.origin !== location.origin || url.pathname !== location.pathname) return;
      if (url.searchParams.get('view') !== 'react') return;
      event.preventDefault();
      go(url.pathname + url.search + url.hash);
    }
    root.addEventListener('click', onClick);
    return () => root.removeEventListener('click', onClick);
  }, [go]);

  if (failure) return <section className="activities-error" role="alert"><h1>Activities unavailable</h1><p>{failure.message}</p>
    {failure.signIn && <a className="activities-button" href={failure.signIn}>Sign in again</a>}
    <button className="activities-button activities-button--quiet" onClick={() => setNavigation(value => value + 1)}>Try again</button>
    <a className="activities-button activities-button--quiet" href={location.pathname}>Reset activity filters</a></section>;

  const role = root?.dataset.role || '';
  const tabs = [['all', 'All activities'], ['upcoming', 'Upcoming'], ['ongoing', 'Ongoing'], ['past', 'Past'], ['cancelled', 'Cancelled']];
  const selected = payload?.selected;
  if (!payload && busy) return <div className="activities-page" role="status" aria-live="polite">Loading activity details…</div>;
  const workflow = selected?.workflow;
  const steps = ['Preparation', 'Scheduled', 'Delivery', 'Reporting'];
  const currentStep = workflow?.stage.startsWith('Report') || workflow?.stage === 'Ready for Reporting'
    ? 'Reporting' : workflow?.stage;
  const nextAction = workflow && ({
    Preparation: 'Review the saved activity and its linked approval.',
    Scheduled: 'Review the schedule and open the activity record for registration details.',
    Delivery: role === 'coordinator' ? 'Open the activity record to manage attendance.' : 'Open the activity record to review delivery.',
    'Reporting Requirements': 'Review the remaining reporting requirements below.',
    'Ready for Reporting': 'Attendance and evidence are complete for reporting.',
    Cancelled: 'Open the activity record to review the cancellation.',
  } as Record<string, string>)[workflow.stage];
  if (payload) {
    if (role === 'director' || role === 'admin') {
      return <div className="activities-page" aria-busy={busy}>
        <DirectorActivitiesBoard payload={payload} filters={filters} apply={apply} tabUrl={tabUrl}
          openRecord={openRecord} recordUrl={recordUrl} detailUrl={detailUrl} listUrl={listUrl} />
      </div>;
    }
    if (role === 'coordinator') {
      return <div className="activities-page" aria-busy={busy}>
      <ActivityNavigationGuard record={`${filters.record}-${filters.detail}`} />
      <CoordinatorActivitiesBoard payload={payload} filters={filters} apply={apply} tabUrl={tabUrl}
        recordUrl={recordUrl} openRecord={openRecord} detailUrl={detailUrl} listUrl={listUrl}
        onPrepare={id => go(composeUrl(id))} />
      </div>;
    }
  }
  const listItems = payload?.items || [];
  const searchQuery = debouncedSearch.trim().toLowerCase();
  const filteredListItems = searchQuery ? listItems.filter(item =>
    item.title.toLowerCase().includes(searchQuery) ||
    (item.campus || '').toLowerCase().includes(searchQuery) ||
    (item.category || '').toLowerCase().includes(searchQuery) ||
    (item.department || '').toLowerCase().includes(searchQuery) ||
    (item.status || '').toLowerCase().includes(searchQuery)) : listItems;
  const listPages = Math.max(1, Math.ceil(filteredListItems.length / LIST_PAGE_SIZE));
  const listPage = searchQuery ? Math.min(Math.max(1, searchPage), listPages)
    : Math.min(Math.max(1, Number(filters.page) || 1), listPages);
  const visibleItems = filteredListItems.slice((listPage - 1) * LIST_PAGE_SIZE, listPage * LIST_PAGE_SIZE);
  return <div className="activities-page" aria-busy={busy}>
    <p className="activities-live" role="status" aria-live="polite">{busy ? 'Loading activities…' : `${payload?.items.length || 0} of ${payload?.total || 0} activities for ${filters.year}.`}</p>
    <header className="activities-header"><div><p className="activities-kicker">{role === 'coordinator' ? 'Campus workspace' : 'University workspace'} · {filters.year}</p>
      <h1>Activities</h1><p>Review preparation, delivery, attendance, and evidence for campus activities.</p></div>
      <form className="activities-filters" onSubmit={apply} aria-label="Activity filters">
        <label>Calendar year<input name="year" type="number" min="2000" max="9999" defaultValue={filters.year} /></label>
        {(role === 'director' || role === 'admin') && <label>Campus<select name="campus" defaultValue={filters.campus}>
          <option value="">All campuses</option>{payload?.campuses.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}</select></label>}
        <button className="activities-button">Apply filters</button>
      </form>
    </header>
    <nav className="activities-tabs" aria-label="Activity Sections">
      {tabs.map(([key, label]) => <a key={key} href={tabUrl(key)} aria-current={filters.tab === key ? 'page' : undefined}>{label}</a>)}
      {payload?.calendar_url && <a className="activities-calendar" href={payload.calendar_url}>Calendar</a>}
    </nav>
    {payload?.start && <section className="activities-create" aria-label="Start activity preparation">
          <details><summary>Prepare Activity from an approved proposal</summary>
            {payload.start.proposals.length ? <form className="activities-reference-form" method="get">
              <input type="hidden" name="year" value={payload.year} />
              <label>Confirmed proposal<select name="compose" required defaultValue="">
                <option value="">Choose a proposal</option>
                {payload.start.proposals.map(row => <option key={row.id} value={row.id}>{row.label}</option>)}
              </select></label>
              <button type="submit">Prepare Activity</button>
            </form> : <p>No confirmed proposals are available for your campus.</p>}
          </details>
    </section>}
    <div className="activities-grid">
      <section className="activities-list" aria-label="Activity records"><h2>Activity records</h2>
        <div className="ac-live-search">
          <input type="search" aria-label="Search activities" placeholder="Search activities (live)…"
            value={searchInput} onChange={event => setSearchInput(event.target.value)} />
          {searchInput && <button type="button" className="activities-button activities-button--quiet" onClick={() => setSearchInput('')}>Clear</button>}
          {searchQuery && <span className="activities-empty">{filteredListItems.length} match{filteredListItems.length === 1 ? '' : 'es'}</span>}
        </div>
        {!busy && filteredListItems.length === 0 && <p className="activities-empty">No activity records match this search.</p>}
        {payload?.truncated && <p className="activities-empty">Showing newest 250 records. Narrow year, status, or campus to find another activity.</p>}
        <ul>{visibleItems.map(item => <li key={item.id}><a href={`${location.pathname}?${new URLSearchParams({ year: filters.year, tab: filters.tab, view: 'react', ...(filters.campus ? { campus: filters.campus } : {}), record: String(item.id) })}`} aria-current={filters.record === String(item.id) ? 'true' : undefined}>
          <span className="activities-row-title">{item.title}</span><span>{item.date ? formatDate(item.date) : 'Date not recorded'} · {item.status}</span>
          {item.campus && <span>{item.campus}</span>}</a></li>)}</ul>
        <ActivityListPager page={listPage} pages={listPages} total={filteredListItems.length} url={listUrl}
          onPage={searchQuery ? setSearchPage : undefined} />
      </section>
      <section className="activities-detail" aria-label="Selected activity">
        {selected ? <>{root?.dataset.calendarReturn && <a href={root.dataset.calendarReturn}>Back to selected calendar day</a>}
          <p className="activities-kicker">{workflow?.reference || `Activity #${selected.id}`}</p><h2>{selected.title}</h2>
          <nav className="activities-detail-tabs" aria-label="Selected activity views">
            {(['summary', 'participants', 'attendance', 'documents', 'results'] as const).map(view =>
              <a key={view} href={detailUrl(view)} aria-current={filters.detail === view ? 'page' : undefined}>
                {view === 'summary' ? 'Details' : view === 'participants' ? 'Participants' : view === 'attendance' ? 'Attendance' : view === 'documents' ? 'Documents' : 'Results'}
              </a>)}
          </nav>
          {filters.detail !== 'summary' && <ActivityDetail selected={selected} detail={filters.detail}
            page={Number(filters.detailPage)} csrf={root?.dataset.csrfToken || ''} />}
          {filters.detail === 'summary' && <>
          {filters.preview && workflow?.preview_url && (() => {
            const back = new URL(location.href);
            back.searchParams.delete('preview');
            return <section className="activities-subview" aria-label="Public posting preview">
              <h3>Public posting preview</h3>
              <p>This is what volunteers will see after publication. Internal proposal and approval references stay hidden.</p>
              <dl><div><dt>Title</dt><dd>{selected.title}</dd></div>
                <div><dt>Schedule</dt><dd>{selected.date ? formatDateTime(selected.date) : 'Not recorded'}{selected.end_date ? ` – ${formatDateTime(selected.end_date)}` : ''}</dd></div>
                <div><dt>Location</dt><dd>{selected.location || 'Not recorded'}</dd></div>
                <div><dt>Maximum volunteers</dt><dd>{selected.slots}</dd></div>
                {selected.category && <div><dt>Category</dt><dd>{selected.category}</dd></div>}</dl>
              <p>{selected.description}</p>
              <a className="activities-button activities-button--quiet" href={back.toString()}>Back to draft</a>
            </section>;
          })()}
          {workflow && workflow.stage !== 'Cancelled' &&
            <ol className="activities-progress" aria-label="Activity Workflow">
              {steps.map(step => <li key={step} aria-current={step === currentStep ? 'step' : undefined}>{step}</li>)}
            </ol>}
          <p>{selected.description}</p>
          <dl><div><dt>Status</dt><dd>{selected.status}</dd></div><div><dt>Schedule</dt><dd>{selected.date ? formatDateTime(selected.date) : 'Not recorded'}{selected.end_date ? ` – ${formatDateTime(selected.end_date)}` : ''}</dd></div>
            <div><dt>Location</dt><dd>{selected.location || 'Not recorded'}</dd></div><div><dt>Maximum volunteers</dt><dd>{selected.slots}</dd></div>
            {selected.category && <div><dt>Category</dt><dd>{selected.category}</dd></div>}{selected.department && <div><dt>Department</dt><dd>{selected.department}</dd></div>}{selected.campus && <div><dt>Campus</dt><dd>{selected.campus}</dd></div>}</dl>
          {workflow && <div className="activities-next">
            <h3>Do Now</h3>
            <p>{nextAction}</p>
            {workflow.requirements.length > 0 && <><h4>Required Before Continuing</h4>
              <ul>{workflow.requirements.map(requirement => <li key={requirement}>{requirement}</li>)}</ul></>}
            {workflow.publish_blockers.length > 0 && <><h4>Publish blocked</h4>
              <ul>{workflow.publish_blockers.map(blocker => <li key={blocker}>{blocker}</li>)}</ul></>}
            {workflow.attendance_url && selected.readiness?.section === 'attendance' &&
              <p><a href={detailUrl('attendance')}>{selected.readiness.action}</a></p>}
            {workflow.evidence_missing_count > 0 && <p><a href={detailUrl('documents')}>Review activity documents</a></p>}
          </div>}
          {workflow?.preparation && <ActivityPreparation data={workflow.preparation} csrf={root?.dataset.csrfToken || ''} />}
          {workflow?.edit && <ActivityEdit data={workflow.edit} csrf={root?.dataset.csrfToken || ''} />}
          {workflow?.cancel_url && <details className="activities-subview"><summary>Cancel activity</summary>
            <form className="activities-reference-form" method="post" action={workflow.cancel_url}
              onSubmit={event => { if (!window.confirm('Cancel this activity and notify registered volunteers?')) event.preventDefault(); }}>
              <input type="hidden" name="csrf_token" value={root?.dataset.csrfToken || ''} />
              <label>Cancellation reason<textarea name="reason" required minLength={3} maxLength={2000} rows={3} /></label>
              <button type="submit">Cancel activity</button>
            </form>
          </details>}
          {workflow?.preview_url && !filters.preview && <p><a href={workflow.preview_url}>Review publication preview</a></p>}
          {workflow?.publish_url && root?.dataset.csrfToken && <form className="activities-publish-form"
            method="post" action={workflow.publish_url}>
            <input type="hidden" name="csrf_token" value={root.dataset.csrfToken} />
            <button className="activities-button" type="submit" onClick={event => {
              if (!window.confirm('Publish this approved activity to the campus workspace?')) event.preventDefault();
            }}>Post activity for volunteers</button>
          </form>}
          </>}
        </> : <><h2>Choose an activity</h2><p>Select a row to review its summary and workflow.</p></>}
      </section>
    </div>
  </div>;
}

function phtNow() {
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Asia/Manila', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(new Date());
  const p = Object.fromEntries(parts.filter(part => part.type !== 'literal')
    .map(part => [part.type, part.value]));
  return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
}

function phtHuman(value: string) {
  if (!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(value || '')) return '';
  const [dayText, timeText] = value.split('T');
  const [year, month, day] = dayText.split('-').map(Number);
  const [hour, minute] = timeText.split(':').map(Number);
  const label = new Intl.DateTimeFormat('en-US', { month: 'short', timeZone: 'UTC' })
    .format(new Date(Date.UTC(year, month - 1, day)));
  return `${label} ${day}, ${year}, ${hour % 12 || 12}:${String(minute).padStart(2, '0')} ${hour < 12 ? 'AM' : 'PM'}`;
}

function PhtDateTime({ name, label, value, onChange, mode, otherValue }: {
  name: string; label: string; value: string; onChange: (value: string) => void;
  mode: 'start' | 'end'; otherValue?: string;
}) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const [date, setDate] = useState('');
  const [hour, setHour] = useState('08');
  const [minute, setMinute] = useState('00');
  const [period, setPeriod] = useState('AM');
  const [error, setError] = useState('');
  function open() {
    const source = value || (mode === 'end' ? (otherValue || phtNow()) : phtNow());
    setDate(value ? value.slice(0, 10) : source.slice(0, 10));
    const hour24 = Number(source.slice(11, 13));
    setHour(String(hour24 % 12 || 12).padStart(2, '0'));
    setMinute(source.slice(14, 16) || '00');
    setPeriod(hour24 < 12 ? 'AM' : 'PM');
    setError('');
    dialogRef.current?.showModal();
  }
  function confirm() {
    if (!date) { setError('Select a calendar date.'); return; }
    const h = Number(hour), m = Number(minute);
    if (!Number.isInteger(h) || h < 1 || h > 12 || !Number.isInteger(m) || m < 0 || m > 59) {
      setError('Enter an hour from 01 to 12 and a minute from 00 to 59.'); return;
    }
    const hour24 = h % 12 + (period === 'PM' ? 12 : 0);
    const next = `${date}T${String(hour24).padStart(2, '0')}:${String(m).padStart(2, '0')}`;
    if (mode === 'start' && next <= phtNow()) {
      setError(`Start must be in the future. Current Philippine time: ${phtHuman(phtNow())}.`); return;
    }
    if (mode === 'end' && otherValue && next <= otherValue) {
      setError(`End must be later than Start (${phtHuman(otherValue)}).`); return;
    }
    onChange(next);
    dialogRef.current?.close();
  }
  return <div className="ph-datetime">
    <span className="ph-datetime-label">{label}</span>
    <input type="hidden" name={name} value={value} />
    <button type="button" className="ph-display" onClick={open} aria-haspopup="dialog"
      aria-invalid={!value ? 'true' : undefined}>
      {phtHuman(value) || `Select ${mode === 'start' ? 'start' : 'end'} date and time`}
    </button>
    <small>Philippine time (UTC+8).</small>
    <dialog ref={dialogRef} className="ph-dialog" aria-label={label}>
      <h3>Choose {mode === 'start' ? 'Start' : 'End'} Date and Time</h3>
      <label>Calendar date<input type="date" value={date}
        min={mode === 'start' ? phtNow().slice(0, 10) : (otherValue ? otherValue.slice(0, 10) : undefined)}
        onChange={event => { setDate(event.target.value); setError(''); }} /></label>
      <div className="ph-time" role="group" aria-label="Time in Philippine time">
        <label>Hour<select value={hour} onChange={event => setHour(event.target.value)}>
          {Array.from({ length: 12 }, (_, index) => String(index + 1).padStart(2, '0')).map(item =>
            <option key={item} value={item}>{item}</option>)}
        </select></label>
        <span aria-hidden="true">:</span>
        <label>Minute<select value={minute} onChange={event => setMinute(event.target.value)}>
          {Array.from({ length: 60 }, (_, index) => String(index).padStart(2, '0')).map(item =>
            <option key={item} value={item}>{item}</option>)}
        </select></label>
        <label>AM / PM<select value={period} onChange={event => setPeriod(event.target.value)}>
          <option>AM</option><option>PM</option>
        </select></label>
      </div>
      {error && <p className="ph-error" role="alert">{error}</p>}
      <div className="ph-actions">
        <button type="button" className="ph-button ph-button--quiet" onClick={() => dialogRef.current?.close()}>Cancel</button>
        <button type="button" className="ph-button" onClick={confirm}>Confirm</button>
      </div>
    </dialog>
  </div>;
}

function ActivityEdit({ data, csrf, onSaved }: { data: EditableActivity; csrf: string; onSaved?: () => void }) {
  const opened = new URLSearchParams(location.search).get('edit') === '1';
  const [editStart, setEditStart] = useState(data.date.slice(0, 16));
  const [editEnd, setEditEnd] = useState(data.end_date?.slice(0, 16) || '');
  function options(name: string, label: string, choices: Choice[], current: string[]) {
    return choices.length > 0 && <fieldset><legend>{label}</legend>{choices.map(choice =>
      <label key={choice.key}><input type="checkbox" name={name} value={choice.key}
        defaultChecked={current.includes(choice.key)} /> {choice.label}</label>)}</fieldset>;
  }
  return <details className="activities-subview" open={opened}><summary>Edit scheduled activity</summary>
    <ActionForm action={data.action} csrf={csrf} label="Save activity changes" className="activities-reference-form" onSaved={onSaved}>
      <input type="hidden" name="aop_goals_present" value="1" />
      <label>Activity title<input name="title" required maxLength={200} defaultValue={data.title} /></label>
      <label>Public activity description<textarea name="description" rows={4} required maxLength={10000} defaultValue={data.description} /></label>
      <PhtDateTime name="date" label="Start (Philippine time)" value={editStart} onChange={setEditStart} mode="start" />
      <PhtDateTime name="end_date" label="End (Philippine time)" value={editEnd} onChange={setEditEnd} mode="end" otherValue={editStart} />
      <label>Location<input name="location" defaultValue={data.location || ''} /></label>
      <label>Conducting department<select name="conducting_department" defaultValue={data.department || ''}>
        <option value="">No department selected</option>{data.departments.map(row => <option key={row}>{row}</option>)}
      </select></label>
      <label>Category<select name="category" defaultValue={data.category || ''} required>
        <option value="">Choose a category</option>{data.categories.map(row => <option key={row}>{row}</option>)}
      </select></label>
      <label>Maximum volunteers<input name="slots" type="number" required min={1} max={data.max_slots} defaultValue={data.slots} /></label>
      <label>Expected total participants<input name="target_participants" type="number" min={1} defaultValue={data.target ?? ''} /></label>
      <label>Expected partner participants<input name="expected_partner_participants" type="number" min={0} defaultValue={data.partner_target ?? ''} /></label>
      <label>Days before the activity when withdrawal closes<input name="cancellation_days" type="number" min={0} max={365} required defaultValue={data.withdrawal_days} /></label>
      <label>Replace activity cover<input type="file" name="cover_image" accept=".jpg,.jpeg,.png,.webp" /></label>
      {data.cover && <p>Current cover: {data.cover}</p>}
      {options('sdg_ids', 'Sustainable Development Goals', data.sdgs, data.selected_sdgs)}
      {options('required_skills', 'Required skills', data.skills, data.selected_skills)}
      {options('aop_goal_ids', 'AOP goals', data.goals, data.selected_goals)}
    </ActionForm>
  </details>;
}

function ApprovedProposal({ data, children }: { data: Compose; children: React.ReactNode }) {
  const file = data.document;
  return <aside className="ac-compose-card ac-source" aria-label="Approved department proposal">
    {children}
    <details open>
    <summary>Approved proposal · Revision {data.proposal_version}</summary>
    <p>{data.proposal_reference}</p>
    {!file ? <p role="status">The approved file is unavailable. Ask the department for a copy before confirming the details.</p> :
      <>
        {file.file_url
          ? <PdfPreview title={`Approved proposal ${data.proposal_reference}`} url={file.file_url} />
          : <p>Download the original file to check the posting details. Only PDFs can be previewed here.</p>}
        <a href={file.download_url} download>Download {file.name}</a>
      </>}
    </details>
  </aside>;
}

const inheritedLabels: Record<string, string> = {
  location: 'venue', category: 'category', slots: 'volunteer slots',
  participant_type: 'participant type', sdg_ids: 'SDGs',
};

function ActivityComposer({ data: saved, csrf, backUrl }: { data: Compose; csrf: string; backUrl: string }) {
  const [snapshot, setSnapshot] = useState(saved.posting_snapshot);
  const [recovered] = useState(() => readTabDraft(saved.recovery_key));
  const [backup, setBackup] = useState(recovered ? 'Restored posting details from this tab. Reselect unsaved files and check the proposal again.' : '');
  const { slots: estimatedSlots, ...suggestions } = saved.suggestions ?? {};
  const series = (title: string) => title.toLowerCase().replace(/\b(?:19|20)\d{2}\b/g, '').replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const values = { ...suggestions, ...saved.values, ...recovered };
  const title = series(values.title?.[0] || saved.proposal_title);
  const matches = saved.templates.filter(item => title && series(item.title) === title);
  const match = matches.length === 1 ? saved.templates.indexOf(matches[0]) : -1;
  const [initial] = useState(() => {
    const fields: Record<string, string[]> = {};
    const prior = matches[0];
    if (saved.pristine && !recovered && matches.length === 1 && title.length >= 4) {
      const copy = (name: string, value: string | number | null) => {
        if (value && !values[name]?.some(Boolean) && !saved.approved_values[name]?.some(Boolean))
          fields[name] = [String(value)];
      };
      copy('location', prior.location);
      copy('category', prior.category);
      copy('slots', prior.slots);
      copy('participant_type', prior.participant_type);
      if (!values.sdg_ids?.length && !saved.approved_values.sdg_ids?.length && prior.sdg_ids.length)
        fields.sdg_ids = prior.sdg_ids.map(String);
    }
    return { fields, source: recovered?._template?.[0] || prior?.title };
  });
  const inherited = useRef(new Set(recovered?._template?.slice(1).filter(key => Object.keys(inheritedLabels).includes(key))
    ?? Object.keys(initial.fields)));
  const data = {
    ...saved,
    values: { ...values, ...initial.fields },
    partnership: recovered ? {
      partnership_status: recovered['pr.partnership_status']?.[0],
      agency_id: recovered['pr.agency_id']?.[0],
      additional_agency_ids: recovered['pr.additional_agency_ids'],
    } : { partnership_status: suggestions['pr.partnership_status']?.[0], ...saved.partnership },
  };
  function backupPosting(form: HTMLFormElement) {
    const fields: Record<string, string[]> = {};
    for (const field of form.elements) {
      if (!(field instanceof HTMLInputElement || field instanceof HTMLSelectElement || field instanceof HTMLTextAreaElement)
        || !field.name || ['hidden', 'file'].includes(field.type)
        || ['proposal_reviewed', 'capture_confirmed'].includes(field.name)) continue;
      const values = fields[field.name] ??= [];
      if (!(field instanceof HTMLInputElement && field.type === 'checkbox' && !field.checked)) values.push(field.value);
    }
    if (inherited.current.size) fields._template = [initial.source, ...inherited.current];
    const stored = writeTabDraft(saved.recovery_key, fields);
    const unsaved = Array.from(form.querySelectorAll<HTMLInputElement>('input[type=file]')).some(field => field.files?.length)
      || Boolean(form.querySelector('[name=proposal_reviewed]:checked, [name=capture_confirmed]:checked'));
    form.dataset.inlineDirty = String(!stored || unsaved);
    setBackup(stored
      ? 'Posting details saved in this tab for up to 8 hours. Select Save and finish later to keep files and resume elsewhere.'
      : 'Tab recovery unavailable. Select Save and finish later before leaving.');
  }
  const [partnership, setPartnership] = useState(data.partnership.partnership_status || '');
  const value = (name: string) => data.values[name]?.[0] || '';
  const [templateIndex, setTemplateIndex] = useState(match);
  const fillButton = useRef<HTMLButtonElement>(null);
  const [templateNotice, setTemplateNotice] = useState('');
  const template = saved.templates[templateIndex];
  const venues = frequent(saved.templates.map(item => item.location).filter(Boolean));
  const partners = frequent(saved.templates.flatMap(item => item.agency_id ? [item.agency_id] : []));
  const preferred = data.agencies.find(item => item.id === template?.agency_id);
  const touched = useRef(new Set<string>());
  const [composeStart, setComposeStart] = useState(value('date'));
  const [composeEnd, setComposeEnd] = useState(value('end_date'));
  const [agency, setAgency] = useState(data.partnership.agency_id || '');
  const participating = partnership && partnership !== 'none';
  const editor = useRef<HTMLElement>(null);
  const [selectedGoals, setSelectedGoals] = useState<string[]>([]);
  const [reviewFields, setReviewFields] = useState<{
    checks: { field: HTMLElement; label: string }[];
    fromProposal: string[];
    suggested: string[];
  }>({ checks: [], fromProposal: [], suggested: [] });
  const { checks, fromProposal } = reviewFields;
  const next = checks[0];
  const needsDetails = next && next.field.getAttribute('name') !== 'proposal_reviewed';
  const review = useCallback(() => {
    const form = editor.current?.querySelector('form');
    if (!form) return;
    const pending: typeof reviewFields.checks = [];
    const matching: string[] = [];
    const suggested: string[] = [];
    const sourceNames: Record<string, string> = {
      date: 'Start date and time',
      end_date: 'End date and time',
      location: 'Location',
      description: 'Description',
      category: 'Category',
      participant_type: 'Who can participate?',
      'pr.partnership_status': 'Partnership status',
      sdg_ids: 'Sustainable Development Goals',
    };
    const add = (field: HTMLElement | null, label: string) => {
      if (field) pending.push({ field, label });
    };
    const firstGoal = form.querySelector('[name="sdg_ids"]');
    for (const field of form.querySelectorAll<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>(
      'input[name], select[name], textarea[name]')) {
      const label = field.labels?.[0]?.firstChild?.textContent?.trim();
      const approved = data.approved_values[field.name];
      const hint = saved.suggestions?.[field.name];
      if (hint && field.name !== 'slots' && field.value === hint[0] &&
          (!(field instanceof HTMLInputElement) || field.type !== 'checkbox' || field.checked)) {
        suggested.push(sourceNames[field.name] || field.name);
      }
      if (approved?.length) {
        if (field.name === 'sdg_ids' && field === firstGoal) {
          const selectedGoals = Array.from(form.querySelectorAll<HTMLInputElement>('[name="sdg_ids"]:checked'),
            goal => goal.value);
          if (selectedGoals.length === approved.length && selectedGoals.every(goal => approved.includes(goal))) {
            matching.push(sourceNames.sdg_ids);
          }
        } else if (field.name !== 'sdg_ids' && field.value && field.value === approved[0] && label) {
          matching.push(sourceNames[field.name] || label);
        }
      }
      if (field.name === 'date' || field.name === 'end_date') {
        const start = field.name === 'date';
        const time = start ? composeStart : composeEnd;
        const name = start ? 'Start' : 'End';
        const dateField = field;
        const calendar = new Date(time + 'Z');
        if (!time) add(dateField, name + ' date and time');
        else if (!Number.isFinite(calendar.getTime()) || calendar.toISOString().slice(0, 16) !== time)
          add(dateField, name + ' date needs review');
        else if (start && time <= phtNow()) add(dateField, 'Choose a future start');
        else if (!start && time <= composeStart) add(dateField, 'End must follow start');
      } else if (field.name === 'sdg_ids') {
        if (field === firstGoal && !form.querySelector('[name="sdg_ids"]:checked'))
          add(field, 'Sustainable Development Goals');
      } else if (!field.validity.valid || (field.required && !field.value.trim())) {
        add(field, field.name === 'proposal_reviewed' ? 'Confirm proposal details'
          : field.name === 'capture_confirmed' ? 'Check ' + field.value.replaceAll('_', ' ')
          : label || field.name);
      }
    }
    setSelectedGoals(data.sdgs.filter(goal => form.querySelector<HTMLInputElement>(`[name="sdg_ids"][value="${goal.id}"]`)?.checked)
      .map(goal => goal.label.split(' · ')[0]));
    setReviewFields({ checks: pending, fromProposal: matching, suggested });
  }, [composeStart, composeEnd, data.approved_values, saved.suggestions]);
  useEffect(review, [review, partnership, agency]);
  const inheritedHint = (name: string) => inherited.current.has(name) &&
    <small className="ac-inherited">From past activity</small>;
  function undoTemplate() {
    const form = editor.current?.querySelector('form');
    if (!form) return;
    for (const name of inherited.current) {
      if (name === 'sdg_ids') {
        form.querySelectorAll<HTMLInputElement>('[name="sdg_ids"]').forEach(input => { input.checked = false; });
      } else {
        const field = form.elements.namedItem(name);
        if (field instanceof HTMLInputElement || field instanceof HTMLSelectElement) field.value = '';
      }
    }
    inherited.current.clear();
    setTemplateNotice('Autofill undone. Your edits are preserved.');
    finishTemplate(form);
    requestAnimationFrame(() => fillButton.current?.focus());
  }
  function finishTemplate(form: HTMLFormElement) {
    form.querySelectorAll<HTMLInputElement>('[name="proposal_reviewed"], [name="capture_confirmed"]').forEach(input => { input.checked = false; });
    requestAnimationFrame(() => { review(); backupPosting(form); });
  }
  function applyTemplate() {
    const form = editor.current?.querySelector('form');
    if (!form || !template) return;
    const filled: string[] = [];
    function fill(name: string, label: string, value: string | number | null) {
      const input = form?.elements.namedItem(name);
      if (!value || touched.current.has(name) || !(input instanceof HTMLInputElement || input instanceof HTMLSelectElement) || input.value) return;
      input.value = String(value);
      if (input.value) filled.push(label);
    }
    fill('location', 'venue', template.location);
    fill('category', 'category', template.category);
    fill('slots', 'slots', template.slots);
    fill('participant_type', 'participant type', template.participant_type);
    const goals = [...form.querySelectorAll<HTMLInputElement>('[name="sdg_ids"]')];
    if (!touched.current.has('sdg_ids') && !goals.some(input => input.checked)) {
      const matches = goals.filter(input => template.sdg_ids.includes(Number(input.value)));
      matches.forEach(input => { input.checked = true; });
      if (matches.length) filled.push('SDGs');
    }
    if (participating && preferred && !agency && !touched.current.has('pr.agency_id')) {
      setAgency(String(preferred.id));
      filled.push('primary partner');
    }
    if (!filled.length) {
      setTemplateNotice('No matching empty fields. Your entries are unchanged.');
      return;
    }
    setTemplateNotice('Review the copied ' + filled.join(', ') + '.');
    finishTemplate(form);
  }
  function checkboxGroup(name: string, title: string, options: Option[], checked = data.values[name] || []) {
    return options.length > 0 && <fieldset><legend>{title}</legend>{options.map(option =>
      <label key={option.id}><input type="checkbox" name={name} value={option.id}
        disabled={option.expired} defaultChecked={!option.expired && checked.includes(String(option.id))} />
        {option.label}{option.expired && ' (Ended)'}</label>)}</fieldset>;
  }
  return <div className="activities-page ac-compose-page">
    <header className="ac-compose-record"><div><div className="ac-compose-ref"><span>{data.proposal_reference}</span><b>Preparation form · Not yet published</b></div>
      <h1 tabIndex={-1}>{data.proposal_title}</h1><p>{data.unit} · Confirmed proposal · Activity preparation</p></div>
      <a className="ac-action" href={backUrl}>← Back to activities</a></header>
    <ol className="av-steps ac-compose-steps" aria-label="Activity lifecycle">
      {['Preparation', 'Published', 'Participation & attendance', 'Evidence & results', 'Report ready'].map((label, index) =>
        <li key={label} className={index === 0 ? 'is-ok' : 'is-upcoming'}><span aria-hidden="true">{index === 0 ? '●' : '○'}</span><div><p>{label}</p><span>{index === 0 ? 'Current stage' : 'Upcoming'}</span></div></li>)}
    </ol>
    <div className="ac-compare">
    <ApprovedProposal data={data}>
      {saved.templates.length > 0 && <details className="ac-recurring" open={matches.length > 0 || !!recovered?._template}>
        <summary>Reuse a past activity</summary>
        <label>Campus activity
          <select value={templateIndex} onChange={event => {
            setTemplateIndex(Number(event.target.value));
            setTemplateNotice('');
          }}>
            {match < 0 && <option value={-1}>Choose a past activity</option>}
            {saved.templates.map((item, index) => <option key={index} value={index}>{item.date} · {item.title}</option>)}
          </select>
        </label>
        {template && <p>{[template.location, template.category, template.participant_type,
          template.slots && `${template.slots} slots`,
          ...data.sdgs.filter(goal => template.sdg_ids.includes(goal.id)).map(goal => goal.label.split(' · ')[0]),
          preferred?.label].filter(Boolean).join(' · ')}</p>}
        {inherited.current.size > 0 && <div className="ac-inherited-summary">
          <p>Filled from {initial.source}: {[...inherited.current].map(key => inheritedLabels[key]).join(', ')}.</p>
          {inherited.current.has('slots') && estimatedSlots?.[0] && estimatedSlots[0] !== value('slots') &&
            <p>The proposal estimates {estimatedSlots[0]} volunteers. Check the {value('slots')} available slots.</p>}
          <button type="button" onClick={undoTemplate}>Undo autofill</button>
        </div>}
        {template && (!inherited.current.size || templateIndex !== match || (participating && preferred && !agency)) &&
          <button ref={fillButton} type="button" onClick={applyTemplate}>Fill empty fields</button>}
        <p role="status">{templateNotice || (matches.length > 1 && !template
          ? 'Several past activities match. Choose one to fill empty fields.'
          : 'Check capacity and partnership status for this activity.')}</p>
      </details>}
    </ApprovedProposal>
    <section ref={editor} data-posting-key={saved.recovery_key} className="ac-compose-card ac-form-card" onChange={event => {
      const field = event.target;
      if (field instanceof HTMLInputElement || field instanceof HTMLSelectElement) {
        touched.current.add(field.name);
        inherited.current.delete(field.name);
      }
      review();
      queueMicrotask(() => {
        const form = editor.current?.querySelector('form');
        if (form) backupPosting(form);
      });
    }}>
      <h2>Activity details</h2>
      <div className="ac-field-review">
        {reviewFields.suggested.length > 0 && <p className="ac-suggestions">
          <strong>Review suggested values</strong> {reviewFields.suggested.join(', ')}. Edit these before saving if needed.
        </p>}
        {fromProposal.length > 0 && <details className="ac-proposal-matches"><summary>Matches approved proposal ({fromProposal.length})</summary><p>
          {fromProposal.join(' · ')}
        </p></details>}
        <strong role="status">{checks.length ? `Still needs input or review (${checks.length})` : 'Required fields filled'}</strong>
        {checks.length > 0 && <ul>{checks.map(({ field, label }) =>
          <li key={label}><button type="button" onClick={() => focusStep(field)}>{label}</button></li>)}</ul>}
      </div>
      <p role="status" className="ac-hint">{backup}</p>
      <ActionForm action={data.action} csrf={csrf} allowDraft label="Save and review activity"
        nextStep={<>
          {!saved.pristine && !backup && <span role="status">Draft saved. Finish the details and select Save and review activity.</span>}
          {needsDetails && <button type="button" className="workflow-next"
            onClick={() => focusStep(next.field)}>Next: {next.label}</button>}
          <label className="ac-review-check">
            <input type="checkbox" name="proposal_reviewed" value="yes" required />
            I checked the posting details against the approved proposal.
          </label>
        </>} className="activities-reference-form ac-compose-form"
        onInvalidResponse={result => { if (typeof result.posting_snapshot === 'string') setSnapshot(result.posting_snapshot); }}
        onSaved={() => writeTabDraft(saved.recovery_key)}>
        <input type="hidden" name="posting_snapshot" value={snapshot} />
        <input type="hidden" name="proposal_id" value={data.proposal_id} />
        <input type="hidden" name="proposal_version" value={data.proposal_version} />
        <input type="hidden" name="aop_goals_present" value="1" />
        <input type="hidden" name="pr.present.additional_agency_ids" value="1" />
        <label>Activity title<input name="title" required maxLength={200} defaultValue={data.values.title?.[0] ?? data.proposal_title} /></label>
        <label>Public activity description<textarea name="description" rows={4} maxLength={10000} required defaultValue={value('description')} /></label>
        <fieldset className="ac-schedule"><legend>Schedule (Philippine time)</legend>
          <label>Start<input type="datetime-local" name="date" required min={phtNow()} value={composeStart}
            onChange={event => setComposeStart(event.currentTarget.value)} /></label>
          <label>End<input type="datetime-local" name="end_date" required min={composeStart} value={composeEnd}
            ref={input => { input?.setCustomValidity(composeEnd && composeEnd <= composeStart ? 'End must follow start.' : ''); }}
            onChange={event => setComposeEnd(event.currentTarget.value)} /></label>
        </fieldset>
        <label>Location (optional){inheritedHint('location')}<input name="location" list="ac-venues" placeholder="Enter venue if known" defaultValue={value('location')} />
          <datalist id="ac-venues">{venues.map(venue => <option key={venue} value={venue} />)}</datalist></label>
        <label>Conducting department<select name="conducting_department" defaultValue={
          value('conducting_department') || (data.departments.includes(data.unit) ? data.unit : '')}>
          <option value="">No department selected</option>
          {data.departments.map(item => <option key={item}>{item}</option>)}
        </select></label>
        <label>Category{inheritedHint('category')}<select name="category" required defaultValue={value('category')}>
          <option value="">Choose a category</option>
          {data.categories.map(category => <option key={category}>{category}</option>)}
        </select></label>
        <details className="ac-advanced" open><summary>Registration and activity settings</summary><div className="ac-advanced-body">
        {data.sdgs.length > 0 && <details className="ac-goals" open={!data.values.sdg_ids?.length}>
          <summary>Sustainable Development Goals · {selectedGoals.length ? selectedGoals.join(', ') : 'Select goals'}{inheritedHint('sdg_ids')}</summary>
          {checkboxGroup('sdg_ids', 'Sustainable Development Goals', data.sdgs)}
        </details>}
        <h2>Signup settings</h2>
        <label>Maximum volunteers{inheritedHint('slots')}<input name="slots" type="number" min={1} max={data.max_slots} required defaultValue={value('slots')} /></label>
        {estimatedSlots && (inherited.current.has('slots') || checks.some(({ field }) => field instanceof HTMLInputElement && field.name === 'slots' && !field.value)) &&
          <button type="button" className="ac-secondary" onClick={event => {
            const field = event.currentTarget.form?.elements.namedItem('slots') as HTMLInputElement;
            if (field.value && !inherited.current.has('slots')) return focusStep(field);
            inherited.current.delete('slots');
            touched.current.add('slots');
            field.value = estimatedSlots[0];
            field.dispatchEvent(new Event('input', { bubbles: true }));
            finishTemplate(field.form!);
            focusStep(field);
          }}>Use volunteer estimate ({estimatedSlots[0]}) for slots</button>}
        <label>Expected total participants<input name="target_participants" type="number" min={1} defaultValue={value('target_participants')} /></label>
        <label>Days before the activity when withdrawal closes<input name="cancellation_days" type="number" min={0} max={365} required defaultValue={value('cancellation_days') || '2'} /></label>
        <label>Who can participate?{inheritedHint('participant_type')}<select name="participant_type" defaultValue={value('participant_type')}>
          <option value="">Choose a type</option>{['Volunteer', 'Mixed', 'External'].map(item => <option key={item}>{item}</option>)}
        </select></label>
        <h2>Partners and agreements</h2>
        <label>Partnership status<select name="pr.partnership_status" required value={partnership}
          onChange={event => { setPartnership(event.target.value); if (event.target.value === 'none') setAgency(''); }}>
          <option value="">Choose a status</option><option value="none">No external partner</option>
          <option value="existing">Existing MOA</option><option value="renewal">For renewal</option><option value="new">New partnership</option>
        </select></label>
        {participating ? <>
          <label>Primary agency<select name="pr.agency_id" required value={agency} onChange={event => setAgency(event.target.value)}>
            <option value="">Choose an agency</option>
            {preferred && <option value={preferred.id}>{preferred.label} (past activity)</option>}
            {partners.filter(id => id !== preferred?.id).map(id =>
              <option key={id} value={id}>{data.agencies.find(item => item.id === id)?.label} (recent)</option>)}
            {data.agencies.filter(item => !partners.includes(item.id)).map(item =>
              <option key={item.id} value={item.id}>{item.label}</option>)}
          </select></label>
          {checkboxGroup('pr.additional_agency_ids', 'Additional partners', data.agencies.filter(item => String(item.id) !== agency),
            data.partnership.additional_agency_ids)}
          <label>Signed MOA<select name="agreement_id" key={agency} required={partnership === 'existing'} defaultValue={String(data.partnership.agency_id) === agency ? value('agreement_id') : ''}>
            <option value="">No agreement selected</option>
            {data.agreements.filter(item => String(item.agency_id) === agency).map(item => <option key={item.id} value={item.id}>{item.label}</option>)}
          </select></label>
          <label>Expected partner participants<input name="expected_partner_participants" type="number" min={0} defaultValue={value('expected_partner_participants')} /></label>
          <label>Draft partnership agreement<input name="partnership_document" type="file" accept=".pdf,.docx" /></label>
        </> : <><input type="hidden" name="pr.agency_id" value="" /><input type="hidden" name="agreement_id" value="" />
          <input type="hidden" name="expected_partner_participants" value="" /></>}
        {data.capture_checks.map(key => <label key={key}><input type="checkbox" name="capture_confirmed" value={key} required />
          I checked {key.replaceAll('_', ' ')} against the approved proposal.</label>)}
        </div></details>
        <details className="ac-advanced"><summary>Optional activity settings</summary>
        <div className="ac-advanced-body">
        <label>Activity cover image (optional, up to 5 MB)
          <input name="cover_image" type="file" accept=".jpg,.jpeg,.png,.webp" />
          <span>Choose a JPG, PNG or WebP file.</span>
        </label>
        {data.cover && <p>Saved cover: {data.cover}</p>}
        {checkboxGroup('required_skills', 'Required skills', data.skills)}
        {checkboxGroup('aop_goal_ids', 'AOP goals with a campus commitment', data.goals)}
        {data.departments.length > 0 &&
          <fieldset><legend>Notify audience departments</legend>{data.departments.map(item =>
            <label key={item}><input name="departments" type="checkbox" value={item} defaultChecked={data.values.departments?.includes(item)} /> {item}</label>)}</fieldset>}
        </div></details>
        <p className="ac-hint">Save and finish later keeps your draft private. Volunteers can sign up only after you post the activity.</p>
      </ActionForm>
    </section>
    </div>
    <div className="ac-compose-grid"><section className="ac-compose-card"><div className="ac-card-heading"><h2>Prefilled proposal linkage</h2><span className="ac-flow-badge ac-confirmed">Confirmed</span></div><dl className="ac-compose-kv"><div><dt>Proposal</dt><dd>{data.proposal_reference}</dd></div><div><dt>Institutional approval</dt><dd>{data.approval_reference
        ? `${data.approval_reference}${data.approval_authority ? ` · ${data.approval_authority}` : ''}${data.approval_date ? ` · ${formatDate(data.approval_date)}` : ''}`
        : 'Not recorded'}</dd></div><div><dt>Revision carried forward</dt><dd>Exact confirmed revision {data.proposal_version}</dd></div></dl><p>The posting stays linked to this approved proposal.</p></section>
      <section className="ac-compose-card"><h2>Clearance &amp; document requirements</h2><p>Evidence-form applicability is decided per activity after the draft is saved, with a reason recorded for Required or Not applicable. No form is marked applicable yet.</p></section></div>
  </div>;
}

function ActivityPreparation({ data, csrf }: { data: Preparation; csrf: string }) {
  return <>
    <section className="activities-subview">
      <h3>Approved proposal</h3>
      <dl>
        <div><dt>Proposal</dt><dd>{data.proposal ? `${data.proposal} · Version ${data.proposal_version}` : 'Not recorded'}</dd></div>
        <div><dt>Campus</dt><dd>{data.campus || 'Not recorded'}</dd></div>
        <div><dt>Implementing unit</dt><dd>{data.unit || 'Not recorded'}</dd></div>
        <div><dt>Annual cycle</dt><dd>{data.annual_cycle || 'Not recorded'}</dd></div>
        <div><dt>Planning alignment</dt><dd>{data.planning_alignment || 'Not recorded'}</dd></div>
      </dl>
    </section>
    {(data.external_agency || data.save_url) && <section className="activities-subview">
      <h3>External agency requirements</h3>
      {data.external_agency && <dl>
        <div><dt>Report due</dt><dd>{data.due_date ? formatDate(data.due_date) : 'Reporting deadline not configured'}</dd></div>
        <div><dt>University calendar</dt><dd>{data.calendar_reference ||
          (data.calendar_configured ? 'Calendar reference not recorded' : 'University calendar not configured')}</dd></div>
        <div><dt>Participant clearances</dt><dd>{data.clearances.join(', ') || 'None recorded'}</dd></div>
      </dl>}
      {data.save_url && <details><summary>Edit clearance and approval references</summary>
        <form className="activities-reference-form" method="post" action={data.save_url} autoComplete="off">
          <input type="hidden" name="csrf_token" value={csrf} />
          <label><input type="checkbox" name="is_external_agency" value="1" defaultChecked={data.external_agency} /> Involves an external agency</label>
          <label>Presidential approval reference<input name="presidential_approval_reference" maxLength={120} defaultValue={data.approval_reference || ''} /></label>
          <label>Presidential approval date<input name="presidential_approval_date" type="date" defaultValue={data.approval_date || ''} /></label>
          <label>Endorsement reference<input name="endorsement_reference" maxLength={120} defaultValue={data.endorsement || ''} /></label>
          <label>Report timing note<textarea name="report_deadline_note" rows={2} maxLength={2000} defaultValue={data.deadline_note || ''} /></label>
          <label>Participant clearance references (one per line)<textarea name="participant_clearance" rows={3} maxLength={2000} defaultValue={data.clearances.join('\n')} /></label>
          <button type="submit" className="activities-button">Save references</button>
        </form>
      </details>}
    </section>}
  </>;
}

type AttendanceData = NonNullable<Selected['detail_data']>;
type AttendanceRow = NonNullable<AttendanceData['registrations']>[number];

const attendanceLabels: Record<string, string> = {
  present: 'Attended', absent: 'Not attended', excused: 'Excused', '': 'Unmarked',
};

function attendanceLabel(row: Pick<AttendanceRow, 'attendance_status' | 'attendance_default'>) {
  return (attendanceLabels[row.attendance_status] || 'Unmarked') + (row.attendance_default ? ' (system default)' : '');
}

function AttendanceRoster({ eventId, data, csrf }: { eventId: number; data: AttendanceData; csrf: string }) {
  const [changes, setChanges] = useState<Record<number, string>>({});
  const rows = data.registrations || [];
  const original = (row: AttendanceRow) => row.attendance_status;
  const value = (row: AttendanceRow) => changes[row.id] ?? original(row);
  const changed = rows.filter(row => value(row) !== original(row));
  const [query, setQuery] = useState(data.roster_q || '');
  const [statusFilter, setStatusFilter] = useState(data.attendance_filter || '');
  const [registration, setRegistration] = useState(data.registration_filter === 'cancelled' ? '' : data.registration_filter || '');
  const [size, setSize] = useState(25);
  const [page, setPage] = useState(1);
  const heading = useRef<HTMLDivElement>(null);
  const term = query.trim().toLowerCase();
  const [kind, setKind] = useState(() => {
    const filter = new URLSearchParams(location.search).get('roster');
    return filter === 'external' || filter === 'psu' ? filter : 'all';
  });
  const filtered = rows.filter(row =>
    (kind === 'external' ? row.kind === 'External participant' : kind === 'psu' ? row.kind === 'PSU volunteer' : true) &&
    (!term || [row.name, row.student_id, row.external_reference, row.email].some(text => text?.toLowerCase().includes(term))) &&
    (!statusFilter || (value(row) || 'unmarked') === statusFilter) &&
    (!registration || row.registration_status.toLowerCase() === registration));
  const pages = Math.max(1, Math.ceil(filtered.length / size));
  const current = Math.min(page, pages);
  const offset = (current - 1) * size;
  const visible = filtered.slice(offset, offset + size);
  const unmarked = filtered.filter(row => !value(row));
  const onPage = visible.filter(row => !value(row));
  function goTo(next: number) {
    setPage(next);
    heading.current?.focus({ preventScroll: true });
    heading.current?.scrollIntoView({ block: 'start' });
  }
  const counts: Record<string, number> = { present: 0, absent: 0, excused: 0, unmarked: 0, ...data.attendance_counts };
  const registered = Object.values(counts).reduce((sum, count) => sum + count, 0);
  for (const row of changed) {
    counts[original(row) || 'unmarked']--;
    counts[value(row)]++;
  }
  const roster = kind === 'external' ? 'External participants' : kind === 'psu' ? 'PSU volunteers' : 'All participants';
  const hiddenChanges = changed.filter(row => !visible.includes(row)).length;
  function markPresent(targets: AttendanceRow[], scope: string) {
    if (!targets.length || !window.confirm(roster + ' — ' + scope + '\nMark ' + targets.length +
      ' unmarked ' + (targets.length === 1 ? 'person' : 'people') +
      ' as attended? Existing marks stay unchanged. Review and save to confirm.')) return;
    const next = { ...changes };
    for (const row of targets) next[row.id] = 'present';
    setChanges(next);
  }
  function markRow(row: AttendanceRow, mark: string) {
    const next = value(row) === mark ? original(row) : mark;
    setChanges({ ...changes, [row.id]: next });
    if (statusFilter && (next || 'unmarked') !== statusFilter) {
      requestAnimationFrame(() => {
        const editor = heading.current;
        const buttons = editor?.querySelectorAll<HTMLButtonElement>('.attendance-rows [data-mark=present]');
        focusStep(buttons?.[visible.indexOf(row)] || buttons?.[0]
          || editor?.querySelector<HTMLButtonElement>('.attendance-save button[type=submit]:enabled')
          || editor?.querySelector<HTMLInputElement>('.attendance-tools input[type=search]'));
      });
    }
  }
  const entries = <ul className="attendance-rows">
    {visible.map(row => {
      const status = value(row);
      return <li key={row.id} data-unmarked={!status}>
        <div><strong>{row.name}</strong><small>{row.kind} · {(row.student_id || row.external_reference) && (row.student_id || row.external_reference) + ' · '}{row.registration_status} · {attendanceLabels[status]}
          {row.attendance_default && ' (system default)'}
          {status !== original(row) ? ' · Unsaved' : row.certificate_eligible && ' · Eligible for certificate'}</small></div>
        {data.can_edit && <div role="group" aria-label={'Attendance for ' + row.name}>
          {['present', 'absent'].map(mark => <button type="button" key={mark} data-mark={mark}
            aria-pressed={status === mark} onClick={() => markRow(row, mark)}>
            {status === mark && <span aria-hidden="true">✓ </span>}{attendanceLabels[mark]}</button>)}
        </div>}
      </li>;
    })}
  </ul>;
  const pager = pages > 1 && <nav className="attendance-pages" aria-label="Roster pages">
    <button type="button" disabled={current === 1} onClick={() => goTo(current - 1)}>Previous</button>
    <span>Page {current} of {pages}</span>
    <button type="button" disabled={current === pages} onClick={() => goTo(current + 1)}>Next</button>
  </nav>;
  return <div className="attendance-editor" tabIndex={-1} ref={heading}>
    <p>Entire roster · PSU and external participants{changed.length > 0 ? ' including unsaved changes' : ''}</p>
    <dl className="attendance-counts" aria-live="polite" aria-atomic="true">
      <div><dt>Registered</dt><dd>{registered}</dd></div>
      <div><dt>Attended</dt><dd>{counts.present}</dd></div>
      <div><dt>Not attended</dt><dd>{counts.absent}</dd></div>
      <div><dt>Unmarked</dt><dd>{counts.unmarked}</dd></div>
      {counts.excused > 0 && <div><dt>Excused</dt><dd>{counts.excused}</dd></div>}
    </dl>
    <p>Eligible for certificates based on saved attendance · {data.summary?.certificate_eligible ?? 0}</p>
    <search className="attendance-tools" aria-label="Filter attendance">
      <label>Participant type<select value={kind} onChange={e => { setKind(e.target.value); setPage(1); }}>
        <option value="all">All participants</option><option value="psu">PSU volunteers</option>
        <option value="external">External participants</option>
      </select></label>
      <label>Name, ID or email
        <input type="search" autoComplete="off" value={query} onChange={e => { setQuery(e.target.value); setPage(1); }} /></label>
      <label>Attendance<select value={statusFilter} onChange={e => { setStatusFilter(e.target.value); setPage(1); }}>
        <option value="">All</option><option value="unmarked">Unmarked</option>
        <option value="present">Attended</option><option value="absent">Not attended</option><option value="excused">Excused</option>
      </select></label>
      <label>Registration<select value={registration} onChange={e => { setRegistration(e.target.value); setPage(1); }}>
        <option value="">All</option><option value="confirmed">Confirmed</option><option value="pending">Pending</option><option value="completed">Completed</option>
      </select></label>
      <label>Rows<select value={size} onChange={e => { setSize(Number(e.target.value)); setPage(1); }}>
        {[10, 25, 50, 100].map(n => <option key={n}>{n}</option>)}
      </select></label>
      <button type="button" aria-pressed={statusFilter === 'unmarked'} onClick={() => {
        setStatusFilter(statusFilter === 'unmarked' ? '' : 'unmarked'); setPage(1);
      }}>Unmarked only</button>
      {(query || statusFilter || registration || kind !== 'all') && <button type="button" onClick={() => {
        setQuery(''); setRegistration(''); setStatusFilter(''); setKind('all'); setPage(1);
      }}>Clear filters</button>}
    </search>
    <p role="status">{visible.length ? (offset + 1) + '–' + (offset + visible.length) + ' of ' + filtered.length : statusFilter === 'unmarked' && !counts.unmarked && registered ? (changed.length ? 'Everyone is marked. Save attendance to keep your changes.' : 'Everyone is marked.') : 'No matching participants.'}</p>
    {!data.can_edit && !changed.length ? <>{entries}{pager}</> :
      <ActionForm action={data.submit_url!} csrf={csrf} label="Save attendance" className="attendance-form"
        hasChanges={changed.length > 0} disabled={!data.can_edit || !changed.length}
        onSaved={() => rememberActivitySave(eventId, 'attendance')}
        saveBar={<><strong>Attendance</strong>
          {data.can_edit && unmarked.length > 0 && <button type="button" className="workflow-next" onClick={() => {
            if (!onPage.length) setPage(Math.floor(filtered.indexOf(unmarked[0]) / size) + 1);
            requestAnimationFrame(() => focusStep(document.querySelector('.attendance-rows [data-unmarked=true] button')));
          }}>Next unmarked participant</button>}
          <span role="status">{changed.length ? changed.length + ' unsaved' : 'No changes'}</span>
          {hiddenChanges > 0 && <span role="status">{hiddenChanges} hidden {hiddenChanges === 1 ? 'change' : 'changes'} will also be saved</span>}
          {changed.length > 0 && <button type="button" onClick={() => setChanges({})}>Undo all</button>}</>}>
        <input type="hidden" name="event_id" value={eventId} />
        <input type="hidden" name="roster" value="all" />
        <input type="hidden" name="attendance_changes" value={JSON.stringify(changed.map(row => [row.id, value(row), original(row)]))} />
        {data.can_edit && <div className="attendance-actions">
          {unmarked.length > 1 && <button type="button" onClick={() => markPresent(unmarked, 'All matching pages')}>
            Mark all {term || statusFilter || registration || kind !== 'all' ? 'matching ' : ''}as attended ({unmarked.length})
          </button>}
          {pages > 1 && onPage.length > 1 && onPage.length < unmarked.length && <button type="button" onClick={() => markPresent(onPage, 'This page only')}>
            Mark unmarked people on this page as attended ({onPage.length})
          </button>}
          <small>{unmarked.length > 1 ? 'Only unmarked participants will change. ' : ''}Check the marks before saving attendance.</small>
        </div>}
        {entries}
        {pager}
      </ActionForm>}
  </div>;
}

type ActivitySaveKind = 'attendance' | 'evidence' | 'activity';
function rememberActivitySave(id: number, kind: ActivitySaveKind) {
  try { sessionStorage.setItem(`psu-activity-save:${id}`, JSON.stringify({ kind, at: Date.now() })); } catch { /* Save remains valid when session storage is unavailable. */ }
}
function takeActivitySave(id: number): ActivitySaveKind | null {
  try {
    const key = `psu-activity-save:${id}`;
    const saved = sessionStorage.getItem(key); sessionStorage.removeItem(key);
    if (!saved) return null;
    const value = JSON.parse(saved);
    return ['attendance', 'evidence', 'activity'].includes(value.kind) && Date.now() - value.at < 300000 ? value.kind : null;
  } catch { return null; }
}


function useAttendanceClock(deadline?: number) {
  const [now, setNow] = useState(Date.now);
  useEffect(() => {
    if (!deadline) return;
    let timer: number;
    function tick() {
      window.clearTimeout(timer);
      const time = Date.now();
      setNow(time);
      const remaining = deadline! - time;
      if (remaining > 0) timer = window.setTimeout(tick, Math.min(remaining, remaining > 60000 ? 30000 : 1000));
    }
    tick();
    document.addEventListener('visibilitychange', tick);
    return () => { window.clearTimeout(timer); document.removeEventListener('visibilitychange', tick); };
  }, [deadline]);
  return deadline ? Math.max(0, deadline - now) : null;
}

function AttendanceReminders({ items, recordUrl }: { items: Item[]; recordUrl: (id: number, detail: string) => string }) {
  const pending = items.filter(({ readiness: r }) => r?.attendance_open && r.attendance_gaps.length && r.deadline);
  const deadline = Math.min(...pending.map(item => item.readiness!.deadline!));
  const remaining = useAttendanceClock(pending.length ? deadline : undefined);
  if (!remaining || remaining > 21600000) return null;
  return <aside className="av-note" aria-label="Attendance reminders">
    <strong role="status">Save missing attendance before midnight Philippine time</strong>
    {pending.filter(item => item.readiness!.deadline === deadline).map(item =>
      <p key={item.id}><a className="ac-action" href={recordUrl(item.id, 'attendance')}>{item.title} · Review attendance</a></p>)}
  </aside>;
}

function timeLeft(ms: number) {
  if (ms <= 60000) return Math.ceil(ms / 1000) + ' sec';
  const minutes = Math.ceil(ms / 60000);
  const days = Math.floor(minutes / 1440);
  const hours = Math.floor(minutes / 60) % 24;
  return [days && days + 'd', hours && hours + 'h', minutes % 60 && minutes % 60 + ' min'].filter(Boolean).join(' ');
}

function ActivityDetailScreen({ selected, detail, csrf, role, detailUrl, backUrl, page, nextActivity }: {
  nextActivity?: { title: string; href: string };
  selected: Selected; detail: string; csrf: string; role: string;
  detailUrl: (detail: string, page?: number) => string; backUrl: string; page: number;
}) {
  const workflow = selected.workflow;
  const stats = selected.summary || { registered: 0, present: 0, uploaded: 0, gaps: 0 };
  const remaining = useAttendanceClock(role === 'coordinator' ? selected.readiness?.deadline : undefined);
  const expired = remaining === 0 && selected.readiness?.attendance_open;
  const data = expired && selected.detail_data
    ? { ...selected.detail_data, can_edit: false, attendance_open: false }
    : selected.detail_data;
  const cancelled = selected.status === 'cancelled';
  const draft = selected.status === 'draft';
  const readiness = expired && selected.readiness?.section === 'attendance'
    ? { ...selected.readiness, action: 'Review attendance' } : selected.readiness;
  const label = activityState(selected);
  const incompleteSchedule = readiness?.published && readiness.schedule === 'unknown';
  const upcoming = readiness?.schedule === 'upcoming' && !readiness.attendance_open;
  const steps = [
    { label: 'Preparation', ok: !!workflow?.reference || !draft, note: workflow?.reference || 'Activity saved' },
    { label: 'Publication', ok: !!readiness?.published, note: cancelled ? 'Not applicable' : draft ? 'Action needed · Check posting requirements' : 'Published to volunteers' },
    { label: 'Attendance', ok: !!readiness?.attendance_complete && !upcoming && !draft && !cancelled && !incompleteSchedule,
      note: cancelled ? 'Not applicable' : incompleteSchedule ? 'Check the schedule first' : upcoming || draft ? 'Upcoming' : readiness?.attendance_complete ? `${stats.present} recorded present · No unrecorded outcomes` : 'Action needed · Attendance outcomes missing' },
    { label: 'Evidence & results', ok: !!readiness?.evidence_complete && !!readiness.ended,
      note: cancelled ? 'Not applicable' : readiness?.section === 'documents' && !readiness.ended ? 'Review corrections' : !readiness?.ended ? 'Upcoming · After the activity' : readiness?.evidence_complete ? 'Required evidence supplied' : 'Action needed · Missing required evidence' },
    { label: 'Report readiness', ok: !!readiness?.ready,
      note: cancelled ? 'Not applicable · Excluded from reporting' : readiness?.ready ? readiness.attendance_open ? 'Ready to draft' : 'Report ready' : !readiness?.ended ? 'Upcoming · After the activity' : 'Action needed · Not report ready' },
  ];
  const tabs: Array<[string, string]> = [['summary', role === 'coordinator' ? 'Summary' : 'Details'], ['participants', 'Participants'],
    ['attendance', 'Attendance'], ['documents', 'Documents'], ['results', 'Results']];

  const [savedAction, setSavedAction] = useState<ActivitySaveKind | null>(() => role === 'coordinator' ? takeActivitySave(selected.id) : null);
  const advanceAfterSave = useRef(savedAction === 'attendance' && detail === 'attendance');
  const firstGap = readiness?.evidence_gaps[0];
  const reportLink = useRef<HTMLAnchorElement>(null);
  function focusEvidence() {
    const review = document.querySelector<HTMLElement>('form.ev-review a, form.ev-batch:not(.ev-review)');
    if (review) return focusStep(review);
    const row = document.querySelector<HTMLElement>('.ev-mov-form[data-blocker="true"]');
    const preview = row?.querySelector<HTMLButtonElement>('[data-preview-upload]');
    if (preview && firstGap?.includes(': verify')) return focusStep(preview);
    const reuse = document.querySelector<HTMLInputElement>('.ev-mov-form input[name=verify_proposal]')?.form?.querySelector('button');
    if (reuse) return focusStep(reuse);
    const batch = document.querySelector<HTMLButtonElement>('.ev-drop button:enabled');
    if (batch && (!row || (firstGap?.includes('required form has no document') && postFileNames.has(row.dataset.evidenceKind || '')))) return focusStep(batch);
    const upload = row?.querySelector<HTMLDetailsElement>('.ev-upload-choice');
    if (upload) upload.open = true;
    const target = upload?.querySelector('summary') || row?.querySelector('button') || row || document.getElementById('ev-mov-title');
    target?.focus({preventScroll: true});
    target?.scrollIntoView({block: 'center'});
  }
  useEffect(() => {
    if (role !== 'coordinator' || cancelled || !selected.detail_data) return;
    const advance = advanceAfterSave.current;
    advanceAfterSave.current = false;
    if (advance && detail === 'attendance' && readiness?.section === 'documents') {
      rememberActivitySave(selected.id, 'attendance');
      location.replace(detailUrl('documents'));
      return;
    }
    if (detail === 'attendance' && !savedAction) {
      const frame = requestAnimationFrame(() => focusStep(document.querySelector('.attendance-rows [data-unmarked=true] button')));
      return () => cancelAnimationFrame(frame);
    }
    if (detail !== 'documents' || new URLSearchParams(location.search).has('evidence')) return;
    if (readiness?.ready && reportLink.current && !selected.detail_data.evidence_decisions?.some(row =>
      row.document && (!row.document.verified_at || row.document.correction_requested_at))) {
      const frame = requestAnimationFrame(() => focusStep(reportLink.current));
      return () => cancelAnimationFrame(frame);
    }
    if (!firstGap && !document.querySelector('.ev-drop button:enabled, .ev-review, .ev-mov-form input[name=verify_proposal]')) return;
    const frame = requestAnimationFrame(focusEvidence);
    return () => cancelAnimationFrame(frame);
  }, [detail, selected.id, selected.detail_data, firstGap, readiness?.ready]);
  const nextIncomplete = readiness?.needs_action && !cancelled ? ({ summary: draft ? 'Publication' : 'Preparation', participants: 'Publication', attendance: 'Attendance', documents: 'Evidence & results', results: 'Report readiness' } as Record<string, string>)[readiness.section] : null;
  const metrics = [
    { label: 'Advance registrations', value: stats.registered, note: 'Separate from recorded presence' },
    { label: 'Recorded present', value: stats.present, note: cancelled ? 'Not applicable (cancelled)' : role === 'coordinator' && (upcoming || draft) ? 'Not yet recorded' : 'Physical presence only' },
    { label: 'Evidence files', value: stats.uploaded, note: role === 'coordinator' ? 'Required files checked in Documents' : 'Uploaded to this activity' },
    { label: 'Outstanding requirements', value: readiness?.gaps ?? stats.gaps, note: cancelled ? 'Not applicable' : (role === 'coordinator' ? readableRequirement(readiness?.blocker || 'Attendance and evidence gaps') : readiness?.blocker || 'Attendance and evidence gaps') },
  ];
  const publicationChecks = [
    { label: 'Schedule & Philippine time (UTC+8) configured', ok: !!selected.date && !!selected.end_date },
    { label: `Maximum volunteers (${selected.slots}) configured`, ok: selected.slots > 0 },
    { label: 'Implementing unit assigned', ok: !!(readiness?.unit || selected.department) },
    { label: workflow?.publish_url ? 'Publication prerequisites passed' : 'Linked approval and publication prerequisites', ok: !!workflow?.publish_url },
  ];
  return <div className={`av-screen${role === 'coordinator' ? ' av-inline-refined' : ''}`}>
    <header className="av-head">
      <div className="av-head-top"><a href={backUrl}>{role === 'coordinator' ? '← Close activity details' : '← Back to activities'}</a>
        <span className="av-ref">{workflow?.reference || `Activity #${selected.id}`}</span>
        <span className={`av-badge av-badge--${role === 'coordinator' ? cancelled ? 'muted' : draft ? 'info' : readiness?.ready ? 'success' : 'warning' : cancelled ? 'danger' : draft ? 'warning' : 'success'}`}>{label}</span>
        {role === 'coordinator' && <small className="av-filter-context">List filter preserved: {new URL(location.href).searchParams.get('year') || root?.dataset.defaultYear} · {new URL(location.href).searchParams.get('queue') === 'needs-action' ? 'Needs action' : new URL(location.href).searchParams.get('queue') === 'report-ready' ? 'Report ready' : new URL(location.href).searchParams.get('queue') === 'cancelled' ? 'Cancelled' : 'All activities'}</small>}
        {role === 'director' && <span className="av-badge av-badge--outline">Read-only</span>}
      </div>
      <h2>{selected.title}</h2>
      <p>{selected.campus || 'Assigned campus'} · {readiness?.unit || selected.department || 'Unit not recorded'} · {role === 'coordinator' ? formatSchedule(selected.date, selected.end_date) : <>{selected.date
        ? formatDateTime(selected.date) : 'Schedule not recorded'}{selected.end_date
        ? ` – ${formatDateTime(selected.end_date)}` : ''}</>}</p>
    </header>
    {role === 'coordinator' && savedAction && <section className="av-save-confirmation" role="status" aria-live="polite"><span aria-hidden="true">✓</span><div><strong>{savedAction === 'attendance' ? `Attendance saved — ${stats.present} recorded present for ${readiness?.reference || `Activity #${selected.id}`}.` : savedAction === 'evidence' ? `Evidence saved for ${readiness?.reference || `Activity #${selected.id}`}.` : `Activity changes saved for ${readiness?.reference || `Activity #${selected.id}`}.`}</strong><p>{savedAction === 'attendance' ? 'Record impact separately from attendance. ' : ''}{readiness?.ready ? readiness.report_note : `${readableRequirement(readiness?.blocker || 'Review the remaining requirements.')}`}</p></div><button type="button" className="ac-button ac-button--quiet" onClick={() => setSavedAction(null)}>Dismiss</button></section>}
    <ol className="av-steps" aria-label="Activity lifecycle">{steps.map(step => <li key={step.label}
      className={step.ok && (!cancelled || role === 'coordinator' && step.label === 'Preparation') ? 'is-ok' : role === 'coordinator' && !cancelled && step.label === nextIncomplete ? 'is-action-needed' : 'is-upcoming'}><span aria-hidden="true">{!cancelled && step.ok ? '✓' : '○'}</span>
      <div><p>{step.label}</p>{role === 'coordinator' && <strong className="av-step-state">{cancelled && step.label !== 'Preparation' ? 'Not applicable' : step.ok ? 'Complete' : step.label === nextIncomplete ? 'Next incomplete' : step.label === 'Report readiness' && readiness?.ended ? 'Blocked' : step.note.startsWith('Action needed') ? 'Action needed' : step.label === 'Preparation' ? 'Needs attention' : 'Upcoming'}</strong>}<span>{role === 'coordinator' ? step.label === 'Report readiness' && readiness?.ended && !readiness.ready && !cancelled ? 'Waiting on required readiness checks' : readableRequirement(step.note.replace(/^(Action needed|Upcoming) · /, '')) : step.note}</span></div></li>)}</ol>
    <nav className="av-tabs" aria-label="Activity views">{tabs.map(([key, labelText]) =>
      <a key={key} href={detailUrl(key)} aria-current={detail === key ? 'page' : undefined}>{labelText}{role === 'coordinator' && key === 'participants' && <span className="av-tab-count">{stats.registered}</span>}{role === 'coordinator' && key === 'attendance' && <span className="av-tab-count av-tab-count--complete">{stats.present}</span>}{role === 'coordinator' && key === 'documents' && !cancelled && ((readiness?.evidence_gaps.length || 0) > 0 || stats.uploaded > 0) && <span className={`av-tab-count${readiness?.evidence_gaps.length ? ' av-tab-count--warning' : ' av-tab-count--complete'}`}>{readiness?.evidence_gaps.length ? `${readiness.evidence_gaps.length} pending` : stats.uploaded}</span>}</a>)}
    </nav>
    {role === 'coordinator' && <div className="av-metrics">{metrics.map(item => <div key={item.label} className="av-metric">
      <span>{item.label}</span><strong>{item.value}</strong><small>{item.note}</small></div>)}</div>}
    {role === 'coordinator' && readiness && <section className={`av-next-action${readiness.needs_action ? ' is-attention' : ''}`}>
      <div><div className="av-next-heading"><h3>{readiness.needs_action ? 'Next action' : 'Current status'}</h3><span className={`av-badge av-badge--${readiness.needs_action ? 'warning' : 'info'}`}>{nextIncomplete ? `Next incomplete: ${nextIncomplete}` : cancelled ? 'Read-only cancellation record' : readiness.ready ? readiness.attendance_open ? 'Ready to draft' : 'Report readiness checks passed' : 'Activity schedule'}</span></div><p>{readiness.needs_action ? 'Needs attention. ' : ''}{cancelled ? readiness.cancellation_reason || 'Cancelled activity · Excluded from reporting' : readableRequirement(readiness.blocker)}</p>{cancelled && <p className="av-task-note">Cancelled activities cannot be published, edited, or included in campus reports.</p>}</div>
      {!cancelled && readiness.published && !readiness.ended && (detail === 'summary' || detail === 'documents') &&
        <a className="ac-button ac-button--quiet" href={`/opportunities/${selected.id}`}>View volunteer listing</a>}
      {!cancelled && readiness.ended && readiness.section === 'attendance' && readiness.evidence_gaps.length > 0 && detail !== 'documents' &&
        <a className="ac-button ac-button--quiet" href={detailUrl('documents')}>Review evidence ({readiness.evidence_gaps.length})</a>}
      {!cancelled && readiness.published && !readiness.ended && (detail === 'summary' || detail === 'documents') &&
        readiness.section !== 'participants' && !readiness.report_url &&
        <a className={readiness.needs_action ? 'ac-button ac-button--quiet' : 'ac-button'}
          href={detailUrl('participants')}>Manage registrations</a>}
      {!cancelled && readiness.report_url ? <a ref={reportLink} className="ac-button" href={readiness.report_url}>{readiness.report_label}</a>
        : !cancelled && detail !== readiness.section && <a className="ac-button" href={detailUrl(readiness.section)}>{readiness.action}</a>}
      {!cancelled && readiness.ready && nextActivity &&
        <a className="ac-button ac-button--quiet av-next-pending" href={nextActivity.href}>
          Next pending activity · {nextActivity.title}
        </a>}
      {!cancelled && detail === 'documents' && readiness.needs_action && readiness.section === 'documents' && <button className="ac-button" type="button" onClick={focusEvidence}>Go to required documents</button>}
      {draft && !cancelled && workflow && detail === 'summary' && <div className="av-preview-action">
        <a href={`#publication-checks-${selected.id}`}>Check posting requirements</a>
        {workflow.publish_url ? <form method="post" action={workflow.publish_url} className="av-inline-form"><input type="hidden" name="csrf_token" value={csrf} /><button className="av-primary" type="submit">Post activity for volunteers</button></form> : <button className="av-primary" disabled>Post activity for volunteers</button>}
      </div>}
    </section>}

    {detail === 'summary' && <div className="av-tab">
      {role !== 'coordinator' && <div className="av-metrics">{metrics.map(item => <div key={item.label} className="av-metric">
        <span>{item.label}</span><strong>{item.value}</strong><small>{item.note}</small></div>)}</div>}
      <section className="av-card av-record-card">
        {draft && role === 'coordinator' ? <><h3>Public posting preview</h3>
          <h4>{selected.title}</h4><p>{selected.campus}</p></> : <h3>Record details</h3>}
        <p>{selected.description || 'No description recorded.'}</p>
        <dl className="av-kv">
          {!draft && <div><dt>Status</dt><dd>{label}</dd></div>}
          <div><dt>Schedule</dt><dd>{role === 'coordinator' ? formatSchedule(selected.date, selected.end_date) : <>{selected.date ? formatDateTime(selected.date) : 'Not recorded'}{selected.end_date ? ` – ${formatDateTime(selected.end_date)}` : ''}</>}</dd></div>
          <div><dt>Location</dt><dd>{selected.location || 'Not recorded'}</dd></div>
          <div><dt>Maximum volunteers</dt><dd>{selected.slots}</dd></div>
          {draft && !!workflow?.edit?.selected_skills.length && <div><dt>Required skills</dt>
            <dd>{workflow.edit.selected_skills.join(', ')}</dd></div>}
          <div><dt>Category</dt><dd>{selected.category || 'Not recorded'}</dd></div>
          <div><dt>{role === 'coordinator' ? 'Implementing unit' : 'Department'}</dt><dd>{readiness?.unit || selected.department || 'Not recorded'}</dd></div>
        </dl>
        {role === 'coordinator' && cancelled && <section className="av-cancellation"><div className="av-card-head"><h3>Read-only cancellation details</h3><span className="av-badge av-badge--muted">Cancelled · Read-only</span></div><p>{readiness?.cancellation_reason || 'Cancellation reason not recorded.'}</p>{readiness?.cancelled_at && <p>Recorded {formatDateTime(readiness.cancelled_at)}</p>}<p>Cancelled activities are excluded from reporting.</p></section>}
        {role === 'coordinator' && workflow && draft && !cancelled && <section className="av-publication"><div className="av-card-head"><div><h3 id={`publication-checks-${selected.id}`} tabIndex={-1}>Requirements before posting</h3><p>All checks must pass before publishing this activity to volunteers.</p></div>
        </div><ul className="av-publication-checks">{publicationChecks.map(check => <li key={check.label} className={check.ok ? 'is-ok' : ''}><span aria-hidden="true">{check.ok ? '✓' : '○'}</span> {check.label}</li>)}</ul>
          {workflow.publish_blockers.length > 0 && <ul className="av-publication-blockers">{workflow.publish_blockers.map(blocker => <li key={blocker}>{blocker}</li>)}</ul>}
        </section>}
      </section>
      {role !== 'coordinator' && cancelled && <section className="av-card"><h3>Read-only cancellation details</h3><p>{readiness?.cancellation_reason || 'Cancellation reason not recorded.'}</p>
        {readiness?.cancelled_at && <p>Recorded {formatDateTime(readiness.cancelled_at)}</p>}<p>Cancelled activities are excluded from reporting.</p></section>}
      {role !== 'coordinator' && workflow && draft && !cancelled && <section className="av-card"><h3>Requirements before posting</h3>
        {workflow.publish_blockers.length ? <ul>{workflow.publish_blockers.map(blocker => <li key={blocker}>{blocker}</li>)}</ul> : <p>{workflow.publish_url ? 'Publication prerequisites passed. Review the preview before publishing.' : 'Publication is unavailable. Review the activity preparation and linked proposal.'}</p>}
        {!workflow.publish_url && <button className="av-primary" disabled>Post activity for volunteers</button>}
      </section>}
      {!cancelled && workflow?.preparation && <details className="av-card"><summary>Additional preparation &amp; clearance records</summary><ActivityPreparation data={workflow.preparation} csrf={csrf} /></details>}
      {workflow?.edit && (role === 'coordinator' ? <CoordinatorActivityEdit key={selected.id} data={workflow.edit} csrf={csrf} reference={workflow.reference || `ACT-${selected.id}`} status={label} /> : !cancelled && <ActivityEdit data={workflow.edit} csrf={csrf} />)}
      {role !== 'coordinator' && workflow?.publish_url && <form method="post" action={workflow.publish_url} className="av-inline-form">
        <input type="hidden" name="csrf_token" value={csrf} />
        <button className="av-primary" type="submit">Post activity for volunteers</button>
      </form>}
      {workflow?.cancel_url && <details className="av-card"><summary>Cancel activity</summary>
        <form method="post" action={workflow.cancel_url} className="av-inline-form">
          <input type="hidden" name="csrf_token" value={csrf} />
          <label>Cancellation reason<textarea name="reason" required minLength={3} maxLength={2000} rows={3} /></label>
          <button className="av-primary" type="submit">Cancel activity</button>
        </form>
      </details>}
    </div>}

    {(detail === 'participants' || detail === 'attendance') && <div className="av-tab av-roster">
      {role !== 'coordinator' && <div className="av-metrics">{metrics.slice(0, 2).map(item => <div key={item.label} className="av-metric">
        <span>{item.label}</span><strong>{item.value}</strong><small>{item.note}</small></div>)}
        {detail === 'participants' && <div className="av-metric"><span>External participants</span>
          <strong>{data?.summary?.external || 0}</strong><small>Included in advance registrations</small></div>}</div>}
      {detail === 'participants' && role === 'coordinator' && <div className="av-note">{data?.attendance_open
        ? 'Attendance is open. Record attendance separately from registration.'
        : attendanceHours}</div>}
      {data?.aggregate_only && <section className="av-card">
        <h3>Participation summary</h3>
        <p>Totals include PSU volunteers and external participants. Individual records are restricted.</p>
        <dl className="av-kv">
          <div><dt>Eligible for certificates</dt><dd>{data.summary?.certificate_eligible ?? 0}</dd></div>
          {detail === 'attendance' && ['absent', 'excused', 'unmarked'].map(mark =>
            <div key={mark}><dt>{attendanceLabels[mark] || 'Unmarked'}</dt><dd>{data.attendance_counts?.[mark] || 0}</dd></div>)}
        </dl>
      </section>}
      {detail === 'attendance' && remaining !== null && remaining > 0 &&
        <div className="av-note">
          <strong>Attendance {readiness?.attendance_open ? 'closes' : 'opens'} in <span role="timer">{timeLeft(remaining)}</span></strong>
          {readiness?.attendance_open && remaining <= 3600000 && readiness.attendance_gaps.length > 0 &&
            <p role="status">Save outstanding attendance before midnight Philippine time.</p>}
        </div>}
      {detail === 'attendance' && expired &&
        <p role="status" className="av-note">Attendance has closed. Any unsaved changes are visible only on this page.</p>}
      {detail === 'attendance' && role === 'coordinator' && data?.attendance_open === false && remaining === null &&
        <p className="av-note" role="status">Attendance is read-only. {attendanceHours}</p>}

      {detail === 'participants' && role === 'coordinator' && <search><form method="get" action={location.pathname}
        className="av-roster-filters" aria-label="Filter roster">
        {Array.from(new URL(location.href).searchParams.entries()).filter(([key]) =>
          !['roster_q', 'volunteer_search', 'attendance_status', 'registration_status', 'detail_page'].includes(key)).map(([key, value]) =>
          <input key={key} type="hidden" name={key} value={value} />)}
        <label>Search roster<input type="search" name="roster_q" defaultValue={data?.roster_q || ''}
          maxLength={200} autoComplete="off" /></label>
        <label>Attendance<select name="attendance_status" defaultValue={data?.attendance_filter || ''}>
          <option value="">All</option><option value="unmarked">Not marked</option>
          <option value="present">Attended</option><option value="absent">Not Attended</option>
          <option value="excused">Excused</option>
        </select></label>
        <label>Registration<select name="registration_status" defaultValue={data?.registration_filter || ''}>
          <option value="">All</option><option value="pending">Pending</option>
          <option value="confirmed">Confirmed</option><option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select></label>
        <button className="av-primary av-secondary" type="submit">Apply filters</button>
        {(data?.roster_q || data?.attendance_filter || data?.registration_filter) && <a href={(() => {
          const next = new URL(location.href);
          ['roster_q', 'volunteer_search', 'attendance_status', 'registration_status', 'detail_page'].forEach(key => next.searchParams.delete(key));
          return next.toString();
        })()}>Clear filters</a>}
      </form></search>}
      {data && !data.aggregate_only && <>
      <section className="av-card"><div className="av-card-head"><div><h3>{detail === 'attendance' ? 'Attendance roster' : 'Participant roster'}</h3>
        {detail === 'participants' && <p>{(data?.registrations || []).length} shown of {data?.total || 0} registration records · {data?.summary?.external || 0} external participants.</p>}</div>
        {detail === 'participants' && data?.external_form && <ExternalRegistration data={data.external_form} csrf={csrf} />}</div>
        {detail === 'attendance' && data?.submit_url ? <AttendanceRoster
          key={JSON.stringify([selected.id, data.external_attendance, data.page, data.roster_q, data.attendance_filter, data.registration_filter])}
          eventId={selected.id} data={data} csrf={csrf} /> : <div className="av-table-wrap" tabIndex={0} role="region" aria-label="Participants"><table>
          <thead><tr><th scope="col">Participant</th><th scope="col">Account type</th><th scope="col">Registration</th><th scope="col">Attendance</th></tr></thead>
          <tbody>{(data?.registrations || []).map(row => <tr key={row.id}><th scope="row">{row.name}<span className="activities-subtext">{row.email || ''}</span></th>
            <td><span className="av-roster-badge">{row.kind}</span></td><td>{row.registration_status}{row.registered_at && <small className="activities-subtext">{formatDate(row.registered_at)}</small>}</td>
            <td><span className="av-roster-badge">{attendanceLabel(row)}</span>
              {row.certificate_eligible && <small className="activities-subtext">Eligible for certificate</small>}</td></tr>)}</tbody>
        </table></div>}
        {detail === 'participants' && !data?.registrations?.length && <p role="status">No roster entries match these filters.</p>}
        {detail === 'participants' && <p>Advance registration does not create attendance.</p>}
      </section>
      <DetailPager detail={detail} page={data?.page || page} pages={data?.pages || 1} />
      </>}
      {detail === 'participants' && role === 'coordinator' && <div className="av-participant-summary">
        <section className="av-card"><h3>Registration summary</h3><dl className="av-kv">
          <div><dt>Advance registrations</dt><dd>{data?.summary?.registered || 0} total · {data?.summary?.external || 0} external</dd></div>
          <div><dt>Attended</dt><dd>{data?.summary?.present || 0} recorded</dd></div>
          <div><dt>Eligible for certificates</dt><dd>{data?.summary?.certificate_eligible ?? 0}</dd></div>
          <div><dt>Venue</dt><dd>{selected.location || 'Not recorded'}</dd></div>
        </dl></section>
        <section className="av-card"><h3>Attendance rules</h3><p>{attendanceHours} Registration alone does not mark someone Attended.</p></section>
      </div>}
    </div>}

    {detail === 'documents' && <EvidenceScreen key={selected.id} selected={selected} csrf={csrf} role={role}
      detailUrl={detailUrl} onSaved={role === 'coordinator' ? () => rememberActivitySave(selected.id, 'evidence') : undefined} />}

    {detail === 'results' && <div className="av-tab"><section className="av-card"><div className="av-card-head"><div className="av-results-heading"><h3 id={`activity-readiness-${selected.id}`} tabIndex={-1}>Results &amp; report readiness</h3><span className={`av-badge av-badge--${readiness?.ready ? 'success' : cancelled ? 'muted' : 'warning'}`}>{cancelled ? 'Not applicable' : readiness?.ready ? 'Report ready' : 'Needs attention'}</span></div>{role === 'coordinator' && data?.results?.[0] && <a className="ac-button" href={data.results[0].url}>Open campus report</a>}</div>
      {(role !== 'coordinator' || cancelled || !readiness?.ready) && <p><strong>{cancelled ? 'Not applicable — cancelled' : readiness?.ready ? 'Report ready' : 'Not report ready'}</strong></p>}
      <p>{cancelled ? 'This activity is excluded from campus reporting.' : readiness?.ready ? 'Eligible for campus-report inclusion. Readiness does not mean inclusion, endorsement, or institutional approval.' : 'Complete the missing checks before campus-report inclusion.'}</p>
      {!cancelled && readiness && <ul className="av-readiness-checks">{[
        { label: 'Activity has ended', ok: readiness.ended, section: 'summary' },
        { label: 'Publication requirement satisfied', ok: readiness.published, section: 'summary' },
        { label: 'Attendance outcomes complete', ok: readiness.attendance_complete, section: 'attendance' },
        { label: 'Required evidence supplied', ok: readiness.evidence_complete, section: 'documents' },
      ].map(check => <li key={check.label} className={check.ok ? 'is-ok' : ''}><span>{check.ok ? '✓' : '○'} {check.label}</span>
        {check.ok ? <span>Satisfied</span> : <a href={detailUrl(check.section)}>Review {check.section === 'summary' ? 'details' : check.section}</a>}</li>)}</ul>}
      <h3>Linked campus reports</h3>
      {(data?.results || []).length ? <ul className="av-list">{(data?.results || []).map((row, index) =>
        <li key={`${row.reference}-${row.version}-${index}`}><span><strong>{row.reference} v{row.version} · {row.status}</strong>
          <small>{row.category} · {row.conducted ? 'Conducted' : 'Not conducted'} · {row.participated ? 'Participation recorded' : 'No participation recorded'} · Beneficiaries: {row.beneficiary_encounters ?? 'Not recorded'}</small></span>
          <a href={row.url}>Open report version</a></li>)}</ul> : <p>No report results include this activity.</p>}
    </section><DetailPager detail="results" page={data?.page || page} pages={data?.pages || 1} /></div>}
    {role === 'coordinator' && readiness && <section className={`av-report-handoff${readiness.ready && workflow?.report_preparation_url ? ' is-ready' : ''}`} aria-label="Prepare the activity report"><div><div className="av-next-heading"><h3>Prepare the activity report</h3><span className={`av-badge av-badge--${readiness.ready ? 'success' : cancelled ? 'muted' : 'warning'}`}>{cancelled ? 'Not applicable' : readiness.ready ? 'Evidence complete' : !readiness.ended ? 'After the activity' : 'Blocked'}</span></div><p>{cancelled ? 'Cancelled activities are excluded from campus reports.' : readiness.ready ? readiness.report_note : !readiness.ended ? 'After the activity ends, check attendance and upload the required documents.' : `Before preparing the report, check the following. ${readableRequirement(readiness.blocker)}`}</p></div>{readiness.ready && workflow?.report_preparation_url ? <a className="ac-button" href={workflow.report_preparation_url}>{readiness.report_label}</a> : !cancelled && readiness.ended && readiness.needs_action && detail !== readiness.section &&
      <a className="ac-button ac-button--quiet" href={detailUrl(readiness.section)}>{readiness.section === 'documents' ? 'Review required documents' : readiness.action}</a>}</section>}
    {role === 'coordinator' && readiness?.proposal && <section className="av-proposal-context"><h3>Approved proposal</h3><dl className="av-kv">
      <div><dt>Proposal reference &amp; version</dt><dd>{readiness.proposal} · Version {readiness.proposal_version}</dd></div>
      <div><dt>Campus &amp; implementing unit</dt><dd>{selected.campus || 'Assigned campus'} · {readiness.unit || 'Not recorded'}</dd></div>
      <div><dt>Annual cycle</dt><dd>{readiness.annual_cycle || 'Not recorded'}</dd></div>
    </dl></section>}
  </div>;
}


function evidenceReviewState(row: { document: { verified_at?: string | null;
  replaces_milestone_id?: number; correction_requested_at?: string | null; correction_reason?: string | null } | null }) {
  if (row.document?.correction_requested_at) {
    return `Correction requested · ${row.document.correction_reason || 'Reason not recorded'}`;
  }
  if (row.document?.replaces_milestone_id && !row.document.verified_at) return 'Replacement awaiting verification';
  return row.document?.verified_at ? 'Verified' : 'Uploaded';
}

const postFileNames = new Map([
  ['post_evaluation', /\b(?:(?:post (?:activity )?|volunteer )evaluation|f2|form 1 2)\b/],
  ['terminal_report', /\b(?:terminal report|f4|form 1 4)\b/],
  ['client_survey', /\b(?:client (?:satisfaction )?survey|f5|form 1 5)\b/],
]);

function EvidenceScreen({ selected, csrf, role, detailUrl, onSaved }: {
  selected: Selected; csrf: string; role: string;
  detailUrl: (detail: string) => string; onSaved?: () => void;
}) {
  const data = selected.detail_data;
  const [tab, setTab] = useState<'movs' | 'attendance' | 'participants' | 'details'>('movs');
  const [query, setQuery] = useState('');
  const [pending, setPending] = useState<Record<string, File>>({});
  const [unassigned, setUnassigned] = useState<File[]>([]);
  const [batchWarning, setBatchWarning] = useState('');
  const batchPicker = useRef<HTMLInputElement>(null);
  const [saving, setSaving] = useState(false);
  const savingFiles = useRef(false);
  const [firstTerminalUploaded, setFirstTerminalUploaded] = useState(false);
  const [saved, setSaved] = useState<string[]>([]);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const count = Object.keys(pending).length;
  const target = new URLSearchParams(location.search).get('evidence');
  useEffect(() => {
    if (!data || !target) return;
    const row = document.querySelector<HTMLElement>(`[data-evidence-kind="${CSS.escape(target)}"]`);
    if (!row) return;
    const choice = row.querySelector('details');
    if (choice && data.evidence_decisions?.find(item => item.kind === target)?.document?.correction_requested_at)
      choice.open = true;
    const frame = requestAnimationFrame(() => {
      const reuse = row.querySelector<HTMLInputElement>('input[name=verify_proposal]')?.form?.querySelector('button');
      focusStep(reuse || row);
    });
    return () => cancelAnimationFrame(frame);
  }, [data, target]);

  function choose(kind: string, file?: File) {
    setPending(previous => {
      const next = {...previous};
      if (file) next[kind] = file;
      else delete next[kind];
      return next;
    });
    setErrors(previous => ({...previous, [kind]: ''}));
  }

  const previewUploadId = useRef<number | null>(null);
  const firstTerminalFile = useRef<File | null>(null);
  const uploadForm = useRef<HTMLFormElement>(null);
  const hasStagedFiles = count + unassigned.length > 0;
  const wasStaged = useRef(false);
  useEffect(() => {
    const cleared = wasStaged.current && !hasStagedFiles;
    wasStaged.current = hasStagedFiles;
    if (cleared && !saving && !saved.length) {
      const picker = batchPicker.current?.parentElement?.querySelector<HTMLButtonElement>('button:enabled');
      focusStep(picker);
    }
  }, [hasStagedFiles, saving, saved.length]);
  const previewKey = `activity-upload-preview-${selected.id}`;
  function reloadDocuments() {
    if (uploadForm.current) {
      uploadForm.current.dataset.inlineDirty = 'false';
      uploadForm.current.removeAttribute('aria-busy');
    }
    if (previewUploadId.current) {
      try { sessionStorage.setItem(previewKey, String(previewUploadId.current)); }
      catch { /* View Document remains available when storage is blocked. */ }
    }
    onSaved?.();
    window.location.reload();
  }
  async function saveFiles(files: Record<string, File>, keepStaged = false) {
    if (savingFiles.current || !data?.upload_url) return;
    savingFiles.current = true;
    setSaving(true);
    let failed = false;
    for (const [kind, file] of Object.entries(files)) {
      const body = new FormData();
      body.set('csrf_token', csrf);
      body.set('category', kind);
      if (kind !== 'photo') body.set('evidence_kind', kind);
      if (file === firstTerminalFile.current) body.set('first_terminal_document', '1');
      body.set('file', file);
      try {
        const response = await fetch(data.upload_url, {method: 'POST', body, headers: {Accept: 'application/json'}});
        const result = await response.json();
        if (!response.ok || !result.redirect_url)
          throw new Error(result.errors?.file || 'Check the file and try again.');
        const original = data.evidence_decisions?.find(row => row.kind === kind)?.document;
        const terminalReport = kind === 'terminal_report' && ended && /\.(pdf|docx)$/i.test(file.name);
        if ((original?.correction_requested_at || (terminalReport && Object.keys(files).length === 1)) && result.milestone_id)
          previewUploadId.current ??= result.milestone_id;
        if (file === firstTerminalFile.current) setFirstTerminalUploaded(true);
        choose(kind);
        setSaved(previous => [...previous, file.name]);
      } catch (error) {
        failed = true;
        setErrors(previous => ({...previous, [kind]: error instanceof Error && !(error instanceof SyntaxError)
          ? error.message : 'Could not confirm upload. Check your connection and retry.'}));
      }
    }
    if (failed || keepStaged) {
      savingFiles.current = false;
      setSaving(false);
      return;
    }
    reloadDocuments();
  }
  function fileChoice(kind: string, label: string, uploadFirstTerminal = false) {
    return <input name="file" type="file" disabled={saving} aria-label={label}
      accept={kind === 'photo' ? 'image/jpeg,image/png,image/webp' : '.jpg,.jpeg,.png,.webp,.pdf,.docx'}
      capture={kind === 'photo' ? 'environment' : undefined}
      onChange={event => {
        const file = event.currentTarget.files?.[0];
        event.currentTarget.value = '';
        if (!file || savingFiles.current) return;
        choose(kind, file);
        if (uploadFirstTerminal && /\.(pdf|docx)$/i.test(file.name)) {
          firstTerminalFile.current = file;
          void saveFiles({ [kind]: file }, Object.keys(pending).some(staged => staged !== kind));
        }
      }} />;
  }
  const [previewDocument, setPreviewDocument] = useState<{ title: string; filename: string; url: string;
    kind: string; milestoneId: number; verifyUrl: string; canVerify: boolean;
    draftOption?: QuarterlyDraftOption | null; verifiedAt?: string | null } | null>(null);
  const draftOption = previewDocument?.draftOption;
  const [naKind, setNaKind] = useState<string | null>(null);
  const naDialogRef = useRef<HTMLDialogElement>(null);
  const [correctionKind, setCorrectionKind] = useState<string | null>(null);
  const correctionDialogRef = useRef<HTMLDialogElement>(null);
  const previewDialogRef = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    if (!data || role !== 'coordinator') return;
    let id: number;
    try {
      id = Number(sessionStorage.getItem(previewKey));
      sessionStorage.removeItem(previewKey);
    } catch { return; }
    if (!id) return;
    const row = data.evidence_decisions?.find(item => item.document?.milestone_id === id);
    if (!row?.can_verify || row.document?.verified_at) return;
    document.querySelector<HTMLButtonElement>(`button[data-preview-upload="${id}"]`)?.click();
  }, [data, previewKey, role]);
  if (!data) return <p className="activities-empty" role="status">Loading activity details…</p>;

  const ended = data.documents_locked ?? Boolean(selected.readiness?.ended);
  const canEdit = role === 'coordinator' && selected.status !== 'cancelled' && !ended;
  const canUpload = role === 'coordinator' && selected.status !== 'cancelled';
  const decisions = [...(data.evidence_decisions || [])];
  if (canUpload && selected.status === 'approved') {
    const complete = (row: typeof decisions[number]) =>
      Number(row.status === 'not_applicable' || (!!row.document?.verified_at && !row.document.correction_requested_at));
    decisions.sort((a, b) => complete(a) - complete(b));
  }
  const postRows = canUpload && selected.status === 'approved'
    ? (data.evidence_decisions || []).filter(row => postFileNames.has(row.kind) && row.status === 'required') : [];
  const missing = postRows.filter(row => !row.document && !(row.kind === 'terminal_report' && firstTerminalUploaded));
  const reviews = postRows.filter(row => row.can_verify && row.verify_url && row.document?.milestone_id &&
    row.document.download_url && !row.document.verified_at && !row.document.correction_requested_at);
  const primary = reviews.find(row => row.kind === 'terminal_report') || reviews[0];

  function stageBatch(files: File[]) {
    if (!files.length || savingFiles.current || saved.length) return;
    const matched: Record<string, File> = {};
    const duplicates = new Set<string>();
    const matches = files.map(file => {
      const name = file.name.toLowerCase().replace(/\.[^.]+$/, '').replace(/[^a-z0-9]+/g, ' ');
      const kinds = [...postFileNames].filter(([, pattern]) => pattern.test(name));
      return kinds.length === 1 ? kinds[0][0] : undefined;
    });
    const unresolved = files.filter((file, index) => {
      const kind = matches[index];
      if (kind && (pending[kind] || matches.indexOf(kind) !== matches.lastIndexOf(kind) ||
          !missing.some(row => row.kind === kind))) {
        duplicates.add(evidenceLabel(kind));
        return true;
      }
      if (!kind) return true;
      matched[kind] = file;
      choose(kind, file);
      return false;
    });
    setUnassigned(previous => [...previous, ...unresolved]);
    setBatchWarning(duplicates.size ? 'Multiple files for ' + [...duplicates].join(', ') + '. Choose one per form.' : '');
    const clearNames = files.every(file =>
      /\.(pdf|docx)$/i.test(file.name) && file.size > 0 &&
      /\b(volunteer evaluation|post (activity )?evaluation|client (satisfaction )?survey|terminal report)\b/i
        .test(file.name.replace(/[^a-z0-9]+/gi, ' ')));
    if (clearNames && !count && !unassigned.length && !unresolved.length) {
      void saveFiles(matched);
    }
    requestAnimationFrame(() => focusStep(uploadForm.current));
  }
  const canReview = (role === 'director' || role === 'admin') && selected.status !== 'cancelled' && !ended;
  const EvidenceContext = role === 'coordinator' ? 'details' : 'div';
  const UploadSection = role === 'coordinator' ? 'details' : 'section';
  const ResultsSection = role === 'coordinator' ? 'details' : 'div';
  const workflow = selected.workflow;
  const summary = data.attendance_summary;
  const docs = data.documents || [];
  const doc = docs[0] || null;
  const gaps = data.evidence_gaps || [];
  const attendanceGaps = data.attendance_gaps || 0;
  const requirements = workflow?.requirements || [];
  const results = data.results || [];
  const meta = data.details;
  const ready = !!selected.readiness?.ready;
  const naRow = (data.evidence_decisions || []).find(row => row.kind === naKind);
  const correctionRow = (data.evidence_decisions || []).find(row => row.kind === correctionKind);

  const roster = data.roster || [];
  const attendanceMatches = roster.filter(row => row.name.toLowerCase().includes(query.trim().toLowerCase()));
  const tabs: Array<['movs' | 'attendance' | 'participants' | 'details', string]> = [
    ['movs', 'Means of Verification (MOVs)'],
  ];

  return <div className="evidence-screen">
    <div className="ev-layout">
      <section className="ev-main" aria-label="Delivery Sections">
        {role !== 'coordinator' && <nav className="ev-tabs" role="tablist" aria-label="Delivery Sections">
          {tabs.map(([key, label]) => <button key={key} type="button" role="tab"
            aria-selected={tab === key} className={tab === key ? 'is-active' : ''}
            onClick={() => setTab(key)}>{label}</button>)}
        </nav>}

        {tab === 'movs' && <div className="ev-panel">
          <section className="ev-card ev-mov-card" aria-labelledby="ev-mov-title">
            <div className="ev-panel-head"><div><h3 id="ev-mov-title" tabIndex={-1}>{role === 'coordinator' ? 'Documents & evidence' : 'Means of Verification (MOVs)'}</h3>
              <p>{role === 'coordinator' ? 'Check each required form. Uploading a file does not verify it.' : 'Versioned uploads. Form applicability is decided per activity with a reason.'}</p></div>
              <span className="ev-tag">{docs.length} {docs.length === 1 ? 'file' : 'files'} uploaded</span></div>
            {missing.length > 0 && data.upload_url && !saved.length && <div className="ev-batch ev-drop"
              onDragOver={event => {
                event.preventDefault();
                event.dataTransfer.dropEffect = saving ? 'none' : 'copy';
              }}
              onDrop={event => {
                event.preventDefault();
                stageBatch(Array.from(event.dataTransfer.files));
              }}>
              <strong aria-live="polite">{missing.every(row => pending[row.kind])
                ? 'All missing files selected'
                : 'Still needed: ' + missing.filter(row => !pending[row.kind]).map(row => evidenceLabel(row.kind)).join(', ')}</strong>
              <input hidden type="file" multiple ref={batchPicker} accept=".jpg,.jpeg,.png,.webp,.pdf,.docx"
                aria-label="Post-activity files" onChange={event => {
                  stageBatch(Array.from(event.currentTarget.files || []));
                  event.currentTarget.value = '';
                }} />
              <button type="button" className="ac-button" disabled={saving || missing.every(row => pending[row.kind])}
                onClick={() => batchPicker.current?.click()}>Choose post-activity files</button>
              <small>You can choose several files at once. PDF and DOCX files that match a form by name save automatically. Review each file before verifying it.</small>
            </div>}
            {canUpload && (count > 0 || unassigned.length > 0 || saving || saved.length > 0) && <form ref={uploadForm} className="ev-batch" method="post" tabIndex={-1} aria-label="Save selected documents"
              onSubmit={event => { event.preventDefault(); if (!unassigned.length) void saveFiles(pending); }}
              data-managed-dirty="true" data-inline-dirty={count + unassigned.length > 0} aria-busy={saving}>
              {unassigned.length > 0 && <p role="status">{batchWarning || 'Choose a missing form for each unmatched file or remove it.'}</p>}
              {saving && <p role="status">Saving files for review…</p>}
              {unassigned.map((file, i) => <div key={i}>
                <label>{file.name} <select disabled={saving} value="" onChange={event => {
                  choose(event.currentTarget.value, file);
                  setUnassigned(previous => previous.filter(item => item !== file));
                }}>
                  <option value="" disabled>Choose form</option>
                  {missing.filter(row => !pending[row.kind]).map(row =>
                    <option key={row.kind} value={row.kind}>{evidenceLabel(row.kind)}</option>)}
                </select></label>
                <button type="button" className="ev-small-button" disabled={saving} aria-label={'Remove ' + file.name}
                  onClick={() => setUnassigned(previous => previous.filter(item => item !== file))}>Remove</button>
              </div>)}
              <div role="status">{saved.map((name, i) => <p key={i}>Saved {name}</p>)}</div>
              {Object.entries(pending).map(([kind, file]) => <div key={kind}>
                <span>{kind === 'photo' ? 'Photo' : evidenceLabel(kind)} · {file.name}</span>
                {missing.some(row => row.kind === kind) && <button type="button" className="ev-small-button" disabled={saving}
                  aria-label={'Change form for ' + file.name} onClick={() => {
                    choose(kind);
                    setUnassigned(previous => [...previous, file]);
                  }}>Change form</button>}
                <button type="button" className="ev-small-button" disabled={saving} onClick={() => choose(kind)}
                  aria-label={`Remove ${file.name}`}>Remove</button>
                {errors[kind] && <p role="alert">{errors[kind]}</p>}
              </div>)}
              {count > 0 ? <button type="submit" className="ac-button" disabled={saving || !!unassigned.length}>
                {saving ? 'Saving…' : count === 1 ? 'Save file' : `Save selected files (${count})`}</button>
                : !saving && !unassigned.length && <button type="button" className="ac-button" onClick={reloadDocuments}>Refresh documents</button>}
            </form>}
            {!count && !saving && !saved.length && !unassigned.length && reviews.length > 1 &&
              <form className="ev-batch ev-review" method="post" action={primary.verify_url} aria-label="Verify post-activity files">
                <input type="hidden" name="csrf_token" value={csrf} />
                <input type="hidden" name="kind" value={primary.kind} />
                <input type="hidden" name="milestone_id" value={primary.document!.milestone_id!} />
                <strong>Review each file before verifying</strong>
                {reviews.map(row => <div key={row.kind}>
                  {row !== primary && <input type="hidden" name="also_verify" value={row.kind + ':' + row.document!.milestone_id} />}
                  <a href={row.document!.download_url!} target="_blank" rel="noopener">{evidenceLabel(row.kind)} · {row.document!.filename}</a>
                </div>)}
                {primary.draft_option && <small>Private Q{primary.draft_option.quarter} {primary.draft_option.year} draft · Eligible activities: {primary.draft_option.activity_count}</small>}
                <div className="workflow-actions">
                  {primary.draft_option && <button type="submit" className="ev-small-button ev-alternative">Verify files only</button>}
                  <button className="ac-button" type="submit" name="create_quarterly_draft" value={primary.draft_option ? '1' : '0'}>
                    Verify {reviews.length} reviewed files{primary.draft_option && ' & create Q' + primary.draft_option.quarter + ' draft'}
                  </button>
                </div>
              </form>}
            <div className="ev-mov-forms">{decisions.map(row => {
              const title = evidenceLabel(row.kind);
              const uploaded = Boolean(row.document);
              const freshTerminal = row.kind === 'terminal_report' && firstTerminalUploaded;
              const uploadFirstTerminal = !unassigned.length && !pending.terminal_report && row.kind === 'terminal_report' && !uploaded && !freshTerminal;
              const formCode = ({proposal: 'F1', post_evaluation: 'F2', terminal_report: 'F4', client_survey: 'F5'} as Record<string, string>)[row.kind];
              const blocker = gaps[0]?.startsWith(row.kind + ':') || (row.kind === 'terminal_report' && gaps[0]?.startsWith('Terminal report'));
              const satisfied = row.status === 'not_applicable' || (row.document?.verified_at && !row.document.correction_requested_at);
              return <div data-evidence-kind={row.kind} data-blocker={!!blocker} tabIndex={-1} className={`ev-mov-form ${satisfied ? 'is-satisfied' : freshTerminal || (uploaded && !row.document?.correction_requested_at) ? 'is-uploaded' : 'is-missing'}`} key={row.kind}>
                <div className="ev-mov-copy"><span className="ev-form-code">{formCode}</span><strong>{title}</strong><small>{freshTerminal ? firstTerminalFile.current?.name
                  : row.status === 'not_applicable' ? `Not applicable · ${row.reason || 'Reason not recorded'}` : uploaded ? `${evidenceReviewState(row)} · ${row.document?.filename || 'Document saved'}` : row.status === 'required' ? 'Required after delivery' : ended ? 'No requirement recorded before the activity ended' : 'Applicability not recorded · Decide whether this form is required'}</small></div>
                <div className="ev-mov-actions">
                  {role === 'coordinator' && <span className={`ev-tag ev-evidence-state ${satisfied ? 'ev-tag--ok' : 'ev-tag--warn'}`}>{freshTerminal ? 'Uploaded' : row.status === 'not_applicable' ? 'Not applicable' : row.document?.correction_requested_at ? 'Returned' : uploaded && row.can_verify && !row.document?.verified_at ? 'Needs verification' : uploaded ? evidenceReviewState(row) : row.status === 'required' ? 'Missing' : ended ? 'Locked' : 'Decision needed'}</span>}
                  {uploaded && row.document?.download_url && row.document.milestone_id && row.verify_url ? <button className="ev-small-button" type="button" data-preview-upload={row.document.milestone_id}
                    onClick={() => {
                      const url = new URL(row.document!.download_url!, window.location.href);
                      url.searchParams.set('inline', '1');
                      setPreviewDocument({title, filename: row.document!.filename || title, url: url.toString(),
                        kind: row.kind, milestoneId: row.document!.milestone_id!, verifyUrl: row.verify_url!,
                        canVerify: row.can_verify,
                        draftOption: row.draft_option,
                        verifiedAt: row.document!.verified_at});
                      previewDialogRef.current?.showModal();
                    }} aria-label={`Review file for ${title}`}>Review file</button> : null}
                  {role === 'coordinator' && !count && !unassigned.length && !saving && row.can_verify && row.verify_url &&
                    row.document?.milestone_id && !row.document.verified_at && row.document.download_url &&
                    <form method="post" action={row.verify_url} aria-label={`Verify ${title}`}>
                      <input type="hidden" name="csrf_token" value={csrf} />
                      <input type="hidden" name="kind" value={row.kind} />
                      <input type="hidden" name="milestone_id" value={row.document.milestone_id} />
                      <button className={reviews.length > 1 ? "ev-small-button ev-alternative" : "ev-small-button"} type="submit" aria-label={`Verify reviewed file for ${title}`}>Verify reviewed file</button>
                    </form>}
                  {!count && !unassigned.length && !saving && canUpload && !ended && !uploaded && row.can_reuse_proposal && row.status === 'required' && data.upload_url &&
                    <ActionForm action={data.upload_url} csrf={csrf} label={selected.status === 'approved' && row.proposal_key ? 'Use and verify reviewed proposal' : 'Use attached proposal'} onSaved={onSaved}>
                      {selected.status === 'approved' && row.proposal_key && <>
                        <input type="hidden" name="verify_proposal" value="1" />
                        <input type="hidden" name="proposal_key" value={row.proposal_key} />
                      </>}
                      <input type="hidden" name="category" value="proposal" />
                      <input type="hidden" name="evidence_kind" value="proposal" />
                      <input type="hidden" name="reuse_proposal" value="1" />
                    </ActionForm>}
                  {canUpload && !freshTerminal && (!ended || row.document?.correction_requested_at || !uploaded && (row.status === 'required' || row.kind === 'terminal_report')) && row.status !== 'not_applicable' && data.upload_url && <details className="ev-upload-choice"><summary onClick={event=>{
                    event.preventDefault();
                    if (savingFiles.current) return;
                    const disclosure = event.currentTarget.parentElement as HTMLDetailsElement;
                    disclosure.open = true;
                    disclosure.querySelector<HTMLInputElement>('input[type=file]')?.click();
                  }} aria-disabled={saving}>{uploadFirstTerminal ? 'Choose and upload terminal report' : uploaded ? 'Replace file' : 'Upload evidence'}</summary>
                    <div className="ev-mov-upload-form">{fileChoice(row.kind, `Choose file for ${title}`, uploadFirstTerminal)}
                      {uploadFirstTerminal && <small>PDF and DOCX files upload on selection. Other file types can be saved below.</small>}
                      {pending[row.kind] && <strong>{pending[row.kind].name}</strong>}
                    </div></details>}
                  {freshTerminal && <small>Report uploaded. Save or remove staged files to refresh documents for verification.</small>}
                  {!count && !unassigned.length && !saving && canEdit && !uploaded && !freshTerminal && row.status !== 'not_applicable' && <button className="ev-small-button" type="button" onClick={() => {
                    setNaKind(row.kind);
                    naDialogRef.current?.showModal();
                  }}>Mark as not applicable</button>}
                  {canReview && uploaded && !row.document?.correction_requested_at && row.correction_request_url && row.document?.milestone_id && <button className="ev-small-button" type="button" onClick={() => {
                    setCorrectionKind(row.kind);
                    correctionDialogRef.current?.showModal();
                  }}>Request Correction</button>}
                </div>
              </div>;
            })}</div>
            <p className="ev-mov-file-types">JPEG, PNG, WebP, PDF, or DOCX{data.max_upload_bytes ? ` up to ${data.max_upload_bytes / 1048576} MB each` : ''}</p>
            {canEdit && data.upload_url && <UploadSection id="ev-upload" className="ev-upload">
              <summary>Supporting photos</summary>
              <label>Take or choose photo{fileChoice('photo', 'Take or choose photo')}</label>
            </UploadSection>}
            <div role="status">{saving && pending.terminal_report && pending.terminal_report === firstTerminalFile.current
              ? `Uploading ${pending.terminal_report.name}…` : ''}</div>
            <p className="ev-mov-foot">Attendance ({summary?.present || 0}) and participants ({summary?.registered || 0}) remain separate from evidence uploads.</p>
          </section>
          {docs.length > 1 && <details className="ev-versions"><summary>Previous versions ({docs.length - 1})</summary>
            {docs.slice(1).map(row => <div key={row.id}><span>{row.filename}</span>
              <time>{row.uploaded_at ? formatDate(row.uploaded_at) : 'Date not recorded'}</time></div>)}
          </details>}

          <ResultsSection className="ev-results">{role === 'coordinator' ? <summary>Structured results</summary> : <h3>Structured results</h3>}
            {results.length ? <dl>{results.map((row, index) => <div key={`${row.reference}-${row.version}-${index}`}>
              <dt>{row.reference} v{row.version} · {row.status}</dt>
              <dd>{row.category} · {row.conducted ? 'Conducted' : 'Not conducted'} · {row.participated ? 'Participation recorded' : 'No participation recorded'} · Beneficiaries: {row.beneficiary_encounters ?? 'Not recorded'}</dd>
              <dd><a href={row.url}>Open report version</a></dd>
            </div>)}</dl> : <p>No report results include this activity yet.</p>}
            <p>Recorded presence is physical attendance only; impact, satisfaction and service hours are not inferred from it.</p>
          </ResultsSection>

          <dialog className="ev-document-dialog" ref={previewDialogRef} aria-labelledby="ev-document-title"
            onClick={event => { if (event.target === previewDialogRef.current) previewDialogRef.current?.close(); }}>
            <header><div><h2 id="ev-document-title">Document preview</h2>
              <p>{previewDocument?.title}</p></div>
              <button type="button" aria-label="Close document preview"
                onClick={() => previewDialogRef.current?.close()}>×</button></header>
            {previewDocument && <div className="ev-document-content">
              <div className="ev-document-toolbar"><span>{previewDocument.filename}</span>
                <a className="ev-small-button" href={(() => { const url = new URL(previewDocument.url); url.searchParams.delete('inline'); return url.toString(); })()}>Download</a></div>
              <p className="ev-document-review-status">{previewDocument.verifiedAt
                ? `Verified on ${formatDateTime(previewDocument.verifiedAt)}`
                : previewDocument.canVerify && role === 'coordinator' && previewDocument.kind === 'terminal_report' && /\.(pdf|docx)$/i.test(previewDocument.filename)
                  ? 'Review and verify this file to reuse it in the quarterly report.'
                  : previewDocument.canVerify ? 'Review the document before recording verification.' : 'This file cannot be verified.'}</p>
              {draftOption && <p id="ev-quarterly-draft-scope" className="ev-document-review-status">
                The private Q{draftOption.quarter} {draftOption.year} draft will include {draftOption.activity_count}{' '}
                {draftOption.activity_count === 1 ? 'eligible activity' : 'eligible activities'}.
              </p>}
              {draftOption?.activity_count === 1 && /\.(pdf|docx)$/i.test(previewDocument.filename) &&
                <p className="ev-document-review-status">Review the suggested results in the private draft. The Hub reads completed accomplishment tables and labeled values from verified PDF and DOCX forms.</p>}
              {/\.pdf(?:$|\?)/i.test(previewDocument.filename)
                ? <PdfPreview title={`${previewDocument.title} preview`} url={previewDocument.url} />
                : /\.(png|jpe?g|webp)(?:$|\?)/i.test(previewDocument.filename)
                ? <iframe title={`${previewDocument.title} preview`} src={previewDocument.url} />
                : <p className="ev-document-fallback">Preview is unavailable for this file type. Download it to open the document.</p>}
            </div>}
            <footer>{previewDocument && <>
              <a className="ev-small-button" href={previewDocument.url} target="_blank" rel="noopener noreferrer">Open in Full</a>
              {canReview && previewDocument.canVerify && <button type="button" className="ev-small-button" onClick={() => {
                previewDialogRef.current?.close();
                setCorrectionKind(previewDocument.kind);
                correctionDialogRef.current?.showModal();
              }}>Request Correction</button>}
              {!count && !unassigned.length && !saving && previewDocument.canVerify && !previewDocument.verifiedAt && <form className="ev-document-review-actions" method="post" action={previewDocument.verifyUrl}>
                <input type="hidden" name="csrf_token" value={csrf} />
                <input type="hidden" name="kind" value={previewDocument.kind} />
                <input type="hidden" name="milestone_id" value={previewDocument.milestoneId} />
                <button className="ev-small-button ev-small-button--solid" type="submit">Verify Document</button>
                {draftOption && <button className="ev-small-button" type="submit" name="create_quarterly_draft" value="1"
                  aria-describedby="ev-quarterly-draft-scope">Verify &amp; create Q{draftOption.quarter} draft</button>}
              </form>}
            </>}
              <button className="ev-small-button" type="button"
              onClick={() => previewDialogRef.current?.close()}>Close</button></footer>
          </dialog>
          <DetailPager detail="documents" page={data.page || 1} pages={data.pages || 1} />
        </div>}

        {tab === 'attendance' && <div className="ev-panel ev-table-panel">
          <div className="ev-panel-head">
            <input type="search" aria-label="Search attendance" placeholder="Search participant name..."
              value={query} onChange={event => setQuery(event.target.value)} />
            <p>Attendance records physical presence only. Open the attendance view to record or review it.</p>
          </div>
          {attendanceMatches.length ? <table><thead><tr><th scope="col">Participant</th>
            <th scope="col">Account Type</th><th scope="col">Presence</th></tr></thead><tbody>
            {attendanceMatches.map(row => <tr key={row.id}><th scope="row">{row.name}</th><td>{row.kind}</td>
              <td><span className={`ev-tag ev-tag--${row.attendance_status === 'present' ? 'ok' : 'warn'}`}>
                {attendanceLabel(row)}</span></td></tr>)}
          </tbody></table> : <p className="ev-empty">No registered participants match this search.</p>}
          <p>Showing {attendanceMatches.length} matches from the latest {roster.length} of {summary?.registered || 0} registrations. <a href={detailUrl('attendance')}>Open attendance view</a></p>
        </div>}

        {tab === 'participants' && <div className="ev-participants">
          {role === 'director' || role === 'admin' ? <p className="ev-participant-notice">Aggregate participation only. Named participant rosters and private file paths are not available in this view.</p> : null}
          <div className="ev-participant-metrics">
            <div><span>Advance registrations</span><strong>{summary?.registered || 0}</strong><small>PSU accounts and external participants</small></div>
            <div><span>Recorded present</span><strong>{summary?.present || 0}</strong><small>Physical presence only</small></div>
            <div><span>Beneficiaries reached</span><strong>{results.find(row => row.beneficiary_encounters !== null)?.beneficiary_encounters ?? 'Not reported'}</strong><small>Reported result, not inferred from attendance</small></div>
          </div>
          {role === 'coordinator' && <p className="ev-participant-notice">{data.attendance_gaps ? 'Attendance needs review.' : 'Attendance records are up to date.'} Attendance records physical presence only. <a href={detailUrl('attendance')}>Open attendance</a></p>}
          {role === 'coordinator' && <section className="ev-participant-card" aria-labelledby="ev-participant-roster-title">
            <div className="ev-participant-card-head"><div><h3 id="ev-participant-roster-title">Participant roster</h3><p>{roster.length} shown of {summary?.registered || 0} registrations · {summary?.external || 0} external participants.</p></div>
              <a href={detailUrl('participants')}>Add external participant</a></div>
            {roster.length ? <div className="ev-participant-table" role="region" aria-label="Participant roster" tabIndex={0}><table><thead><tr><th scope="col">Participant</th><th scope="col">Account type</th><th scope="col">Registration</th><th scope="col">Presence</th><th scope="col">Action</th></tr></thead><tbody>
              {roster.map(row => <tr key={row.id}><th scope="row">{row.name}</th><td>{row.kind}</td><td>{row.registration_status}</td><td>{attendanceLabel(row)}</td><td><a href={detailUrl('attendance')}>Open attendance</a></td></tr>)}
            </tbody></table></div> : <p className="ev-empty">No registered participants.</p>}
            <p>Advance registration does not create attendance. Recorded present and actual volunteers are separate measures.</p>
          </section>}
          <div className="ev-participant-lower">
            <section className="ev-participant-card"><h3>Registration summary</h3><dl><div><dt>Advance registrations</dt><dd>{summary?.registered || 0} total ({(summary?.registered || 0) - (summary?.external || 0)} PSU accounts · {summary?.external || 0} external)</dd></div><div><dt>Recorded present</dt><dd>{summary?.present || 0} (separate from advance registration)</dd></div><div><dt>Venue</dt><dd>{meta?.location || 'Not recorded'}</dd></div></dl></section>
            <section className="ev-participant-card"><h3>Attendance rules</h3><ul><li>{attendanceHours}</li><li>Impact, satisfaction and service hours are never inferred from attendance.</li></ul></section>
          </div>
        </div>}

        {tab === 'details' && <div className="ev-panel"><dl className="ev-details">
          <div><dt>Venue</dt><dd>{meta?.location || 'Not recorded'}</dd></div>
          <div><dt>Implementing unit</dt><dd>{meta?.department || selected.category || 'Not recorded'}</dd></div>
          <div><dt>Campus</dt><dd>{meta?.campus || 'Not recorded'}</dd></div>
          <div><dt>Proposal</dt><dd>{meta?.reference || 'Not recorded'}</dd></div>
          <div><dt>Approval reference</dt><dd>{meta?.approval_reference || 'Not recorded'}</dd></div>
        </dl>
          <h3>Announcements</h3>
          {canEdit && data.announcement_url && <details className="ev-upload"><summary>Compose announcement</summary>
            <ActionForm action={data.announcement_url} csrf={csrf} label="Publish announcement"
              confirm="Publish this announcement to pending and confirmed PSU volunteers?" className="ev-form">
              <label>Announcement type<select name="announcement_type" defaultValue="" required>
                <option value="">Choose a type</option>
                {Object.entries(data.announcement_types || {}).map(([value, label]) =>
                  <option key={value} value={value}>{label}</option>)}
              </select></label>
              <label>Message<textarea name="message" maxLength={1000} rows={5} required /></label>
            </ActionForm>
          </details>}
          {(data.announcements || []).length ? <ul className="ev-roster">
            {(data.announcements || []).map(row => <li key={row.id}><span>{row.kind}<small>{row.message}</small></span>
              <time>{row.created_at ? formatDate(row.created_at) : 'Date not recorded'}</time></li>)}
          </ul> : <p className="ev-empty">No announcements recorded.</p>}
        </div>}
      </section>

      <EvidenceContext className="ev-support-details">{role === 'coordinator' && <summary>Evidence and reporting context</summary>}{selected.status !== 'cancelled' ? <aside className="ev-aside" aria-label="Report Readiness Action Panel">
        <div className="ev-card ev-do-now"><p>Next step</p>
          <p>{ready ? selected.readiness?.report_note || 'All attendance and evidence requirements are recorded.'
            : !selected.readiness?.ended ? 'Report readiness is evaluated after the activity ends.'
            : readableRequirement(requirements[0] || gaps[0] || (attendanceGaps ? `${attendanceGaps} attendance outcome(s) are not recorded.` : 'Review the outstanding requirements.'))}</p>
        </div>
        <div className={`ev-card ${ready ? 'ev-card--ok' : 'ev-card--warn'}`}>
          <p>Remaining requirements</p>
          <p>{ready ? 'No outstanding requirements.' : readableRequirement(requirements.length
            ? requirements.join(' ') : [...gaps, ...(attendanceGaps ? [`${attendanceGaps} attendance outcome(s) not recorded.`] : [])].join(' '))}</p>
        </div>
        <div className="ev-card ev-verification"><div className="ev-verification-head">
          <span>Requirement Being Verified</span>
          <span className={`ev-tag ev-tag--${doc ? 'ok' : 'warn'}`}>{doc ? 'Uploaded' : 'Not Uploaded'}</span>
        </div>
          <p>{doc ? evidenceLabel(doc.category) : gaps[0] || 'Means of Verification'}</p>
          <p>{doc ? `${doc.filename} · ${doc.uploaded_at ? formatDate(doc.uploaded_at) : 'Date not recorded'}`
            : 'No document recorded for this requirement.'}</p>
          <p>Opening a document does not verify it. Form applicability and institutional approval are recorded in the quarterly report workflow.</p>
          <div className="ev-verification-actions">
            {canEdit && data.upload_url && <a href="#ev-upload" onClick={() => { setTab('movs'); }}>Add photo evidence</a>}
            {canEdit && <a href={detailUrl('attendance')}>Review attendance</a>}
            {results.length > 0 && <a href={detailUrl('results')}>Open reported results</a>}
          </div>
        </div>
        <div className="ev-next"><span>Next:</span> Readiness is recalculated after saving based on all applicable attendance and Means of Verification requirements.</div>
      </aside> : <aside className="ev-aside"><div className="ev-card"><h3>Not applicable — cancelled</h3><p>This activity is read-only and excluded from campus reporting.</p></div></aside>}</EvidenceContext>
    </div>
    <dialog ref={naDialogRef} className="ev-na-dialog" aria-labelledby="ev-na-title">
      {naRow && <form method="post" action={naRow.decision_url}>
        <input type="hidden" name="csrf_token" value={csrf} />
        <input type="hidden" name="kind" value={naRow.kind} />
        <input type="hidden" name="status" value="not_applicable" />
        <h2 id="ev-na-title">Mark {evidenceLabel(naRow.kind)} not applicable</h2>
        <p>Applicability is a Coordinator decision and requires a reason.</p>
        <label>Reason <span aria-hidden="true">*</span><textarea name="reason" required maxLength={2000}
          placeholder="Why does this form not apply to this activity?" /></label>
        <div className="ev-na-dialog-actions">
          <button type="button" className="ev-small-button" onClick={() => naDialogRef.current?.close()}>Cancel</button>
          <button type="submit" className="ev-na-submit">Record not applicable</button>
        </div>
      </form>}
    </dialog>
    <dialog ref={correctionDialogRef} className="ev-na-dialog" aria-labelledby="ev-correction-title">
      {correctionRow && <form method="post" action={correctionRow.correction_request_url}>
        <input type="hidden" name="csrf_token" value={csrf} />
        <input type="hidden" name="kind" value={correctionRow.kind} />
        <input type="hidden" name="milestone_id" value={correctionRow.document?.milestone_id} />
        <h2 id="ev-correction-title">Request correction for {evidenceLabel(correctionRow.kind)}</h2>
        <p>The uploaded document is incomplete. Tell the Coordinator what needs correcting.</p>
        <label>Reason <span aria-hidden="true">*</span><textarea name="reason" required maxLength={2000}
          placeholder="What is missing or incomplete in this document?" /></label>
        <div className="ev-na-dialog-actions">
          <button type="button" className="ev-small-button" onClick={() => correctionDialogRef.current?.close()}>Cancel</button>
          <button type="submit" className="ev-na-submit">Request correction</button>
        </div>
      </form>}
    </dialog>
  </div>;
}

function ActivityDetail({ selected, detail, page, csrf }: { selected: Selected; detail: string; page: number; csrf: string }) {
  const data = selected.detail_data;
  if (!data) return <p className="activities-empty" role="status">Loading activity details…</p>;
  const attendance = detail === 'attendance';
  if (detail === 'participants' || detail === 'attendance') return <section className="activities-subview">
    <h3>{attendance ? 'Attendance' : 'Participants'}</h3>
    {data.summary && <dl>
      <div><dt>Advance registrations</dt><dd>{data.summary.registered}</dd></div>
      <div><dt>External participants</dt><dd>{data.summary.external}</dd></div>
      <div><dt>Attended</dt><dd>{data.summary.present}</dd></div>
    </dl>}
    {data.aggregate_only ? <p>Participant totals for this activity.</p> : <>
    {data.external_form && <ExternalRegistration data={data.external_form} csrf={csrf} />}

    <p>{data.total || 0} roster entries · page {data.page || page} of {data.pages || 1}.</p>
    {attendance && !data.can_edit && <p className="activities-empty">Attendance is read-only outside the activity window.</p>}
    {data.registrations?.length ? attendance ? <AttendanceRoster key={location.search} eventId={selected.id} data={data} csrf={csrf} /> : <div className="activities-table-wrap" role="region" aria-label="Activity participants" tabIndex={0}><table>
      <thead><tr><th scope="col">Participant</th><th scope="col">Type</th><th scope="col">Registration</th><th scope="col">Attendance</th></tr></thead>
      <tbody>{data.registrations.map(row => <tr key={row.id}><th scope="row">{row.name}<span className="activities-subtext">{row.email || ''}</span></th>
        <td>{row.kind}</td><td>{row.registration_status}</td><td>{row.attendance_status || 'Not marked'}{row.attendance_default ? ' (System default)' : ''}</td></tr>)}</tbody>
    </table></div> : <p className="activities-empty">No registered participants.</p>}
    <DetailPager detail={detail} page={data.page || page} pages={data.pages || 1} />
    </>}
  </section>;
  if (detail === 'results') return <section className="activities-subview"><h3>Reported results</h3>
    {data.results?.length ? <ul className="activities-record-list">{data.results.map((row, index) =>
      <li key={`${row.reference}-${row.version}-${index}`}><span><strong>{row.reference} v{row.version} · {row.status}</strong>
        <span>{row.category} · {row.conducted ? 'Conducted' : 'Not conducted'} · {row.participated ? 'Participation recorded' : 'No participation recorded'}</span>
        <span>Beneficiary encounters: {row.beneficiary_encounters ?? 'Not recorded'} · Indicators: {row.category_codes.join(', ') || 'None recorded'}</span>
        <a href={row.url}>Open report version</a></span></li>)}</ul>
      : <p className="activities-empty">No accessible report results include this activity.</p>}
    <DetailPager detail={detail} page={data.page || page} pages={data.pages || 1} />
  </section>;
  return null;
}

function ExternalRegistration({ data, csrf }: {
  data: NonNullable<NonNullable<Selected['detail_data']>['external_form']>; csrf: string;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  return <>
    <button className="av-primary av-secondary" type="button" onClick={() => dialog.current?.showModal()}>Add external participant</button>
    <dialog ref={dialog} className="av-external-dialog" aria-labelledby="av-external-title">
      <h3 id="av-external-title">Add external participant</h3>
      <p>External participants do not need a PSU account.</p>
      <ActionForm action={data.action} csrf={csrf} label="Save external participants" className="activities-reference-form">
      <label>Agency or organization<select name="agency_id" defaultValue="">
        <option value="">Unaffiliated / Other</option>
        {data.agencies.map(row => <option key={row.id} value={row.id}>{row.label}</option>)}
      </select></label>
      <label>Group name<input name="group_name" maxLength={150} /></label>
      <label>Participant names<textarea name="roster" rows={5} maxLength={100000} aria-describedby="external-roster-format" /></label>
      <p id="external-roster-format">Enter up to 100 people, one per line. Add an optional email after a comma. Use distinct emails for people with the same name.</p>
      <label>Or upload a UTF-8 CSV<input name="roster_file" type="file" accept=".csv,text/csv" aria-describedby="external-csv-format" /></label>
      <p id="external-csv-format">Use name,email without a header. The file takes precedence over typed names. If a row conflicts with the roster or another row, the entire upload stays unsaved.</p>
      {data.mark_present && <label><input type="checkbox" name="mark_present" value="yes" /> Mark these participants Attended</label>}
      <button type="button" onClick={() => dialog.current?.close()}>Cancel</button>
      </ActionForm>
    </dialog>
  </>;
}

function ActivityListPager({ page, pages, total, url, onPage, pageSize = LIST_PAGE_SIZE }: {
  page: number; pages: number; total: number; url: (page: number) => string;
  onPage?: (page: number) => void; pageSize?: number }) {
  if (pages <= 1) return null;
  const previous = onPage
    ? <button type="button" onClick={() => onPage(page - 1)}>Previous</button>
    : <a href={url(page - 1)}>Previous</a>;
  const next = onPage
    ? <button type="button" onClick={() => onPage(page + 1)}>Next</button>
    : <a href={url(page + 1)}>Next</a>;
  return <nav className="activities-detail-pager ac-list-pager" aria-label={`Activity list pages, ${pageSize} per page`}>
    {page > 1 ? previous : <span aria-disabled="true">Previous</span>}
    <span>Page {page} of {pages} · {total} activities</span>
    {page < pages ? next : <span aria-disabled="true">Next</span>}
  </nav>;
}

function DetailPager({ detail, page, pages }: { detail: string; page: number; pages: number }) {
  if (pages <= 1) return null;
  function url(nextPage: number) {
    const next = new URL(location.href);
    next.searchParams.set('detail', detail);
    next.searchParams.set('detail_page', String(nextPage));
    return next.toString();
  }
  return <nav className="activities-detail-pager" aria-label={`${detail} pages`}>
    {page > 1 ? <a href={url(page - 1)}>Previous</a> : <span aria-disabled="true">Previous</span>}
    <span>Page {page} of {pages}</span>
    {page < pages ? <a href={url(page + 1)}>Next</a> : <span aria-disabled="true">Next</span>}
  </nav>;
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' }).format(new Date(value));
}

function formatDateTime(value: string) {
  const zoned = /(?:Z|[+-]\d{2}:?\d{2})$/i.test(value) ? value : `${value}+08:00`;
  return `${new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Manila' }).format(new Date(zoned))} · Philippine time (UTC+8)`;
}

function formatSchedule(start: string | null, end: string | null) {
  if (!start) return 'Schedule not recorded';
  const local = (value: string) => formatDateTime(value).replace(' · Philippine time (UTC+8)', '');
  return `${local(start)}${end ? ` – ${local(end)}` : ''} (UTC+8)`;
}

if (root) createRoot(root).render(<ActivitiesApp />);
