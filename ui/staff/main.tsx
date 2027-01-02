import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ActionForm } from '../shared/ActionForm';
import { useInlineNavigation } from '../shared/useInlineNavigation';
import './staff.css';

type Partner = { id: number; name: string; contact_name: string; status: string;
  moa_status: string; active_reference: string | null; agreement_count: number;
  validity?: string | null; url: string };
type GoalRow = { id: number; code: string; title: string; description: string; target: number;
  completed: number; remaining: number; committed: number; status: string; rate: number | null; url: string };
type GoalDetail = GoalRow & { starts: string | null; ends: string | null; edit_url: string | null;
  activities: Array<{ id: number; title: string; state: string; url: string }>;
  commitments: Array<{ id: number; campus: string; target: number; link_url: string | null }>;
  link_form?: { url: string; campus: string; goal_version: number; version: string;
    previous_url: string | null; next_url: string | null;
    items: Array<{ id: number; title: string; linked: boolean; allowed: boolean; state: string }> };
  commitment_form: { url: string; goal_version: number; version: number | null; target: number | null; note: string | null } | null };
type GoalEditorData = { url: string; version: number | null; target_version: number | null;
  values: { year?: number; title?: string; description?: string; target_value?: number; start_date?: string; end_date?: string } };
type StaffData = {
  affiliations?: string[];
  role: string; campus?: string | null; campus_name?: string | null; year?: number;
  search?: string; status?: string; q?: string; query?: string; progress_status?: string;
  page?: number; pages?: number; total?: number;
  create_url?: string;
  summary?: Record<string, number>;
  agencies?: Partner[]; selected?: { id: number; name: string; contact_name: string;
    email: string | null; phone: string | null; status: string; edit_url: string;
    agreement_url: string; agreements: Array<{ id: number; reference: string; valid_from: string;
      valid_until: string; state: string; document_url: string }> } | null;
  rows?: GoalRow[];
  selected_goal?: GoalDetail | null;
  goal_editor?: GoalEditorData | null;
  goal_drafts?: Array<{ id: number; title: string; url: string }>;
  history_url?: string; csv_url?: string; pdf_url?: string;
  campuses?: Array<{ id: number; name: string }>;
  database_status?: string;
  configuration?: Array<{ label: string; value: string }>;
  actions?: Array<{ label: string; url: string }>;
  groups?: Record<string, Array<{ slug: string; title: string; summary: string; steps: string[] }>>;
  article?: { slug: string; title: string; summary: string; steps: string[];
    warnings: string[]; actions: Array<{ label: string; url: string }> } | null;
  related?: Array<{ slug: string; title: string }>;
  is_admin?: boolean; is_self_id?: number; final_director_id?: number | null;
  settings?: { max_slots: number; min_password: number };
  active_total?: number; deactivated_total?: number;
  users?: AdminUser[]; deactivated?: AdminUser[]; audit?: AuditEntry[];
  skills?: CatalogueItem[]; categories?: CatalogueItem[];
  urls?: Record<string, string>;
  drafts?: DraftRow[];
  error?: string;
};
type AdminUser = { id: number; name: string; email: string; role: string; campus: string;
  affiliation: string; status: string; url: string; edit_url: string; reset_url: string;
  deactivate_url?: string | null; reactivate_url?: string; delete_url?: string | null;
  days_deactivated?: number; reactivation_requested?: boolean;
  protected: boolean; is_self: boolean; final_admin: boolean; delete_eligible?: boolean };
type DraftRow = { id: number | string; key: string; type: string; title: string;
  reference: string; campus: string; saved_at: string | null; blockers: string;
  exclusions: string; resume_url: string; discard_url?: string | null };
type AuditEntry = { id: number; action: string; actor: string; target: string;
  details: string; at: string | null };
type CatalogueItem = { id: number; name: string; interests?: string[]; volunteers?: number;
  activities: number; active: boolean; edit_url?: string; archive_url: string };
type Failure = { message: string; signIn?: string };
const root = document.getElementById('staff-root');

function currentQuery() { return new URLSearchParams(location.search); }
function formatNumber(value: number | string | undefined) {
  if (value == null) return 'Not recorded';
  return new Intl.NumberFormat().format(Number(value));
}

function StaffApp() {
  const screen = root?.dataset.screen || 'management';
  const [data, setData] = useState<StaffData | null>(null);
  useInlineNavigation(root, ['record', 'goal', 'agency_id', 'detail', 'detail_page', 'link_campus', 'link_page'], data);
  const [failure, setFailure] = useState<Failure | null>(null);
  const [busy, setBusy] = useState(true);
  const query = currentQuery();

  useEffect(() => {
    if (!root) return;
    const controller = new AbortController();
    const signal = AbortSignal.any([controller.signal, AbortSignal.timeout(15000)]);
    async function load() {
      setBusy(true);
      setFailure(null);
      try {
        const apiUrl = new URL(root!.dataset.apiUrl!, location.href);
        new URLSearchParams(location.search).forEach((value, key) => apiUrl.searchParams.set(key, value));
        if (root!.dataset.slug) apiUrl.searchParams.set('slug', root!.dataset.slug);
        const response = await fetch(apiUrl.toString(), {
          credentials: 'same-origin', redirect: 'error', signal,
          headers: { Accept: 'application/json' },
        });
        const body = await response.json().catch(() => ({}));
        if (!response.ok) throw { message: body.error || 'This workspace could not be loaded.',
          signIn: body.sign_in_url } satisfies Failure;
        setData(body as StaffData);
      } catch (error) {
        if (controller.signal.aborted) return;
        if (error instanceof DOMException && error.name === 'TimeoutError') {
          setFailure({ message: 'The request took too long. Check your connection and try again.' });
        } else if (typeof error === 'object' && error && 'message' in error) {
          setFailure(error as Failure);
        } else setFailure({ message: 'This workspace could not be loaded. Check your connection and try again.' });
      } finally { if (!controller.signal.aborted) setBusy(false); }
    }
    void load();
    return () => controller.abort();
  }, [screen, query.toString()]);

  function filters(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    const next = new URL(location.href);
    for (const key of ['q', 'moa_status', 'progress_status', 'year', 'campus']) {
      const value = String(values.get(key) || '');
      if (value) next.searchParams.set(key, value);
      else next.searchParams.delete(key);
    }
    next.searchParams.delete('record');
    next.searchParams.delete('link_campus');
    next.searchParams.delete('link_page');
    next.searchParams.delete('page');
    next.searchParams.delete('goal_draft');
    next.searchParams.delete('edit_goal');
    next.searchParams.delete('slug');
    location.assign(next.toString());
  }

  if (failure) return <section className="staff-error" role="alert">
    <h1>{screenTitle(screen)} unavailable</h1><p>{failure.message}</p>
    {failure.signIn && <a className="staff-button" href={failure.signIn}>Sign in again</a>}
    <button className="staff-button staff-button--quiet" type="button" onClick={() => location.reload()}>Try again</button>
  </section>;

  return <div className="staff-screen" aria-busy={busy}>
    <p className="staff-live" role="status" aria-live="polite">
      {busy ? `Loading ${screenTitle(screen)}…` : ''}
    </p>
    {screen === 'partners' && data && <Partners data={data} onFilter={filters} />}
    {screen === 'aop' && data && <Aop data={data} query={query} onFilter={filters} />}
    {screen === 'management' && data && <Management data={data} />}
    {screen === 'help' && data && <Help data={data} query={query} onFilter={filters} />}
    {screen === 'admin' && data && <AdminWorkspace data={data} />}
    {screen === 'drafts' && data && <Drafts data={data} />}
  </div>;
}

function Partners({ data, onFilter }: { data: StaffData;
  onFilter: (event: React.FormEvent<HTMLFormElement>) => void }) {
  const selected = data.selected;
  const csrf = root?.dataset.csrfToken || '';
  const [addingPartner, setAddingPartner] = useState(false);
  return <>
    <div className="pt-board">
      <header className="pt-head">
        <div><p className="pt-eyebrow">
          <span>{data.campus || 'University-Wide'} · {data.role === 'coordinator' ? 'Coordinator' : 'Director (shared documents only)'}</span></p>
          <h1>Partners</h1>
          <p>Manage campus partner agencies, uploaded MOA/MOU documents and approval evidence.</p></div>
        <a className="pt-button" href="/workspaces/home">← Back to Overview</a>
      </header>
      <div className="pt-notice"><strong>Volunteerism &amp; agreement rule</strong>
        <p>An MOA/MOU is not required for every volunteer activity; link one where applicable. Date coverage does not establish institutional approval or legal validity. For externally initiated engagements see REI Manual Section 3.16.</p></div>
      {data.create_url && <section className="staff-panel staff-form-panel" aria-labelledby="add-partner-heading">
        <button className="pt-button pt-button--primary" type="button" aria-expanded={addingPartner}
          aria-controls="add-partner-form" onClick={() => setAddingPartner(open => !open)}>
          {addingPartner ? 'Close partner form' : '+ Add partner agency'}
        </button>
        {addingPartner && <div id="add-partner-form">
          <h2 id="add-partner-heading" className="staff-visually-hidden">Add partner agency</h2>
          <PartnerForm action={data.create_url} csrf={csrf} />
        </div>}
      </section>}
      <section className="pt-card" aria-labelledby="pt-agencies-title">
        <div className="pt-card-head"><div><h2 id="pt-agencies-title">Campus Agencies ({data.summary?.total ?? 0})</h2>
          <p>Validity compared against current date (simulated).</p></div>
          <span className="pt-badge pt-badge--info">{data.role === 'coordinator' ? 'Campus records' : 'Read-only'}</span></div>
        <form className="pt-filters" onSubmit={onFilter} role="search" aria-label="Partner filters">
          <label>View state<select name="moa_status" defaultValue={data.status || ''}>
            <option value="">Campus agencies</option>
            <option value="active">Active MOAs</option>
            <option value="pending">Needs review</option>
            <option value="none">No MOA</option>
          </select></label>
          <label>Search partners<input type="search" name="q" maxLength={200} defaultValue={data.search} placeholder="Search agency or contact" /></label>
          <button className="pt-button" type="submit">Apply</button>
        </form>
        {data.agencies?.length ? <div className="pt-table-wrap" role="region" aria-label="Partner directory" tabIndex={0}>
          <table><thead><tr><th scope="col">Agency</th><th scope="col">Contact person</th>
            <th scope="col">Agreement reference</th><th scope="col">Recorded validity</th>
            <th scope="col">Document &amp; evidence status</th><th scope="col">Action</th></tr></thead>
            <tbody>{data.agencies.map(row => <tr key={row.id}>
              <th scope="row">{row.name}</th><td>{row.contact_name}</td>
              <td className="pt-mono">{row.active_reference || 'Pending'}</td>
              <td>{row.validity || 'Not recorded'}</td>
              <td><span className={`pt-badge ${row.moa_status === 'active' ? 'pt-badge--success' : row.moa_status === 'pending' ? 'pt-badge--warning' : 'pt-badge--neutral'}`}>
                {row.moa_status === 'active' ? 'Verified Against Document' : row.moa_status === 'pending' ? 'Awaiting Verification' : row.status}</span></td>
              <td><a className="pt-action" href={row.url}>Open</a></td>
            </tr>)}</tbody></table>
        </div> : <p className="pt-empty">No partners match these filters.</p>}
        <div className="pt-table-foot"><span>{data.agencies?.length || 0} agency record(s)</span>
          <span>{data.role === 'coordinator' ? 'Campus sees its own records only.' : 'Director sees shared documents only.'}</span></div>
      </section>
      <section className="pt-card" aria-labelledby="pt-requirements-title">
        <h2 id="pt-requirements-title">External-agency requirements</h2>
        <dl className="pt-requirements">
          <div><dt>Endorsement evidence</dt><dd>Recorded separately for external-agency engagements</dd></div>
          <div><dt>Presidential approval</dt><dd>Recorded separately; not replaced by the system</dd></div>
          <div><dt>Post-activity reporting</dt><dd>Five working days — requires an approved institutional calendar</dd></div>
          <div><dt>University calendar file</dt><dd>Not supplied; no holiday or deadline is invented</dd></div>
        </dl>
        <a className="pt-button" href="/workspaces/activities?year=">Open external engagement</a>
      </section>
    </div>
    <div className="staff-content-grid">
      <section className="staff-panel staff-detail" aria-labelledby="partner-detail-title">
        {selected ? <><h2 id="partner-detail-title">{selected.name}</h2>
          <p>{selected.contact_name}{selected.email ? ` · ${selected.email}` : ''}{selected.phone ? ` · ${selected.phone}` : ''}</p>
          <details className="staff-form-panel" key={`edit-${selected.id}`}>
            <summary>Edit partner</summary>
            <PartnerForm action={selected.edit_url} csrf={csrf} partner={selected} />
          </details>
          <details className="staff-form-panel">
            <summary>Add agreement</summary>
            <ActionForm action={selected.agreement_url} csrf={csrf} label="Save agreement" className="staff-action-form">
              <label>Agreement reference<input name="reference" maxLength={150} required /></label>
              <label>Valid from<input name="valid_from" type="date" required /></label>
              <label>Valid until<input name="valid_until" type="date" required /></label>
              <label>Agreement PDF<input name="document" type="file" accept="application/pdf,.pdf" required /></label>
            </ActionForm>
          </details>
          <h3>Memoranda of Agreement</h3>
          {selected.agreements.length ? <ul className="staff-record-list">{selected.agreements.map(item =>
            <li key={item.id}><div><strong translate="no">{item.reference}</strong><span>{formatDate(item.valid_from)} to {formatDate(item.valid_until)} · {item.state}</span></div>
              <a href={item.document_url}>View document</a></li>)}</ul> : <p className="staff-empty">No agreement is recorded for this partner.</p>}
        </> : <><h2 id="partner-detail-title">Partner details</h2>
          <p>Select a partner to review its agreement history.</p></>}
      </section>
    </div>
    {data.pages && data.pages > 1 && <nav className="staff-pagination" aria-label="Partner pages">
      <span>Page {data.page} of {data.pages} · {data.total} partners</span>
      {data.page! > 1 && <a href={pageUrl(data.page! - 1)}>Previous</a>}
      {data.page! < data.pages && <a href={pageUrl(data.page! + 1)}>Next</a>}
    </nav>}
  </>;
}

function PartnerForm({ action, csrf, partner }: { action: string; csrf: string; partner?: NonNullable<StaffData['selected']> }) {
  return <ActionForm action={action} csrf={csrf} label="Save partner" className="staff-action-form">
    <label>Partner name<input name="name" maxLength={200} required defaultValue={partner?.name} autoComplete="organization" /></label>
    <label>Contact name<input name="contact_name" maxLength={150} required defaultValue={partner?.contact_name} autoComplete="name" /></label>
    <label>Email<input name="email" type="email" maxLength={120} defaultValue={partner?.email || ''} autoComplete="email" /></label>
    <label>Phone<input name="phone" type="tel" maxLength={50} defaultValue={partner?.phone || ''} autoComplete="tel" /></label>
  </ActionForm>;
}

function formatDate(value: string) {
  return new Intl.DateTimeFormat('en-PH', { dateStyle: 'medium', timeZone: 'UTC' }).format(new Date(value));
}

function pageUrl(page: number) {
  const next = new URL(location.href); next.searchParams.set('page', String(page)); return next.toString();
}

function withoutRecord() {
  const next = new URL(location.href);
  for (const key of ['record', 'link_campus', 'link_page', 'goal_draft', 'edit_goal']) next.searchParams.delete(key);
  return next.toString();
}

function Aop({ data, query, onFilter }: { data: StaffData; query: URLSearchParams;
  onFilter: (event: React.FormEvent<HTMLFormElement>) => void }) {
  const summary = data.summary || {};
  const goal = data.selected_goal;
  if (data.goal_editor) return <GoalEditor data={data.goal_editor} csrf={root?.dataset.csrfToken || ''} />;
  return <>
    <header className="staff-heading"><div><p>{data.campus_name || 'University Office'} · {data.year}</p>
      <h1>AOP Goals</h1><p>Track submitted campus commitments against completed eligible activities.</p></div>
      {data.create_url && <a className="staff-button" href={data.create_url}>Create goal</a>}</header>
    {!!data.goal_drafts?.length && <section className="staff-panel">
      <h2>Saved goal drafts</h2>
      <ul className="staff-record-list">{data.goal_drafts.map(draft => <li key={draft.id}>
        <a href={draft.url}>{draft.title}</a>
      </li>)}</ul>
    </section>}
    <section className="staff-summary" aria-label="AOP progress summary">
      {data.role === 'director' && <p><strong>{formatNumber(summary.target)}</strong><span>University target</span></p>}
      <p><strong>{formatNumber(summary.completed)}</strong><span>Completed activities</span></p>
      <p><strong>{formatNumber(summary.remaining)}</strong><span>Remaining activities</span></p>
      {data.role === 'director' && <p><strong>{formatNumber(summary.committed)}</strong><span>Campus commitments</span></p>}
    </section>
    <form className="staff-filters" onSubmit={onFilter} role="search" aria-label="Filter AOP goals">
      <label>AOP year<input type="number" name="year" min={2000} max={9998} defaultValue={data.year} /></label>
      {(data.role === 'director' || data.role === 'admin') && <label>Campus<select name="campus" defaultValue={query.get('campus') || ''}>
        <option value="">All campuses</option>{data.campuses?.map(row => <option key={row.id} value={row.id}>{row.name}</option>)}
      </select></label>}
      <label>Search<input type="search" name="q" maxLength={200} defaultValue={data.q} /></label>
      {data.role === 'director' && <label>Progress status<select name="progress_status" defaultValue={data.progress_status}>
        <option value="">All statuses</option><option value="not_started">Not started</option>
        <option value="in_progress">In progress</option><option value="met">Target met</option>
        <option value="above">Above target</option></select></label>}
      <button className="staff-button" type="submit">Apply filters</button>
    </form>
    <section className="staff-panel" aria-labelledby="aop-table-title">
      <div className="staff-panel-heading"><h2 id="aop-table-title">Published AOP goals</h2>
        <div className="staff-actions"><a href={data.history_url}>AOP history</a><a href={data.csv_url}>Export CSV</a><a href={data.pdf_url}>Export PDF</a></div></div>
      {data.rows?.length ? <div className="staff-table-wrap" role="region" aria-label="Published AOP goals" tabIndex={0}>
        <table><thead><tr><th scope="col">Goal</th><th scope="col">Commitments</th>
          <th scope="col">Target</th><th scope="col">Completed</th><th scope="col">Progress</th><th scope="col">Status</th></tr></thead>
          <tbody>{data.rows.map(row => <tr key={row.id}>
            <th scope="row"><a href={row.url}>{row.title}</a><span className="staff-subtext">{row.description || row.code}</span></th>
            <td>{formatNumber(row.committed)}</td><td>{formatNumber(row.target)}</td><td>{formatNumber(row.completed)}</td>
            <td>{row.rate == null ? 'Not available' : `${row.rate}%`}</td><td>{row.status}</td>
          </tr>)}</tbody></table>
      </div> : <p className="staff-empty">No published goals match these filters.</p>}
    </section>
    {goal && <section className="staff-panel staff-detail" aria-labelledby="aop-detail-title">
      <a className="staff-text-link" href={withoutRecord()}>Back to AOP goals</a>
      <h2 id="aop-detail-title">{goal.title}</h2>
      <p>{goal.code} · {goal.description || 'No goal definition recorded.'}</p>
      <dl className="staff-goal-facts">
        {goal.starts && goal.ends && <div><dt>Goal period</dt><dd>{formatDate(goal.starts)} to {formatDate(goal.ends)}</dd></div>}
        <div><dt>Target</dt><dd>{formatNumber(goal.target)}</dd></div>
        <div><dt>Completed activities</dt><dd>{formatNumber(goal.completed)}</dd></div>
        <div><dt>Remaining</dt><dd>{formatNumber(goal.remaining)}</dd></div>
        <div><dt>Campus commitments</dt><dd>{formatNumber(goal.committed)}</dd></div>
        <div><dt>Progress</dt><dd>{goal.rate == null ? 'Not available' : `${goal.rate}%`}</dd></div>
        <div><dt>Status</dt><dd>{goal.status}</dd></div>
      </dl>
      {goal.edit_url && <a className="staff-text-link" href={goal.edit_url}>Revise AOP goal</a>}
      {goal.commitment_form && <CommitmentForm data={goal.commitment_form} csrf={root?.dataset.csrfToken || ''} />}
      <h3>Campus commitments</h3>
      {goal.commitments.length ? <ul className="staff-record-list">{goal.commitments.map(child => <li key={child.id}>
        <div><strong>{child.campus}</strong><span>{formatNumber(child.target)} activities</span></div>
        {child.link_url && <a href={child.link_url}>Link activities<span className="staff-sr-only"> for {child.campus}</span></a>}
      </li>)}</ul> : <p>No submitted commitments in this scope.</p>}
      {goal.link_form && <ActivityLinks data={goal.link_form} csrf={root?.dataset.csrfToken || ''} />}
      <h3>Linked activities</h3>
      {goal.activities.length ? <ul className="staff-record-list">{goal.activities.map(row => <li key={row.id}>
        <a href={row.url}>{row.title}</a><span>{row.state}</span>
      </li>)}</ul> : <p>No activities are linked to this goal.</p>}
    </section>}
  </>;
}

function GoalEditor({ data, csrf }: { data: GoalEditorData; csrf: string }) {
  type Impact = { token: string; completed_before: number; completed_after: number; excluded: string[] };
  const [impact, setImpact] = useState<Impact>();
  const review = useRef<HTMLElement>(null);
  useEffect(() => { if (impact) review.current?.focus(); }, [impact]);
  const values = data.values;
  return <>
    <a className="staff-text-link" href={withoutRecord()}>Back to AOP goals</a>
    <header className="staff-heading"><div><h1>{data.target_version ? 'Revise AOP goal' : 'Prepare AOP goal'}</h1>
      <p>Set the university activity target and the period when activities count.</p></div></header>
    <section className="staff-panel">
      <ActionForm action={data.url} csrf={csrf} label={data.target_version ? 'Publish revision' : 'Publish goal'}
        submitName="action" submitValue="publish" className="staff-action-form" onResult={result => {
          if (!result.impact) return false;
          setImpact(result.impact as Impact);
          return true;
        }}>
        <input type="hidden" name="version" value={data.version ?? ''} />
        <input type="hidden" name="target_version" value={data.target_version ?? ''} />
        <label>AOP year<input name="year" type="number" required min={1900} max={2100} readOnly={Boolean(data.target_version)} defaultValue={values.year} /></label>
        <label>Goal title<input name="title" required maxLength={255} defaultValue={values.title} /></label>
        <label>Description<textarea name="description" maxLength={4000} rows={4} defaultValue={values.description} /></label>
        <label>Director target<input name="target_value" type="number" required min={1} max={1_000_000_000_000} defaultValue={values.target_value} /></label>
        <label>Start date (Philippine time)<input name="start_date" type="date" required defaultValue={values.start_date} /></label>
        <label>End date (Philippine time)<input name="end_date" type="date" required defaultValue={values.end_date} /></label>
        {impact && <section ref={review} tabIndex={-1} aria-labelledby="aop-impact-heading">
          <h2 id="aop-impact-heading">Review period change</h2>
          <p>Completed activities change from {impact.completed_before} to {impact.completed_after}.</p>
          {!!impact.excluded.length && <ul>{impact.excluded.map((title, index) => <li key={index}>{title}</li>)}</ul>}
          <input type="hidden" name="impact_token" value={impact.token} />
          <label className="staff-check" key={impact.token}><input type="checkbox" name="confirm_period" value="yes" /> Confirm this period change</label>
        </section>}
        <button type="submit" name="action" value="save">Save and finish later</button>
      </ActionForm>
    </section>
  </>;
}

function ActivityLinks({ data, csrf }: { data: NonNullable<GoalDetail['link_form']>; csrf: string }) {
  return <section aria-labelledby="aop-activity-link-heading">
    <h3 id="aop-activity-link-heading">Link activities for {data.campus}</h3>
    {data.items.length ? <ActionForm action={data.url} csrf={csrf} label="Save activity links" className="staff-action-form">
      <input type="hidden" name="version" value={data.version} />
      <input type="hidden" name="goal_version" value={data.goal_version} />
      <fieldset><legend>Campus activities on this page</legend>{data.items.map(item =>
        <label className="staff-check" key={item.id}>
          <input type="checkbox" name="event_id" value={item.id} defaultChecked={item.linked} disabled={!item.allowed} />
          <span>{item.title}<small className="staff-subtext">{item.state}</small></span>
        </label>)}</fieldset>
    </ActionForm> : <p>There are no campus activities on this page.</p>}
    {(data.previous_url || data.next_url) && <nav className="staff-actions" aria-label="Activity link pages">
      {data.previous_url && <a href={data.previous_url}>Previous</a>}
      {data.next_url && <a href={data.next_url}>Next</a>}
    </nav>}
  </section>;
}

function CommitmentForm({ data, csrf }: { data: NonNullable<GoalDetail['commitment_form']>; csrf: string }) {
  return <details className="staff-form-panel"><summary>Record campus commitment</summary>
    <ActionForm action={data.url} csrf={csrf} label="Submit commitment" submitName="action" submitValue="submit" className="staff-action-form">
      <input type="hidden" name="goal_version" value={data.goal_version} />
      <input type="hidden" name="version" value={data.version ?? ''} />
      <label>Target activities<input name="target_value" type="number" min={1} required defaultValue={data.target ?? ''} /></label>
      <label>Notes<textarea name="note" rows={3} maxLength={4000} defaultValue={data.note || ''} /></label>
      <button className="staff-button staff-button--quiet" name="action" value="save" type="submit">Save and finish later</button>
    </ActionForm>
  </details>;
}

function Management({ data }: { data: StaffData }) {
  return <>
    <header className="staff-heading"><div><p>University Office</p><h1>Management</h1>
      <p>Review system status and open authorized management tools.</p></div></header>
    <section className="staff-panel staff-system-status" aria-labelledby="system-status-title">
      <h2 id="system-status-title">System status</h2><p><span className={`staff-status ${data.database_status === 'Connected' ? 'is-ready' : 'is-unavailable'}`}>
        {data.database_status}</span></p>
    </section>
    {!!data.configuration?.length && <section className="staff-panel" aria-labelledby="institutional-configuration-title">
      <h2 id="institutional-configuration-title">Institutional configuration</h2>
      <dl className="staff-goal-facts">{data.configuration.map(row => <div key={row.label}>
        <dt>{row.label}</dt><dd>{row.value}</dd>
      </div>)}</dl>
    </section>}
    <section className="staff-panel" aria-labelledby="management-tools-title">
      <h2 id="management-tools-title">Management tools</h2>
      <ul className="staff-tool-list">{data.actions?.map(action => <li key={action.url}>
        <a href={action.url}>{action.label}<span aria-hidden="true">Open</span></a>
      </li>)}</ul>
    </section>
  </>;
}

function Help({ data, query, onFilter }: { data: StaffData; query: URLSearchParams;
  onFilter: (event: React.FormEvent<HTMLFormElement>) => void }) {
  const groups = data.groups || {};
  const article = data.article;
  return <>
    <header className="staff-heading"><div><p>Support</p><h1>How to use the Hub</h1>
      <p>Find instructions for the workspaces and actions available to your role.</p></div></header>
    <form className="staff-filters staff-help-search" onSubmit={onFilter} role="search" aria-label="Search help guides">
      <label>Search help<input type="search" name="q" maxLength={200} defaultValue={data.query} /></label>
      <button className="staff-button" type="submit">Search</button>
    </form>
    <div className="staff-content-grid staff-help-grid">
      <nav className="staff-panel staff-help-nav" aria-label="Help topics">
        {Object.entries(groups).map(([group, topics]) => <section key={group}>
          <h2>{group}</h2><ul>{topics.map(topic => <li key={topic.slug}>
            <a href={`/help/${encodeURIComponent(topic.slug)}${query.get('q') ? `?q=${encodeURIComponent(query.get('q')!)}` : ''}`}
              aria-current={article?.slug === topic.slug ? 'page' : undefined}>{topic.title}</a>
          </li>)}</ul>
        </section>)}
        {data.total === 0 && <p className="staff-empty">No guides match that search.</p>}
      </nav>
      <article className="staff-panel staff-help-article">
        {article ? <><h2>{article.title}</h2><p>{article.summary}</p>
          <ol>{article.steps.map((step, index) => <li key={`${index}-${step}`}>{step}</li>)}</ol>
          {article.warnings.length > 0 && <section className="staff-help-notes"><h3>Keep in mind</h3>
            <ul>{article.warnings.map(note => <li key={note}>{note}</li>)}</ul></section>}
          {article.actions.length > 0 && <nav className="staff-actions" aria-label="Related actions">
            {article.actions.map(action => <a key={action.url} href={action.url}>{action.label}</a>)}
          </nav>}
          {data.related && data.related.length > 0 && <p className="staff-help-related">Related guides: {data.related.map((item, index) => <React.Fragment key={item.slug}>
            {index > 0 ? ', ' : ''}<a href={`/help/${encodeURIComponent(item.slug)}`}>{item.title}</a>
          </React.Fragment>)}</p>}
        </> : <><h2>Choose a guide</h2><p>Select a topic to see its instructions.</p></>}
      </article>
    </div>
  </>;
}

function AdminWorkspace({ data }: { data: StaffData }) {
  const params = new URL(location.href).searchParams;
  const rawTab = params.get('tab');
  const tab = rawTab === 'skills' || rawTab === 'settings' ? rawTab : 'users';
  const rawSub = params.get('sub');
  const sub = rawSub === 'deactivated' || rawSub === 'log' ? rawSub : 'active';
  const catTab = params.get('cat') === 'categories' ? 'categories' : 'skills';
  const catStatus = params.get('cat_status') === 'archived' ? 'archived' : 'active';
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(1);
  const [campus, setCampus] = useState('');
  const [role, setRole] = useState('');
  const [affiliation, setAffiliation] = useState('');
  const [selected, setSelected] = useState<AdminUser | null>(null);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [createFormHtml, setCreateFormHtml] = useState('');
  const [createError, setCreateError] = useState('');
  const recordDialog = useRef<HTMLDialogElement>(null);
  const createDialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const dialog = recordDialog.current;
    if (selected && dialog && !dialog.open) dialog.showModal();
    return () => { if (dialog?.open) dialog.close(); };
  }, [selected]);
  useEffect(() => {
    const dialog = createDialog.current;
    if (createOpen && dialog && !dialog.open) dialog.showModal();
    return () => { if (dialog?.open) dialog.close(); };
  }, [createOpen]);
  const csrf = root?.dataset.csrfToken || '';
  const urls = data.urls || {};
  const users = data.users || [];
  const deactivated = data.deactivated || [];
  const rows = sub === 'deactivated' ? deactivated : users;
  const visible = rows.filter(item =>
    (!search || item.name.toLowerCase().includes(search.toLowerCase())
      || item.email.toLowerCase().includes(search.toLowerCase())) &&
    (!campus || item.campus === campus) && (!role || item.role === role) &&
    (!affiliation || item.affiliation === affiliation));
  const PAGE_SIZE = 10;
  const totalPages = Math.max(1, Math.ceil(visible.length / PAGE_SIZE));
  const safePage = Math.min(page, totalPages);
  const paged = visible.slice((safePage - 1) * PAGE_SIZE, safePage * PAGE_SIZE);
  useEffect(() => { setPage(1); }, [search, campus, role, affiliation]);
  useEffect(() => { setPage(current => Math.min(Math.max(1, current), totalPages)); }, [visible.length]);
  const roles = Array.from(new Set([...users, ...deactivated].map(item => item.role))).sort();
  const items = (catTab === 'skills' ? data.skills || [] : data.categories || []).filter(item =>
    item.active === (catStatus === 'active') && (!search || item.name.toLowerCase().includes(search.toLowerCase())));
  const token = <input type="hidden" name="csrf_token" value={csrf} />;
  function sectionLink(changes: Record<string, string>) {
    const next = new URL(location.href);
    for (const [key, value] of Object.entries(changes)) {
      value ? next.searchParams.set(key, value) : next.searchParams.delete(key);
    }
    return next.toString();
  }
  async function openCreate() {
    setCreateOpen(true); setCreateFormHtml(''); setCreateError('');
    try {
      const response = await fetch(urls.create_user, { credentials: 'same-origin' });
      if (!response.ok) throw new Error('Could not open the create account form.');
      const doc = new DOMParser().parseFromString(await response.text(), 'text/html');
      const form = Array.from(doc.querySelectorAll('form')).find(
        candidate => candidate.querySelector('[name="name"]') && candidate.querySelector('[name="email"]'));
      if (!form) throw new Error('Create account form was not found.');
      form.setAttribute('action', urls.create_user);
      setCreateFormHtml(form.outerHTML);
    } catch (error) {
      setCreateError(error instanceof Error ? error.message : 'Could not open the create account form.');
    }
  }
  const tabs: Array<[string, string]> = [['users', 'User Accounts'],
    ['skills', 'Skills & Categories'], ['settings', 'System Settings']];

  return <div className="psu-admin-board">
    <div className="psu-admin-head">
      <div><div className="psu-admin-eyebrow"><span className="psu-admin-badge">Director access</span>
        <span>Manage accounts, system settings, and activity logs.</span></div>
        <h2>Director administration</h2></div>
    </div>
    <nav className="psu-admin-tabs" aria-label="Director administration sections">{tabs.map(([key, label]) =>
      <a key={key} href={sectionLink({ tab: key })} aria-current={tab === key ? 'page' : undefined}>{label}</a>)}
    </nav>

    {tab === 'users' && <div className="psu-admin-section">
      <div className="psu-admin-section-head">
        <p>Account directory only — not an approval dashboard. Export includes all accounts regardless of list filters and excludes passwords.</p>
        <div className="psu-admin-actions">
          {urls.create_user && <button className="psu-admin-button" type="button" onClick={openCreate}>+ Add User</button>}
          {urls.import_users && <a className="psu-admin-button psu-admin-button--quiet" href={urls.import_users}>Import Users</a>}
          {urls.export_users && <a className="psu-admin-button psu-admin-button--quiet" href={urls.export_users}>Export All Accounts</a>}
        </div>
      </div>
      <nav className="psu-admin-subtabs" aria-label="Account views">
        <a href={sectionLink({ sub: 'active' })} aria-current={sub === 'active' ? 'page' : undefined}>Active Users ({data.active_total ?? users.length})</a>
        <a href={sectionLink({ sub: 'deactivated' })} aria-current={sub === 'deactivated' ? 'page' : undefined}>Deactivated Users ({data.deactivated_total ?? deactivated.length})</a>
        <a href={sectionLink({ sub: 'log' })} aria-current={sub === 'log' ? 'page' : undefined}>Activity Log</a>
      </nav>
      {sub === 'log' ? <div className="psu-admin-table-wrap" tabIndex={0} role="region" aria-label="Activity log">
        <table><thead><tr><th scope="col">Time</th><th scope="col">Actor</th><th scope="col">Action</th>
          <th scope="col">Target</th><th scope="col">Details</th></tr></thead>
          <tbody>{(data.audit || []).length ? (data.audit || []).map(row => <tr key={row.id}>
            <td>{row.at ? new Intl.DateTimeFormat('en-PH', { dateStyle: 'medium', timeStyle: 'short' }).format(new Date(row.at)) : 'Not recorded'}</td>
            <td>{row.actor}</td><td>{row.action}</td><td>{row.target}</td><td>{row.details || '—'}</td>
          </tr>) : <tr><td colSpan={5}>No recorded administrative actions.</td></tr>}</tbody></table>
      </div> : <>
        <div className="psu-admin-filters">
          <input type="search" aria-label="Search name or email" placeholder="Search name or email..."
            value={search} onChange={event => setSearch(event.target.value)} />
          <select aria-label="Filter by campus" value={campus} onChange={event => setCampus(event.target.value)}>
            <option value="">All Campuses</option>
            {(data.campuses || []).map(row => <option key={row.id} value={row.name}>{row.name}</option>)}
          </select>
          <select aria-label="Filter by role" value={role} onChange={event => setRole(event.target.value)}>
            <option value="">All Roles</option>{roles.map(item => <option key={item} value={item}>{item}</option>)}
          </select>
          <select aria-label="Filter by college affiliation" value={affiliation}
            onChange={event => setAffiliation(event.target.value)}>
            <option value="">All College Affiliations</option>
            {(data.affiliations || []).map(item => <option key={item} value={item}>{item}</option>)}
          </select>
        </div>
        {visible.length ? <div className="psu-admin-table-wrap" tabIndex={0} role="region" aria-label="Accounts">
          <table><thead><tr><th scope="col">Name</th><th scope="col">Email</th><th scope="col">Role</th>
            <th scope="col">Campus</th><th scope="col">Status</th><th scope="col">Action</th></tr></thead>
            <tbody>{paged.map(row => <tr key={row.id}>
              <th scope="row">{row.name}</th><td>{row.email}</td><td>{row.role}</td>
              <td>{row.campus}</td>
              <td><span className={`psu-admin-badge psu-admin-badge--${row.status === 'Active' ? 'success' : 'neutral'}`}>{row.status}</span>
                {row.reactivation_requested && <span className="psu-admin-badge psu-admin-badge--warning">Reactivation Requested</span>}</td>
              <td><div className="psu-admin-row-actions"><button className="psu-admin-action" type="button"
                onClick={() => { setSelected(row); setConfirmDelete(false); }}>View Record</button>
                {row.deactivate_url && <form method="post" action={row.deactivate_url}>{token}
                  <button className="psu-admin-action psu-admin-action--danger" type="submit">Deactivate</button></form>}
                {row.reactivate_url && <form method="post" action={row.reactivate_url}>{token}
                  <button className="psu-admin-action" type="submit">Reactivate</button></form>}
                {row.delete_url && <form method="post" action={row.delete_url}>{token}
                  <button className="psu-admin-action psu-admin-action--danger" type="submit"
                    onClick={event => { if (!window.confirm('Permanently delete this account?')) event.preventDefault(); }}>Delete</button></form>}
              </div></td>
            </tr>)}</tbody></table>
        </div> : <div className="psu-admin-empty"><p>No Matching Accounts Found</p>
          <p>Adjust your search or campus, role, and college affiliation filters.</p>
          <button className="psu-admin-button" type="button" onClick={() => { setSearch(''); setCampus(''); setRole(''); setAffiliation(''); }}>Clear filters</button>
        </div>}
        <div className="psu-admin-table-foot"><span>Showing {paged.length} of {visible.length} accounts · Page {safePage} of {totalPages}</span>
          {totalPages > 1 && <nav className="psu-admin-pagination" aria-label="Account pages">
            <button className="psu-admin-action" type="button" disabled={safePage <= 1} onClick={() => setPage(safePage - 1)}>Previous</button>
            <button className="psu-admin-action" type="button" disabled={safePage >= totalPages} onClick={() => setPage(safePage + 1)}>Next</button>
          </nav>}
        </div>
      </>}
    </div>}

    {tab === 'skills' && <div className="psu-admin-section">
      <div className="psu-admin-subtabs"><a href={sectionLink({ cat: 'skills' })} aria-current={catTab === 'skills' ? 'page' : undefined}>Skills</a>
        <a href={sectionLink({ cat: 'categories' })} aria-current={catTab === 'categories' ? 'page' : undefined}>Activity Categories</a>
        <span className="psu-admin-count">{items.length} {catTab === 'skills' ? 'skill(s)' : 'category(ies)'} · Alphabetical</span></div>
      <div className="psu-admin-filters">
        <input type="search" aria-label="Search skills or categories" placeholder="Search alphabetically..."
          value={search} onChange={event => setSearch(event.target.value)} />
        <select aria-label="Filter by status" value={catStatus}
          onChange={event => { const next = new URL(location.href); event.target.value
            ? next.searchParams.set('cat_status', event.target.value) : next.searchParams.delete('cat_status');
            next.searchParams.set('tab', 'skills'); location.assign(next.toString()); }}>
          <option value="active">Active</option><option value="archived">Archived</option>
        </select>
      </div>
      {catTab === 'skills' && urls.skill_new && <p><a className="psu-admin-button" href={urls.skill_new}>+ Add Skill</a></p>}
      {catTab === 'categories' && <form className="psu-admin-inline-form" method="post" action={urls.category_create}>
        {token}<input name="name" maxLength={50} placeholder="New category name..." required />
        <button className="psu-admin-button" type="submit">Add Category</button></form>}
      {items.length ? <ul className="psu-admin-list">{items.map(item => <li key={item.id}>
        <div><strong>{item.name}</strong>
          <small>{catTab === 'skills'
            ? `Interests: ${(item.interests || []).join(', ') || 'Not recorded'} · ${item.volunteers || 0} volunteers · ${item.activities} activities`
            : `${item.activities} activities`}</small></div>
        <div className="psu-admin-row-actions">
          {item.edit_url && <a className="psu-admin-action" href={item.edit_url}>Edit Interests</a>}
          <form method="post" action={item.archive_url}>{token}
            <button className="psu-admin-action" type="submit">{item.active ? 'Archive' : 'Restore'}</button></form>
        </div>
      </li>)}</ul> : <div className="psu-admin-empty"><p>No Matching Items</p>
        <p>Clear your search or switch between Active and Archived status.</p></div>}
    </div>}

    {tab === 'settings' && <div className="psu-admin-section psu-admin-settings">
      <section className="psu-admin-card"><h3>Operational Settings</h3>
        <p>Current university-wide operational limits.</p>
        <form method="post" action={urls.settings}>{token}
          <label>Max Slots per Event (1–10,000)
            <input name="max_slots_per_event" type="number" min={1} max={10000}
              defaultValue={data.settings?.max_slots ?? 50} required /></label>
          <label>Minimum Password Length (8–128)
            <input name="default_password_length" type="number" min={8} max={128}
              defaultValue={data.settings?.min_password ?? 10} required /></label>
          <button className="psu-admin-button" type="submit">Save Settings</button>
        </form>
      </section>
      <section className="psu-admin-card"><h3>College Affiliations</h3>
        <p>University-wide choices used in account forms and filters; not the campus department directory.</p>
        <form className="psu-admin-inline-form" method="post" action={urls.settings}>{token}
          <input name="college_affiliation_add" maxLength={150} placeholder="Add college affiliation..." required />
          <button className="psu-admin-button" type="submit">Add Affiliation</button></form>
        <ul className="psu-admin-list">{(data.affiliations || []).map(item => <li key={item}>
          <span>{item}</span>
          <form method="post" action={urls.settings}>{token}
            <input type="hidden" name="college_affiliation_remove" value={item} />
            <button className="psu-admin-action psu-admin-action--danger" type="submit">Remove</button></form>
        </li>)}</ul>
      </section>
    </div>}

    {selected && <dialog ref={recordDialog} className="psu-admin-drawer" onClose={() => { setSelected(null); setConfirmDelete(false); }}
      aria-label={`User record ${selected.name}`}>
      <header className="psu-admin-drawer-head"><div><p>USER RECORD</p><h3>{selected.name}</h3></div>
        <button className="psu-admin-drawer-back" type="button"
          onClick={() => { setSelected(null); setConfirmDelete(false); }}>← Back</button></header>
      <div className="psu-admin-drawer-body">
        <dl className="psu-admin-drawer-kv">
          <div><dt>Name</dt><dd>{selected.name}</dd></div>
          <div><dt>Email</dt><dd>{selected.email}</dd></div>
          <div><dt>Role</dt><dd>{selected.role}</dd></div>
          <div><dt>Campus</dt><dd>{selected.campus}</dd></div>
          <div><dt>College Affiliation</dt><dd>{selected.affiliation}</dd></div>
          <div><dt>Status</dt><dd><span className={`psu-admin-badge psu-admin-badge--${selected.status === 'Active' ? 'success' : 'neutral'}`}>{selected.status}</span></dd></div>
        </dl>
        {selected.reactivation_requested && <div className="psu-admin-drawer-note psu-admin-drawer-note--warn">
          <strong>Reactivation Request Pending</strong>
          <p>This volunteer submitted a reactivation request after account deactivation.</p>
        </div>}
        {selected.protected && <div className="psu-admin-drawer-note">
          Protected account: the signed-in user and the final active Director cannot be deactivated or deleted.
        </div>}
        {selected.status === 'Deactivated' && <div className="psu-admin-drawer-note psu-admin-drawer-note--warn">
          {selected.delete_eligible
            ? `Eligible for permanent deletion (${selected.days_deactivated} days deactivated).`
            : `Permanent deletion requires 30 days deactivated (${selected.days_deactivated ?? 0} days elapsed).`}
        </div>}
        {confirmDelete && selected.delete_url && <div className="psu-admin-drawer-note psu-admin-drawer-note--danger">
          <strong>Confirm Permanent Deletion</strong>
          <p>Permanent deletion cannot be undone. All personal account credentials will be erased.</p>
          <form method="post" action={selected.delete_url}>{token}
            <button className="psu-admin-drawer-action psu-admin-drawer-action--danger" type="submit">Permanently Delete Account</button>
          </form>
        </div>}
        <div className="psu-admin-drawer-actions">
          <a className="psu-admin-drawer-action" href={selected.edit_url}>Edit Account</a>
          <a className="psu-admin-drawer-action" href={selected.reset_url}>Reset Password</a>
          {selected.deactivate_url && <form method="post" action={selected.deactivate_url}>{token}
            <button className="psu-admin-drawer-action psu-admin-drawer-action--danger" type="submit">Deactivate Account</button></form>}
          {selected.reactivate_url && <form method="post" action={selected.reactivate_url}>{token}
            <button className="psu-admin-drawer-action psu-admin-drawer-action--primary" type="submit">Reactivate Account</button></form>}
          <button className={`psu-admin-drawer-action${selected.delete_url ? ' psu-admin-drawer-action--danger' : ' psu-admin-drawer-action--disabled'}`}
            type="button" disabled={!selected.delete_url} onClick={() => setConfirmDelete(true)}>
            Permanent Delete (30-Day Rule)</button>
        </div>
      </div>
    </dialog>}

    {createOpen && <dialog ref={createDialog} className="psu-admin-drawer" onClose={() => setCreateOpen(false)} aria-label="Create account">
      <header className="psu-admin-drawer-head"><div><p>CREATE ACCOUNT</p><h3>New user account</h3></div>
        <button className="psu-admin-drawer-back" type="button" onClick={() => setCreateOpen(false)}>← Back</button></header>
      <div className="psu-admin-drawer-body">
        {createError && <div className="psu-admin-drawer-note psu-admin-drawer-note--danger">{createError}</div>}
        {!createError && !createFormHtml && <p role="status">Loading create account form…</p>}
        {createFormHtml && <div className="psu-admin-create-form"
          dangerouslySetInnerHTML={{ __html: createFormHtml }} />}
      </div>
    </dialog>}
  </div>;
}

function Drafts({ data }: { data: StaffData }) {
  const [type, setType] = useState('all');
  const [discarding, setDiscarding] = useState('');
  const [failure, setFailure] = useState('');
  async function discard(row: DraftRow) {
    if (!row.discard_url || discarding || !window.confirm(`Discard “${row.title}” (${row.reference}) and its saved uploads? This cannot be undone.`)) return;
    setDiscarding(row.key);
    setFailure('');
    try {
      const response = await fetch(row.discard_url, { method: 'DELETE', redirect: 'error',
        headers: { 'X-CSRFToken': root?.dataset.csrfToken || '' } });
      if (response.status !== 204) throw new Error();
      location.reload();
    } catch {
      setFailure('Could not confirm discard. Refresh to check your saved drafts.');
      setDiscarding('');
    }
  }
  const drafts = data.drafts || [];
  const shown = type === 'all' ? drafts : drafts.filter(row => row.type === type);
  const tabs: Array<[string, string]> = [['all', 'All Drafts'], ['Proposals', 'Proposals'],
    ['Activities', 'Activities'], ['Reports', 'Reports']];
  return <div className="dr-board">
    <header className="dr-head">
      <div><h1>Saved Drafts</h1>
        <p>Resume unfinished work across Proposals, Activities and Reports. Both this view and the owning workspace resume the exact same draft.</p></div>
      <a className="dr-button dr-button--quiet" href={data.urls?.overview || '/workspaces/home'}>← Back to Overview</a>
    </header>
    <div className="dr-notice"><strong>Saved — all entered values and staged uploads preserved</strong>
      <p>A local save failure keeps entries in place. A record changed elsewhere must be reviewed before overwriting.</p></div>
    <section className="dr-card">
      <div className="dr-card-head"><h2>Draft register</h2>
        <p>Informational exclusions are shown; campus-private drafts remain hidden from the Director.</p></div>
      <nav className="dr-tabs" aria-label="Draft categories">{tabs.map(([key, label]) =>
        <button key={key} type="button" onClick={() => setType(key)}
          aria-pressed={type === key} className={type === key ? 'is-active' : ''}>{label}</button>)}
      </nav>
      {failure && <p role="alert">{failure}</p>}
      {shown.length ? <div className="dr-table-wrap" tabIndex={0} role="region" aria-label="Saved drafts">
        <table><thead><tr><th scope="col">Draft type</th><th scope="col">Title &amp; reference</th>
          <th scope="col">Campus</th><th scope="col">Last saved</th><th scope="col">Completion blockers</th>
          <th scope="col">Informational exclusions</th><th scope="col">Action</th></tr></thead>
          <tbody>{shown.map(row => <tr key={row.key}>
            <td><span className="dr-badge">{row.type}</span></td>
            <th scope="row">{row.title}<span className="dr-mono">{row.reference}</span></th>
            <td>{row.campus}</td>
            <td>{row.saved_at ? new Intl.DateTimeFormat('en-PH', {
              day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit',
            }).format(new Date(row.saved_at)) : 'Not recorded'}</td>
            <td>{row.blockers}</td><td>{row.exclusions}</td>
            <td><div className="dr-actions">
              <a className="dr-action" href={row.resume_url}>Resume</a>
              {row.discard_url && <button type="button" className="dr-action" disabled={!!discarding}
                aria-label={`Discard ${row.title}, ${row.reference}`} onClick={() => discard(row)}>
                {discarding === row.key ? 'Discarding…' : 'Discard'}
              </button>}
            </div></td>
          </tr>)}</tbody></table>
      </div> : <div className="dr-empty"><p>No Saved Drafts</p>
        <p>There are no unpublished drafts in this category. Start work in Proposals, Activities or Reports.</p></div>}
      <div className="dr-table-foot"><span>{shown.length} draft(s) shown</span>
        <span>Drafts are saved in the workspace, not in browser memory.</span></div>
    </section>
  </div>;
}

function screenTitle(screen: string) {
  return ({ partners: 'Partners & MOAs', aop: 'AOP Goals', management: 'Management',
    help: 'How to use the Hub', admin: 'Director administration', drafts: 'Saved Drafts' } as Record<string, string>)[screen] || 'Workspace';
}

if (root) createRoot(root).render(<StaffApp />);
