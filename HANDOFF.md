# PSU Volunteer Hub — Continuation Handoff

## Current handoff, 3 January 2027 (PHT)

### Resume here

Populated proposal and masterlist details passed in production for both
Director and Coordinator. The only remaining production check is the
automatic transition to **Ended** for both roles.

Use the same existing activity in both sessions. Record its reference,
scheduled end time in PHT and status before it ends. After the scheduled
end, check that both roles show **Ended** and that the status persists
after refresh. Record any delay or discrepancy. Keep the check read-only
and leave the schedule unchanged.

### Production verification for `601a9dce`, 3 January 2027 (PHT)

Local `New-Flow`, `origin/New-Flow` and `thesis/New-Flow` matched
`601a9dce1bf7d4a815058a6cb51fee3e0c00316d`. Railway confirmed that
`PSU-Volunteer-Hub-Demo` was running production deployment
`4913372a-8b48-4c66-bdaa-44bdc0bbc058` with status `SUCCESS`.
On both domains, home and sign-in returned 200, protected routes and APIs
rejected signed-out access as expected, and all 16 checked assets matched
the tested build.

In Brave on the public site, the signed-in Director opened Lingayen's
approved 2027 masterlist `ML-2027-0001` v1. The finalized record was
read-only and covered seven proposals across six implementing units.

- All seven detail panels matched their rows by reference, version and
  implementing unit. All showed complete proof with approval reference
  `D-0001` dated 2 January 2027. The history displayed six events.
- Refresh restored the selected proposal `DP-2027-0008` v2 and its approval
  details. No blank panels appeared.
- Proposal PDF and proof links were visible. File contents were not checked.
  No production records changed.

### Brave fix deployment, 3 January 2027 (PHT)

The Brave fix is live. On 3 January, local `New-Flow`, `origin/New-Flow`
and `thesis/New-Flow` all matched `14a15c8ff4df3560db05634c52202d86f520186a`.
Railway reported `SUCCESS` for that commit on `PSU-Volunteer-Hub-Demo`
in production, deployment `c843cbf7-8875-466f-af9b-b835bc5e87ad`.
No migration or further Brave fix is pending.

### Brave fix and local regression checks, 2–3 January 2027 (PHT)

Brave's cosmetic filters matched `.ad-head`, `.ad-tabs`, `.ad-section`
and `.ad-button`. The Director saw a blank Administration panel even though
the standalone create page loaded. The fix renamed the administration
classes in `ui/staff/main.tsx` and `ui/staff/staff.css` to use `psu-admin-`.

- Simulated filtering in [qa_batch_90.py](tests/qa_batch_90.py) reproduced
  the missing Add User button before the fix. All 47 targeted tests passed
  afterward, including role checks, Escape and focus return at 1366, 1440,
  1920, 390 and 320 pixels. TypeScript and the React production build passed.
- The local Brave and Chromium comparison covered 22 Director and 23
  Coordinator views. No rendered elements matched the 14,133 generic
  cosmetic selectors checked from Brave's default and first-party lists.
  No browser errors or differences in visible control counts were found.

### Production verification for `14a15c8f`, 2–3 January 2027 (PHT)

- On the [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app), home and
  sign-in returned 200. Protected routes redirected signed-out requests
  to sign-in or returned 401. All 16 checked assets matched the tested
  build byte for byte on each domain.
- In signed-in Brave on the public site, all 10 sidebar destinations
  rendered for each role with Shields unchanged. The nine shared pages
  were Home, Annual Proposals, Activities, Reports & Analytics, Calendar,
  Tasks and reviews, Saved Drafts, How to use the Hub and About the Hub.
- **Director** — Administration displayed User Accounts and Add User.
  The New user account dialog opened and Escape returned to the directory.
- **Coordinator (Lingayen)** — Partners and an agency detail loaded.
  Verified the annual call, submissions, populated proposal and masterlist
  details, Prepare Activity, and Summary, Participants, Attendance, Documents
  and Results for an activity. Reports, Forms, all four analytics views,
  all three task queues, both notification lists and all 20 help articles
  rendered. The session returned to the Coordinator overview.

These were read-only checks of existing sessions. No forms were submitted,
accounts created or records changed. Password login and write workflows
were outside this production check.

## Previous handoff, 2 January 2027 (PHT)

### Batch 90 deployment

Batch 90 shipped as `063e156b` on both New-Flow remotes. Railway production
deployment `69c3da73-3a8f-4d80-9552-95c19600c54d` succeeded. All 16 checked
assets matched on both domains. In signed-in Brave the Administration panel
was blank while the standalone create page loaded.

### Batch 90 before publication

Batch 90 passed local verification on `New-Flow` based on `d97deb90`.
Before publication, both remotes matched that base and Railway reported
deployment `0b0a2106-fc40-4aa7-997e-a9f70d87a146` successful.
No migration is needed.

- Coordinators see ended AOP goals disabled during activity creation.
  Resubmissions retain the original proposal reference. Only the newest
  revision counts in the active list and draft membership. Earlier decisions,
  frozen membership and links to superseded records remain available.
- Directors can add shared documents before recording proof. Uploading keeps
  the selection and unsaved inputs. Open task totals exclude waiting and
  completed reminders. Changed evidence can still trigger a fresh review.
  The overview API rejects years outside 2000 to 2100 before loading goals.
- All 1,748 collected tests passed across grouped runs and one rerun.
  The first run had 1,747 passes and one missing test upload directory.
  The affected Railway year case passed with a dedicated upload directory
  on a fresh loopback MariaDB instance. Both disposable servers shut down.
  No skips remained. Matplotlib emitted repeated pyparsing deprecations.
- TypeScript, React build, pip check and both additional checks in
  [qa_batch_90.py](tests/qa_batch_90.py) passed. The local Director could
  open Add User under Administration, User Accounts in Chromium and Brave
  at 1366, 1440, 1920, 390 and 320 pixels.

### Previous deployment

Railway verification passed for **`80bf437a`**, which retains the Batch 89
changes (`d74ae2f8`). Both `origin` and `thesis` were verified at `80bf437a`
on `New-Flow` before this update.
Railway deploys automatically from `thesis/New-Flow`. No migration was needed.
Prioritize desktop web for both Director and Coordinator.

When upcoming or ongoing activities are available, check their transition
to Ended in production for both roles. The populated proposal and masterlist
detail checks from Batch 87 also remain open. Keep production checks
read-only and use local fixtures for posting, attendance and evidence changes.

### Railway verification for `80bf437a` on 2 January 2027 (PHT)

Railway reported `SUCCESS` for deployment `978db25c-f53f-4e55-9852-3f1422d160c1`.
The running production container for `PSU-Volunteer-Hub-Demo` confirmed
branch `New-Flow` and commit `80bf437a2694be5ae71239d6fecbb979886fd249`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Signed-out attendance requests redirected to login
  (302). The API returned 401 JSON with the login URL and a no-store header.
  All eight Activities assets matched the tested build on each domain.
- Read-only application sessions passed Activities, Calendar and Q4 2026
  Analytics page checks. The Director could select all nine campuses and
  saw 87 activities in 2026. The Coordinator stayed within the assigned campus
  for all nine filters and saw 11 activities in 2026. Both 2027 lists were
  empty. A separate Director reached the Terms gate.
- Attendance totals and certificate eligibility matched saved records for
  both roles. The two sampled rosters had 15 of 25 and 0 of 24 participants
  eligible. The Director received aggregate totals without individual rows
  or a submission URL. Named searches returned 403 for the Director.
  Coordinator row-level eligibility matched the totals.
- Live browser password login and production writes were untested. Temporary
  SSH access was revoked and production records were unchanged.

### Railway verification for `9ebe5bc8` on 2 January 2027 (PHT)

Railway reported `SUCCESS` for deployment `24e3607b-afeb-46a4-b383-3eebee80496d`.
The running production container for `PSU-Volunteer-Hub-Demo` confirmed
branch `New-Flow` and commit `9ebe5bc8ebb5e10ae5cec7552eea6f60b89817e5`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Signed-out attendance requests redirected to login
  (302). The API returned 401 JSON with the login URL and a no-store header.
  All eight Activities assets matched the tested build on each domain.
- Read-only sessions passed Activities, Calendar and Q4 2026 Analytics page
  checks. The Director could select all nine campuses and saw 87 activities
  in 2026. The Coordinator stayed within the assigned campus for all nine
  filter values and saw 11 activities in 2026. Both 2027 lists were empty.
  A separate Director reached the Terms gate.
- For both roles, attendance and certificate eligibility matched saved
  records on two sample rosters. The eligible counts were 15 of 25 and
  0 of 24. Director responses contained only totals and no submission URL.
  Named searches returned 403 for the Director. Coordinator row-level
  eligibility matched the totals.
- Live browser password login and production writes were untested. Temporary
  SSH access was revoked and production records were unchanged.

### Railway verification for `0d7bc7e7` on 2 January 2027 (PHT)

Railway reported `SUCCESS` for deployment `30cb973c-30aa-4cc8-af01-ebe01531270e`.
The running production container for `PSU-Volunteer-Hub-Demo` confirmed
`New-Flow` and commit `0d7bc7e78796dc4bc327c763a0c8944803e48c89`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) served home
  and login (200). Signed-out attendance requests redirected to login (302).
  The API returned 401 JSON with the login URL and a no-store header.
  All eight Activities assets matched the tested build on both domains.
- Read-only application sessions passed Activities, Calendar and Q4 2026
  Analytics page checks. The Director could filter across all nine campuses
  and saw 87 activities in 2026. The Coordinator stayed scoped to the
  assigned campus for all nine filter values and saw 11 activities in 2026.
  Both 2027 lists were empty. A separate Director reached the Terms gate.
- Attendance and eligibility totals matched saved records for both roles.
  The two sampled rosters had 15 of 25 and 0 of 24 participants eligible
  for certificates. The Director received aggregate data only, no submission
  URL and HTTP 403 for named searches. Coordinator row-level eligibility
  matched the totals.
- Live browser password login and production writes were untested. Temporary
  SSH access was revoked and production records were unchanged.

### Railway verification for `21f0d23b` on 2 January 2027 (PHT)

Railway reported `SUCCESS` for deployment `3e645e18-8873-4df2-af10-f109471edcf2`.
The running production container for `PSU-Volunteer-Hub-Demo` confirmed
branch `New-Flow` and commit `21f0d23bb155921b38356ebfeacd11f49cecfa84`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Signed-out attendance page requests redirected to
  login (302). The API returned 401 JSON with the login URL and a no-store
  header. All eight Activities assets matched the tested build on each domain.
- Read-only sessions inside the service passed Activities, Calendar and
  Q4 2026 Analytics page checks. The Director could select all nine campuses.
  The Coordinator stayed within the assigned campus for all nine filter
  values. The Director saw 87 activities in 2026 and the Coordinator saw 11.
  Both 2027 lists were empty. Another Director reached the Terms gate.
- For each role, the two sampled rosters had 15 of 25 and 0 of 24 participants
  eligible for certificates. Attendance and eligibility totals matched saved
  records. The Director received aggregate data only on Participants and
  Attendance, with no submission URL. Named searches returned 403. Coordinator
  row-level eligibility matched the totals.
- Live browser password login and production writes were untested. Temporary
  SSH access was revoked and production records were unchanged.

### Batch 89 changes (`d74ae2f8`)

- The [Activities API](app/routes/api_v1_activities.py) now counts PSU
  volunteers and external participants together in Director attendance
  totals. It excludes cancelled registrations and returns no participant
  rows or submission URL on the Director's Participants and Attendance tabs.
  The [workspace](ui/activities/main.tsx) shows an aggregate summary on those
  tabs, removing the empty editor, false zero counts and unnecessary pager.
- Both roles see certificate eligibility totals. Coordinators can also see
  eligibility on individual records. The API and volunteer profile use the
  same [registration rules](app/models/event.py). Eligibility requires an
  approved activity, a saved present mark and either completed registration
  or confirmed registration at or after the scheduled end. No certificates are
  issued by this change.
- Coordinator attendance shows unsaved marks and warns when saving would
  include changes outside the visible rows. Saved eligibility stays separate
  from provisional counts. Attendance labels distinguish excused, absent,
  unmarked and system-default outcomes. External references appear alongside
  names. Roster filters clear when switching activities or views, and invalid
  participant types fall back to all participants. Searching the Documents
  attendance preview preserves the participant list and shows how many
  records the search covers. Both roles refresh at attendance boundaries.
- The [volunteer profile](app/routes/volunteer.py) now counts distinct
  categories for Category Explorer from the same completed participation
  records used for levels. A [regression test](tests/test_profile_repair.py)
  reproduced the badge being awarded for a cancelled third registration
  that still had a present mark.
- [API tests](tests/test_participation_summary.py) cover mixed rosters,
  cancellation, campus scope and eligibility at the end time. The local
  [Chromium walkthrough](tests/qa_batch_89.py) checked both roles at 1366,
  1440 and 1920px, then 390 and 320px. It covered keyboard marking, hidden
  changes, undo, external ID search, save and reload. The eligible count
  stayed at two before saving and increased to three after saving.

### Batch 89 local regression results (`d74ae2f8`)

All **1,747 unique cases passed across runs**. The grouped run passed
1,727 cases with 16 opt-in skips. All 16 passed separately on disposable
MariaDB. The 98 affected-workflow checks and 53 profile checks passed,
including the four new cases. Initial tests reproduced incorrect Director
totals, missing eligibility fields and the incorrect category badge.
All ten Chromium walkthroughs passed. TypeScript, the React production
build and whitespace checks passed. No database migration was needed.

### Railway verification for `d74ae2f8` on 2 January 2027 (PHT)

Railway reported `SUCCESS` for deployment
`cc9d3fe7-b0c8-400f-a91a-24ff1387f399`. The running production container
for `PSU-Volunteer-Hub-Demo` confirmed branch `New-Flow` and commit
`d74ae2f814ace8c9d847032adfa961557d2ee6d0`. A later status check showed
the same deployment sleeping.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Signed-out attendance page requests redirected to
  login (302). The API returned 401 JSON with the login URL and a no-store
  header. All eight Activities assets matched the tested build on each domain.
- Read-only sessions inside the service checked Activities, Calendar and
  Q4 2026 Analytics. The Director could select all nine campuses. The
  Coordinator stayed scoped to the assigned campus for all nine values.
  The Director saw 87 activities in 2026 and the Coordinator saw 11.
  Both 2027 lists were empty. Another Director reached the Terms gate.
- For each role, the two largest 2026 rosters had 25 registrations with
  15 eligible for certificates and 24 registrations with none eligible.
  Participants and Attendance totals matched the saved records. Attendance
  counts summed to active registrations. Director responses contained no
  individual rows or submission URL and rejected named searches (403).
  Coordinator row-level eligibility matched the totals.
- Save and reload were tested locally. Live browser password login,
  production writes and certificate issuance were outside these checks.
  Temporary SSH access was revoked and production records were unchanged.

### Railway verification and cold start for `7d976405` on 2 January 2027 (PHT)

Deployment `708e355f-e6da-4604-a710-d74a5d89da1d` moved from `SLEEPING`
to `SUCCESS`. The first [public homepage](https://www.psuvolunteerhub.tech)
request returned **HTTP 200 in 5.20 seconds**. The production container
for `PSU-Volunteer-Hub-Demo` confirmed branch `New-Flow` and commit
`7d9764058f1a7dc2be7bcdde918d4ddb8a19ebf4`.

- Both the public site and the [Railway domain](https://psu-volunteer-hub.up.railway.app)
  served home and login with HTTP 200. Signed-out Activities requests
  redirected to login (302). The API returned 401 JSON with the login URL
  and a no-store header. All eight Activities assets matched on both domains.
- Read-only sessions passed Activities, Calendar and Q4 2026 Analytics page
  checks for both roles. The Director could select all nine campuses. The
  Coordinator stayed scoped to the assigned campus for all nine filters.
  A separate Director reached the Terms gate, which was left intact.
- The Director saw 83 ended and four cancelled activities in 2026. The
  Coordinator saw 11 ended activities. Summary, attendance, documents and
  results passed for one populated record per role. No upcoming or ongoing
  activities were available and both 2027 lists were empty.
- Submission and masterlist APIs returned empty lists for both years and
  both roles. Only the Coordinator received the create-masterlist action.
  Populated proposal details, live schedule transitions, browser password
  login and production writes were untested. The temporary SSH key was
  revoked and production records were unchanged.

### Railway verification for `8f9eb84a` on 2 January 2027 (PHT)

Railway reported `SUCCESS` during verification of deployment
`93842114-2d48-47ba-8fd5-32c4777095ea`. The running production container
for `PSU-Volunteer-Hub-Demo` confirmed `New-Flow` and commit
`8f9eb84a1dff5ab28761017608e4403e0e32a694`. A later status check showed
the same deployment sleeping. No cold start was timed for this commit.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Anonymous Activities page requests redirected to login
  (302). The API returned 401 JSON with the login URL and a no-store header.
  All eight Activities assets matched the tested build on each domain.
- Read-only sessions inside the service passed Activities, Calendar and Q4
  2026 Analytics page checks. The Director could select all nine campuses.
  The Coordinator remained scoped to the assigned campus for all nine filter
  values. A separate Director reached the Terms gate, which was left intact.
- In 2026 the Director saw 83 ended and four cancelled activities (87 total).
  The Coordinator saw 11 ended activities. Summary, attendance, documents
  and results passed for one populated activity per role. Neither role had
  upcoming or ongoing activities, and both 2027 activity lists were empty.
- Submission and masterlist APIs returned empty lists for both roles in
  both years. Only the Coordinator received the create-masterlist action.
  Populated proposal details, live schedule transitions, browser password
  login and production writes remain unverified. The temporary SSH key was
  revoked and production records were unchanged.

### Railway verification and cold start for `33fa255b` on 2 January 2027 (PHT)

Railway deployment `6e826553-c7d1-4e91-ab3c-2d2fdba73715` moved from
`SLEEPING` to `SUCCESS`. The first [public homepage](https://www.psuvolunteerhub.tech)
request woke the service and returned **HTTP 200 in 7.72 seconds** end to end.
The running `PSU-Volunteer-Hub-Demo` production container confirmed branch
`New-Flow` and commit `33fa255bb1dc5f428efc0519c6b546976f1ce72c`.

- Both the public site and the [Railway domain](https://psu-volunteer-hub.up.railway.app)
  returned HTTP 200 for home and login. Signed-out Activities page requests
  redirected to login (302). The API returned 401 JSON with the login URL
  and a no-store header. All eight Activities assets matched the tested
  build byte for byte on each domain.
- Read-only sessions inside the service passed Activities, Calendar and
  Q4 2026 Analytics checks for both roles. The Director could select each
  of nine campuses. The Coordinator stayed within the assigned campus for
  all nine filter values. A separate Director reached the Terms gate,
  which was left intact.
- For 2026, the Director saw 83 ended and four cancelled activities (87 total).
  The Coordinator saw 11 ended activities. Summary, attendance, documents
  and results passed for one populated activity per role. Both 2027 lists
  were empty. No upcoming or ongoing activities were available.
- Submission and masterlist APIs returned empty lists for both roles in
  both years. Only the Coordinator received the create-masterlist action.
  Populated proposal details, live schedule transitions, browser password
  login and production writes remain unverified. The temporary SSH key was
  revoked and production records were unchanged.

### Batch 88 fixes

- **Schedule and completion.** The [Activities API](app/routes/api_v1_activities.py)
  counts only approved activities with a valid start and end in Upcoming,
  Ongoing and Ended. Cancelled records stay separate. Drafts and missing or
  invalid end times no longer appear as completed. List and detail labels
  distinguish incomplete schedules, missing requirements, readiness to draft
  while attendance is open, and readiness to report.
- **Automatic updates.** [Activities](ui/activities/main.tsx) refreshes at
  start and end times, including when a record enters a filtered list.
  Schedule updates use a separate timer deadline from attendance reminders.
  Refresh waits for unsaved or submitting forms and skips the composer.
- **Director filters.** Replaced the fixed Q4 heading with the annual cycle.
  Added year and campus controls and kept category choices available when
  narrowing results. The table shows workflow progress and links to evidence.
- **Coordinator queues.** Counts reflect search and category filters.
  Opening Cancelled clears conflicting schedule filters. The table footer
  counts matching records, and incomplete schedules prompt a schedule check.
- **Navigation and layout.** Both roles retain search, filters and page
  position when reopening records or navigating history. Closing details
  restores keyboard focus to the record link when visible. Invalid year,
  queue and view values fall back to supported choices. The [filter controls](ui/activities/activities.css)
  wrap on narrow screens. Older and Newer links reach records beyond the
  first 250. Search and counts cover the loaded range.
- **Recovery.** The initial deployment of `9b5d7d7d` redirected signed-out
  API calls to HTML. Follow-up `7bb1465d` returns HTTP 401 with JSON, a
  login URL and `Cache-Control: no-store`. The [sign-in link](templates/workspaces/react_activities.html)
  opens the login page. Other failures offer retry and filter reset.

### Batch 88 regression results

**1,743 unique cases passed across runs.** The full grouped run passed
1,722 cases with 16 opt-in skips. All 16 passed on disposable MariaDB.
The 129 affected-workflow checks and 52 follow-up checks passed, including
five new [API cases](tests/test_activity_schedule.py). The two role cases
initially reproduced cancelled and missing-end records in Ended. TypeScript,
the React production build and Git whitespace checks passed.

All **nine additional Chromium checks** passed. Eight earlier walkthroughs
covered workflows including proposal conversion, duplicate posting prevention,
attendance, evidence and reporting. The [Batch 88 walkthrough](tests/qa_batch_88.py)
checked both roles at 1366, 1440 and 1920px, then 390 and 320px. It covered
filter persistence, Back and Forward, keyboard focus, year limits, automatic
completion, retry after a simulated 503 and sign-in after session expiry.
An initial focus assertion targeted the text inside the Coordinator link.
It passed after the test checked the focusable link itself.

### Railway verification for `7bb1465d` on 2 January 2027 (PHT)

Railway reported **SUCCESS** for deployment
`2d96ffef-b09c-4cb3-9ced-64b99203f572`. The running production container
for `PSU-Volunteer-Hub-Demo` confirmed `New-Flow` and commit
`7bb1465dcefe0f2b53c81fef13a315b696bef20a`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and login. Anonymous Activities page requests redirected to login
  (302). The API returned 401 JSON with the correct login URL and no-store
  header. All eight Activities assets matched the tested build on each domain.
- Read-only sessions inside the service checked Activities, Calendar and
  Q4 2026 Analytics. All nine campus filters worked for the Director. The
  Coordinator stayed scoped to their assigned campus for all nine values.
  A separate Director reached the Terms gate, which was left intact.
- In 2026 the Director saw 87 records, including 83 ended and four cancelled.
  The Coordinator saw 11 ended records. Summary, attendance, documents and
  results passed for one populated record per role. Neither role saw upcoming
  or ongoing records, and both 2027 lists were empty.
- Live browser password login and production writes were untested. Temporary
  SSH keys were revoked and production records were unchanged.

## Previous handoff, 2 January 2027 (PHT), Batch 87

Railway verification passed for **`14cc705f`**, the documentation commit
following Batch 87 (`b9281dec`). Both `origin` and `thesis` were verified at
`14cc705f` on `New-Flow`. Railway deploys automatically from
`thesis/New-Flow`. No migration was required.
Keep desktop web first for both Director and Coordinator.

The remaining production check is to open populated proposal and masterlist
details for both roles when records are available. Keep that check read-only.
Use local fixtures for returns, proof uploads, resubmissions and approvals.

### Railway verification for `14cc705f` on 2 January 2027 (PHT)

Railway reported **SUCCESS** for deployment
`cdd45997-1cc2-43ad-aa3f-630ed6f1cd0d`. The running production container
for `PSU-Volunteer-Hub-Demo` confirmed branch `New-Flow` and commit
`14cc705ff60a7e4be77189bf43476b0e6e3f6d7d`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
  for home and sign-in. Signed-out masterlist requests redirected to sign-in
  (302), and the protected API returned 401. All nine proposal assets on
  each domain matched the tested build byte for byte.
- Read-only sessions inside the running service passed the Calls, Submissions
  and Masterlist page and API checks for 2026 and 2027. Analytics for Q4 2026,
  Activities and Calendar pages returned 200 for both roles.
- The Director could filter masterlists by all nine campuses. The Coordinator
  stayed within the assigned campus for all nine filter values. Only the
  Coordinator received the create-masterlist action. A separate Director
  reached the Terms gate. No terms were accepted.
- Both roles saw empty proposal lists in both years. Live browser password
  login, populated details and approval writes remain unverified. The
  temporary SSH key was revoked and production records were unchanged.

### Batch 87 fixes

- **Director approvals.** [Bulk selection](ui/proposals/DirectorApproval.tsx)
  now includes only visible, eligible revisions. Changing search or filters
  clears selection so hidden IDs cannot receive proof. The native checkbox
  shows partial selection, and the status and proof dialog reflect the
  selected count. Checkbox targets are 44px.
- **Director returns.** The [proposal API](app/routes/api_v1_proposals.py)
  lists previous return decisions separately from active reviews and totals.
  After a return, the Director can refresh or reopen the read-only receipt
  with the original version and note. Campus, year and call scope apply.
  The receipt exposes no private revision draft ID, contents or actions.
- **Coordinator revisions.** [Masterlists](ui/proposals/CoordinatorMasterlists.tsx)
  identify who requested changes and which version they reviewed. A single
  link reflects the revision's current status and opens the matching filter.
  Other campuses cannot access the decision.
- **Proposal navigation.** [Cycle changes](ui/proposals/main.tsx) clear stale
  call IDs. Reviewing remaining submissions clears the prior search, and
  unknown filter values fall back to a valid view.
- **Shared display.** Both roles use [Manila time](ui/proposals/masterlistTime.ts)
  for masterlist timestamps. Adjusted desktop spacing, eliminated horizontal
  overflow on the Calls view at 320px and enlarged the completed-reviews
  link from 17px to a minimum height of 44px.

### Local regression results for `b9281dec`

All **1,738 unique cases passed across runs**. The initial grouped run had
1,720 passes, two failures and 16 skips. All 16 opt-in cases passed on
disposable MariaDB. The Partners query-count test returned HTTP 503 during
a build, then passed alone and with all 23 module tests. The cause was
unconfirmed. The proposal revision test mixed a 2026 deadline with a 2027
call. Aligning the fixture dates fixed it without changing deadline rules.
All 14 final focused cases passed, including both initial failures.
TypeScript, the React production build and Git whitespace checks passed.

All **eight additional Chromium checks passed** across Batches 80, 82 and
87 after rerunning the two phone checks that found the undersized link.
The [Batch 87 walkthrough](tests/qa_batch_87.py) checked 1366, 1440 and
1920px first, then 390 and 320px. Populated local tests covered selection,
keyboard and dialog focus, return and revision history, proof upload and
reuse, approval gating, reload, Back and Forward, queue filters and the
Manila year boundary. [API tests](tests/test_director_masterlist_review.py)
covered receipt scope and draft privacy.

### Railway verification for `b9281dec`

Railway reported **SUCCESS** for deployment
`2ba76731-03ff-4667-bfb3-5048620f4b5e` in `zonal-light`. The running
`PSU-Volunteer-Hub-Demo` production container confirmed `New-Flow` and
`b9281decdacddccae7fba08af86a6bfe72f14433`.

- The [public site](https://www.psuvolunteerhub.tech) and
  [Railway domain](https://psu-volunteer-hub.up.railway.app) returned 200
  for home and sign-in, redirected anonymous masterlist requests to sign-in
  and returned 401 for the protected API. All nine proposal assets matched
  the local build byte for byte on both domains.
- Read-only, in-process sessions passed Calls, Submissions and Masterlist
  page and API checks for 2026 and 2027. The Director could filter by all
  nine campuses. The Coordinator stayed scoped to their assigned campus
  for all nine values. Only the Coordinator received the create-masterlist
  action. Another Director reached the Terms gate, which was left intact.
- Both years returned empty lists for the tested sessions. Live password
  login, populated details and production writes were untested. Temporary
  SSH keys were revoked and production records were unchanged.

## Previous handoff, 1 January 2027

### Resume here

Railway verification passed for **`23809df2`** on 1 January 2027 (PHT),
including a natural cold start with both the web service and MySQL asleep.
The [live site](https://www.psuvolunteerhub.tech) runs on the
`PSU-Volunteer-Hub-Demo` service in `zonal-light`. Railway follows
`arlrom003/PSU-Volunteer-Hub` (`thesis/New-Flow`). Both GitHub remotes were
verified at `23809df2` before this documentation update.
Prioritize desktop web for UI changes, then check mobile layouts.
The project instructions in [AGENTS.md](AGENTS.md) were committed in
`510f20e2`. Batch 83 was skipped at the user's request.

### MySQL wake-up fix (`704c89c2`)

Railway logs showed a homepage HTTP 500 with MySQL error 2002 about two
seconds before the database was ready. Startup validation already retried
connections, but a running web worker could reach a sleeping database later.

The [production connection handler](app/__init__.py) retries opening a fresh
MySQL connection for errors 2002, 2003, 2006 and 2013. It allows up to five
attempts with two-second pauses and a ten-second window for starting retries.
It never replays requests, SQL statements or transactions. Invalid credentials
fail immediately. If transient failures persist, the [error handler](app/errors.py)
returns HTTP 503 with `Retry-After: 5` and a database-independent HTML or JSON
response. Railway sleep settings and production data were unchanged.

### Regression results (`704c89c2`)

All **1,737 unique cases passed**. The grouped run passed 1,721 with zero
failures or errors. All 16 opt-in skips passed separately on disposable
MariaDB. The 46 focused startup, error-page and Railway configuration checks
also passed. The [startup tests](tests/test_production_startup.py) reproduced
the original HTTP 500 before the fix and cover recovery, retry exhaustion,
credential failures and avoiding duplicate request execution.

Four concurrent requests returned HTTP 200 when a local MariaDB instance
restarted after 2.5 seconds. The first test server timed out during shutdown.
It was stopped and cleaned up. A repeat run confirmed recovery and clean shutdown.

### Railway verification and MySQL cold start (`23809df2`)

Railway deployment `3cf1ddd5-745d-4813-93cb-c4800973f2e5` moved from
`SLEEPING` to `SUCCESS`. The running container confirmed the production
service, environment, deployment ID and full commit SHA. This handoff-only
commit retained the MySQL fix from `704c89c2`.

Both services were asleep before the first request. The web worker logged
a failed connection at 07:55:57 UTC. MySQL reported readiness at 07:55:59 UTC,
and the first homepage request returned HTTP 200 in 7.84 seconds end to end.
Railway recorded 7,231 ms for that request and 20 ms and 21 ms for the next
two homepage requests. All three returned HTTP 200. The reviewed HTTP logs
showed no 5xx responses.

An isolated process also recovered from two simulated connection refusals
and returned HTTP 200 without interrupting the live database. Read-only
Director and Coordinator checks passed as detailed below.

### Previous MySQL cold start (`4a93c15a`)

Railway deployment `734c8c98-6199-456b-a775-d52b4b309b8b` moved from
`SLEEPING` to `SUCCESS`. The running container confirmed the production
service, environment, deployment ID and full commit SHA. This commit changed
only `HANDOFF.md` and retained the MySQL fix from `704c89c2`.

Both services were asleep before the first public request. The web worker
logged MySQL error 2002 on its first startup attempt and scheduled a retry
after two seconds. MySQL came online and the first homepage request returned
HTTP 200 in 7.72 seconds end to end. Railway recorded 7,081 ms for that
request. A later homepage check returned HTTP 200 in 0.50 seconds. The
reviewed HTTP logs showed no 5xx responses.

This confirmed natural startup recovery. A separate isolated process tested
the running worker's connection retries by simulating two MySQL refusals.
The homepage returned HTTP 200 without interrupting the live database.

### Earlier Railway deployments (`ef1fb4d4` and `704c89c2`)

Commit `ef1fb4d4` changed only `HANDOFF.md` and retained the MySQL fix.
Railway deployment `7cfa79ad-2361-4317-94b5-239ff9daf9eb` moved from
`SLEEPING` to `SUCCESS`. The production container confirmed its deployment
ID, service, environment and full commit SHA.

The first homepage request after web service sleep returned HTTP 200 in
4.31 seconds end to end. Railway recorded 3,766 ms for that request and
16 ms and 18 ms for the next two homepage requests. The reviewed HTTP
logs showed no 5xx responses. MySQL was already ready when the web service
woke. The later `4a93c15a` check covered both services waking together.

Railway reported `SUCCESS` for deployment `458b988f-ee68-4ebe-adda-b5059b56c5f1`.
The production container confirmed its deployment ID, service and full commit SHA.
The 17 deployment log entries reviewed for `704c89c2` showed no exceptions, HTTP 500 or 503
responses, or startup retries.

On both earlier deployments, the isolated test with two simulated MySQL
connection refusals also returned HTTP 200.

### Production checks for `23809df2`, `4a93c15a`, `ef1fb4d4` and `704c89c2`

Both domains served the homepage and sign-in, redirected anonymous Analytics
requests to sign-in, and matched all five tested Reports and Analytics assets.
Read-only checks passed for one Director and one Coordinator across Home,
follow-up, Reports, Activities, proposals, Calendar, Forms and all four Analytics
views. Both APIs passed campus and period checks, including Analytics date
recovery and year 2000 comparisons. The Director could open Consolidation and
return to scoped Reports. The Coordinator had no link and received HTTP 403
on direct access. A separate Director reached the Terms gate. No terms were
accepted. Temporary SSH keys were removed. Production data was unchanged.

Authenticated browser interactions were not repeated.

### Railway verification (`3916f1e4` and `5d6b28ad`)

Railway reported `SUCCESS` for both deployments. Each running container
confirmed its deployment ID. Both commits changed only `HANDOFF.md` and
retained the five Analytics fixes from `167a2822` below.

| Commit | Railway deployment ID | State when `3916f1e4` was verified |
| --- | --- | --- |
| `3916f1e4` | `c0c2d469-c3d9-4a5f-8779-276186462c7c` | Active |
| `5d6b28ad` | `b48922d3-80fe-411a-85d1-7efecbb70998` | Removed after replacement |

Both the custom and Railway domains returned HTTP 200 for Home and sign-in,
redirected anonymous Analytics requests to sign-in, and served all five
Reports and Analytics JS/CSS files byte for byte as tested locally.

Read-only checks on each deployment passed for one Director and one
Coordinator across Home, follow-up, Reports, Activities, proposals, Calendar,
Forms and all four Analytics views. Both workspace APIs passed campus and
period checks. Analytics also passed invalid date recovery, comparisons and
the year 2000 boundary. The Director opened Consolidation and returned to
scoped Reports. The Coordinator had no Consolidation link and received
HTTP 403 on direct access.

A separate Director reached the Terms gate. No terms were accepted.
Authenticated browser interactions were not repeated. Production data
stayed unchanged, and each temporary Railway SSH key was removed.

### Five Analytics fixes (`167a2822`)

[Director](ui/analytics/main.tsx) and [Coordinator](ui/analytics/CoordinatorAnalytics.tsx)
now share the [comparison controls and period rules](ui/analytics/period.tsx).

1. Automatic comparisons follow the selected period. Changing Q4 2026 to
   Q3 selects Q2 as the baseline. Identical periods trigger a warning,
   disable Apply and suppress identical-period results on direct links.
2. Applying filters in Overview preserves a custom comparison year and
   quarter when returning to Comparisons, including for Directors.
3. Changing either comparison field marks the selection as pending.
   Coordinators no longer see an applied status for unsaved changes.
4. The [workspace route](app/routes/workspaces.py) replaces invalid years
   or quarters with current values before rendering navigation. Analytics
   corrects the URL and keeps the year selector usable.
5. For Q1 or full-year 2000, no earlier equivalent period is supported.
   Users must choose a comparison year. Analytics no longer requests 1999
   or silently selects a later quarter or the same year.

### Regression results (`167a2822`)

All **1,733 unique pytest cases passed** across the grouped run and reruns.
The initial run had 1,715 passes, two failures and 16 opt-in skips. The
16 skipped cases passed on a disposable loopback MariaDB instance, which
was shut down. Both failures were resolved. The Activities sidebar link
now uses the validated year, and the [query-count test](tests/test_verified_sex_reports.py)
checks the two-query comparison and three-query current-period paths
introduced by `058d480e` at both dataset sizes.

TypeScript and the production React build passed. The final 35 checks
passed with 13 dependency deprecation warnings. They included the
[workspace tests](tests/test_consolidated_workspaces.py) and the
[Chromium walkthrough](tests/qa_task_views.py) for both roles. The five
comparison scenarios ran at 1366px. Navigation and layout checks also
covered 1920px, 390px and 320px.

### Railway verification (`167a2822`)

Railway reported `SUCCESS` for `fa718f1c-16c3-4591-a335-9406100d1d0a`.
The running container confirmed that ID. Both the custom and Railway
domains served the homepage and sign-in with HTTP 200, redirected anonymous
[Analytics requests](https://www.psuvolunteerhub.tech/workspaces/reports?tab=analytics&year=2026&quarter=4)
to sign-in and matched all five locally tested Reports and Analytics assets byte for byte.

Read-only checks inside the deployment passed for one Director and one
Coordinator across all four Analytics views, Forms, Reports, Home, follow-up,
proposals, Activities and Calendar. Checks covered invalid dates, Q1 and
full-year 2000, comparison periods, campus filters and both workspace APIs.
The Director could open Consolidation and return to scoped Reports.
The Coordinator had no Consolidation link and received HTTP 403 on direct access.

Use a campus ID from the deployed Analytics API. The local fixture ID
returned HTTP 400. A separate Director reached the Terms gate and no terms
were accepted. Authenticated browser interactions ran locally. Production
checks excluded browser sign-in and writes. Temporary SSH keys were removed.

## Previous handoff, 1 January 2027 (`ab780ea2`)

### Reports and Analytics fixes (`ab780ea2`)

1. Applying Director [Analytics filters](ui/analytics/main.tsx) keeps the
   selected campus. Coordinators remain scoped to their assigned campus.
2. Quarter labels update as soon as the year changes. Selecting Q2 2025
   displays and submits Q2 2025.
3. The Director's [Consolidation](ui/reports/DirectorConsolidation.tsx)
   links preserve campus, year and quarter on the return to Analytics.
   Consolidation totals remain university-wide.
4. Consolidation uses the shared [report navigation](ui/shared/ReportSections.tsx).
   Forms stays visible for both roles. Only Directors see Consolidation.
5. Analytics charts, tables and deadline badges fit narrow screens for
   both roles. Wide trend tables scroll within their own region.
6. Director Reports cards wrap status badges and stack on narrow screens
   so labels and values stay inside the cards.
7. Director Analytics now offers Retry after a timeout or load failure,
   matching Coordinator recovery. Both roles retain the requested filters
   and a scoped Reports link during errors.
8. Reports and Analytics headings align on desktop. All four Analytics
   views use consistent filter spacing and blue Apply filters buttons
   at least 44px high. The Consolidation Apply label also fits at 320px.

### Regression results

All **1,733 unique pytest cases passed** across the grouped run and reruns.
The first pass had 1,698 passes, 19 failures and 16 opt-in skips. All 19
failures passed on rerun. The 16 opt-in cases passed on a disposable
loopback MariaDB instance, which was shut down.

Commit `058d480e` fixed the Activities page's requested year, removed an
unnecessary previous-period lookup to meet the existing 20-query Coordinator
Analytics budget, and corrected test dates and queue selection at year rollover.
Production deadline and attendance rules stayed unchanged.

TypeScript, the React production build and six local Chromium checks passed.
The [staff walkthrough](tests/qa_task_views.py) covers role-specific links,
keyboard retry after a simulated HTTP 503, filter retention and layout.
Desktop checks covered 1024px, 1366px and 1920px. Reports and Analytics
also passed at 390px and 320px. **Coordinator Proposals** still overflows
horizontally by 2px at 320px.

### Railway verification (`ab780ea2`)

Railway reported `SUCCESS` for deployment `b08be558-5520-4ce7-8274-019d1bc64e5b`.
The running container confirmed its deployment ID. Both the custom and
Railway domains returned HTTP 200 for the homepage and sign-in, redirected anonymous
[Q4 2026 Analytics](https://www.psuvolunteerhub.tech/workspaces/reports?tab=analytics&year=2026&quarter=4)
requests to sign-in and served all five Reports and Analytics JS/CSS files
byte for byte as tested locally.

Read-only checks inside the deployed app passed for one Director and one
Coordinator across Home, task follow-up, Reports, proposals, Activities
with the requested year, calendar, all four Analytics views and Forms.
Both workspace APIs passed campus and period checks for Q4 2026 and Q2 2025.
The Director could open Consolidation and return to the scoped Reports list.
The Coordinator had no Consolidation link and direct access returned HTTP 403.

Use the production campus catalogue for verification. The local Lingayen
fixture ID returned HTTP 400. Repeating the check with the production ID
passed. A separate Director reached the Terms gate and no terms were accepted.
Live browser sign-in and writes were untested. Temporary Railway SSH keys
were revoked and local key pairs deleted.

## Previous handoff, 31 December 2026

### Railway verification (`31647d5f` and `9a278dea`)

Railway reported `SUCCESS` for both deployments. Each running container
confirmed its deployment ID. Both commits changed only `HANDOFF.md` and
retained the Analytics fix from `d3bfaa79`.

| Commit | Railway deployment ID | State when `31647d5f` was verified |
| --- | --- | --- |
| `31647d5f` | `f6625acb-50c0-4e22-830a-46d0b8eefba6` | Active |
| `9a278dea` | `31040c4b-24fd-42ad-8d30-77b432d4480d` | Removed after replacement |

The following checks passed on each deployment.

- Both the custom and Railway domains returned HTTP 200 for the homepage
  and sign-in page. Anonymous Q4 2026 Analytics requests redirected to
  sign-in. All five Reports and Analytics JS/CSS files on each domain
  matched the locally tested build byte for byte.
- Read-only checks inside the deployed app passed for one Director and one
  Coordinator across Home, task follow-up, Reports, proposals, activities,
  calendar, all four Analytics views, Forms and both workspace APIs for
  Reports and Analytics.
- The Director opened Consolidation for Q4 2026 and returned to Reports.
  The Coordinator had no Consolidation link and received HTTP 403 on direct
  access. A separate Director reached the Terms gate. No terms were accepted.

These checks used in-process sessions. Live browser login and write workflows
were untested. Each temporary Railway SSH key was revoked and its local pair deleted.

### Analytics navigation (`d3bfaa79`)

On `e5c034f3`, opening [Q4 2026 Analytics](https://www.psuvolunteerhub.tech/workspaces/reports?tab=analytics&year=2026&quarter=4)
replaced the Reports links with a shorter list. Reports and Analytics now
share [ReportSections](ui/shared/ReportSections.tsx). Both roles keep
Reports, Analytics and Forms. Directors also keep Consolidation, with
the selected year, quarter and campus preserved on the return to Reports.
The [Analytics template](templates/workspaces/react_analytics.html) supplies
the role-specific links while data loads. Links wrap on narrow screens.

**Regression.** All 1,733 unique cases passed. The grouped run passed 1,717
and skipped 16 opt-in cases. All 16 passed separately on a disposable
loopback MariaDB instance, which was then shut down. TypeScript, the React
production build and all three Chromium walkthroughs passed. The extended
[role walkthrough](tests/qa_task_views.py) checks Overview, Comparisons,
Needs Attention and Executive Brief at 1366px and 390px for both roles.
It checks link order, the current section, 44px target height and page overflow.

**Railway verification.** Deployment `5afc8103-08e9-4a42-b5e4-5c90775f2400`
succeeded. Both production domains served the homepage and sign-in page,
redirected anonymous Analytics requests to sign-in and served five JS/CSS
files matching the tested build byte for byte. Inside the deployed app,
read-only checks for one Director and one Coordinator passed for all four
views, Forms, and the Reports and Analytics APIs. The Director could open
Consolidation and return to Reports. The Coordinator received the expected
HTTP 403 for Consolidation. An additional Director reached the Terms gate.
No terms were accepted. Browser tests used local fixtures. Live password
login and writes were untested. Temporary Railway SSH keys were revoked
and local key pairs deleted.

### Railway deployment and recovery

Railway switched from `codex/ui-workflow-overhaul` to `New-Flow`.
The New_3 release (`d6517b46`) failed to build because Docker excluded
Vite and TypeScript inputs. Commit `abf82b1d` fixed the build context.
Commit `4f68a9ac` restored `mysqlclient==2.2.4` in the Docker image and
added a build-time import check. Railway deployment
`044919c2-c069-4378-b929-13783db5bb33` passed its `/auth/login` health check,
but the homepage returned HTTP 500 because `railway.hub_reports` was missing.
Check the homepage and staff routes after each deployment.

**Backup before migration.** The app's configured database host confirmed
that the active MySQL service was `PSU Volunteer Hub Demo DB Copy`, schema
`railway`. Railway volume backups were unavailable on this plan. A private
single-transaction SQL dump covered all 46 original InnoDB tables.

- Database volume path — `/var/lib/mysql/psu-pre-4f68a9ac-20261231/railway.sql`
- Size and permissions — 1,088,325 bytes, mode `0600`
- SHA-256 — `4258692c1d43d58a04970d1f0090caac82dee2d156c178ec642ac4b13114c449`

The checksum matched before and after migration. The dump shares the live
database volume. An independent off-site copy and restore test remain open.

**Migrations.** The [Simple Hub migration](app/simple_hub_migration.py)
created 23 tables with the current consolidated fields. The
[external agency migration](app/external_agency_migration.py) added
`agency_id`, `unaffiliated`, an index and a foreign key to `external_groups`.
The `users.role` enum gained `admin` and its default became `volunteer`.
No accounts were reassigned. All **6,173 original rows** matched across
their original columns before and after migration. The final schema had
69 tables, no missing model tables or columns, and zero pending changes
in the five migration dry runs. No seed or reset was run.

**Verification.** Both the custom domain and
[Railway domain](https://psu-volunteer-hub.up.railway.app) returned HTTP 200
for the homepage and sign-in page. Protected routes redirected anonymous
visitors to sign-in. Inside the deployed app, 17 read-only checks passed
for one Director and 17 for one Coordinator, covering Home, overview, all
three task queues, reports, proposals, activities, calendar, notifications
and workspace APIs. One other Director and eight other Coordinators reached
the Terms gate. No terms were accepted on their behalf. Live password login
and write workflows were not exercised. The temporary Railway SSH key was
revoked and its local key pair deleted.

### New_3.txt — Director and Coordinator tasks, Home and reports (`d6517b46`)

Both roles now use **All open tasks**, **Waiting for others** and **Completed
reviews**. Old My tasks links open All open tasks. Admin navigation is
unchanged. The [queue service](app/services/task_queue.py) reads existing
notifications, evidence and workflow records. No database migration or
historical backfill was added.

- A Director's notification leaves open tasks when sent. A matching campus
  Coordinator's individual or bulk mail read completes a notification-only
  reminder. The displayed timestamp is the send time. Mail does not record
  a read time. Reading a reminder leaves the underlying campus work intact.
- Explicit requests for plans or evidence in review storage wait for an
  update or completion. Changed evidence can create new work. A saved
  assessment remains editable until a decision. The Coordinator completion
  form now submits the current review version after a Director follow-up.
- Returned masterlists and reports wait for a released revision. A private
  correction draft does not count as a response. Coordinator handoffs track
  department revisions, Director decisions and replacement documents.
  Completed rows reflect current records alongside saved review history.
  They are not a separate audit log.
- Both Home tables use the existing task timestamps for **Date issued**
  between Status and Action. The header toggles newest and oldest, defaults
  to newest and shows a direction arrow. Dates use a four-digit year
  (Dec-30-2026). Generated tasks use the relevant activity date or end time.
- In [Coordinator reports](ui/reports/CoordinatorReports.tsx), missing
  attendance or documents and earlier reports start collapsed. The missing
  activity count appears in a red circle. The cards wrap into a single
  column on narrow screens.

**Regression results, 31 December.** All 1,733 unique pytest cases passed
across the grouped run and reruns. The initial run had 1,715 passes, 16
opt-in skips and two failures. All 16 skipped cases passed on a disposable
loopback MariaDB instance, which was shut down. The 33 overview and reminder
checks and seven approval checks passed after these fixes.

- Keep summary rows without evidence in the Director overview count. There
  is insufficient information to match those rows to a reminder.
- The shared approval test now checks the requested JSON success response
  and still verifies the exact proposal revisions and final confirmation.

The React build and all three additional Chromium cases passed. The
[task walkthrough](tests/qa_task_views.py) checks both roles at 1366px and
390px. Both [Batch 80 paths](tests/qa_batch_80.py) now accept the Director
confirmation prompt, check the finalized status and open the missing
activities section before selecting a record. The [handoff tests](tests/test_task_handoffs.py)
cover campus boundaries and responses.

The existing Matplotlib and pyparsing deprecation warnings repeated across
processes. `pip check` passed. Dependencies were unchanged.

### Remaining follow-up — verify Director masterlist review in the browser

Use isolated records on desktop and mobile. Check keyboard focus, validation,
unsaved changes and these two cases before changing the workflow.

1. Return an endorsed masterlist, then refresh the same URL. The
   [Director view](ui/proposals/DirectorApproval.tsx) shows the correction
   note from local state. The [workspace API](app/routes/api_v1_proposals.py)
   only lists endorsed and confirmed records for Directors, so reopening the
   returned record yields 404. Check how Directors should revisit the decision
   while keeping the Coordinator's new draft private.
2. Filter a list with several eligible revisions and choose “Select eligible”.
   The selection includes eligible rows hidden by the filter. Verify the
   selection count and review every revision in the shared proof dialog
   before saving. Confirm the intended selection scope.

Follow the [standing requirements](#standing-requirements-for-every-batch).

### Director masterlist review (`a7e181d6`)

Directors can search revisions, inspect proposal files, track proof coverage
and apply one document to several revisions. Saving proof alone leaves the
masterlist endorsed. A single uncovered proposal can offer a combined save
and approval action. Returning a list requires a correction note.
[Review routes](app/routes/simple_hub.py) now support JSON responses and
record proof against the masterlist version as well as individual proposals.
Decision history is scoped to the selected version.

The [Director tests](tests/test_director_masterlist_review.py) cover missing
proof, separate save and confirmation, history, invalid return notes and
repeat decisions. They do not exercise browser interaction.

At `a7e181d6`, 27 focused tests passed across Director masterlist review,
consolidated workflow, export history, Coordinator activities and report
journeys. The full suite and browser checks were not rerun for this review.

### Batch 86 regression and export history (`379b7db1`)

The [Batch 86 report](docs/batch-86-regression.md) records 1,721 unique
passes across grouped runs and reruns, including 16 isolated MariaDB cases.
This predates the Director changes. Two Coordinator tests now request the
year of the edited activity. Production date filters stayed unchanged.
The 13 warnings came from Matplotlib calling deprecated pyparsing APIs.
Check compatibility separately before upgrading dependencies.

Excel chart labels, legends and line rendering were corrected. Digital A4
checks covered 24 pages across activity, historical participation and annual
plan workbooks. Keep print checks digital only.

Individual downloads create a `ReportExport`. Consolidated saves and
endorsements have workflow records, but package downloads leave no record
of who downloaded them or when. Confirm PSU needs a package download event
before changing audit behavior. Do not attribute it to individual campuses.

### Batch 85 published — Download and print verification (`b7314702`)

- **Excel fixes.** All 11 columns of the saved Activities sheet now fit
  across one landscape A4 page. Headings repeat on later pages. Long answers
  continue at word boundaries where possible. Desktop Excel previews went
  from 5 to 4 pages for one activity and from 11 to 7 for 28 activities.
  The long PDF and workbook retained the final activity and full narrative.
  No physical print jobs were sent.
- **Downloads and access.** ZIP contents matched individual PDF text, workbook
  values and CSV bytes. Overlapping reports counted a shared activity once.
  Role and campus restrictions held. Audit behavior was unchanged. All four
  active Word templates matched the installed copies byte for byte. Their
  approval status was not independently certified.
- **Verification.** 56 focused tests passed. See the [Batch 85 report](docs/batch-85-downloads.md)
  and [download regression tests](tests/test_downloads_batch85.py). The full
  suite and deployed environment were outside this check.

### Batch 84 published — Downloadable reports (`53d2e494`)

- **PDF and Excel.** [Shared formatting](app/services/report_layout.py)
  adds PSU colors, wrapped tables, repeating headings and page numbers.
  Workbooks include print settings, date formats, frozen panes and filters
  on applicable sheets.
- **Saved reports and ZIP packages.** [Report exports](app/services/hub_reports.py)
  show expected and actual results, attendance, beneficiary counts, form
  decisions, evidence names and source versions where recorded. Consolidated
  activity lists count overlapping activities once. Missing counts remain
  distinct from zero. Private file paths stay out of the reports.
- **Activity, historical and annual goal reports.** Downloads identify the
  reporting period and scope more clearly. Activity reports separate filtered
  attendance from whole-activity targets. Annual plan results identify verified
  actuals across units. Reviewed History CSV gives references, reviewers and
  Philippine review times their own columns. Updated CSV exports use UTF-8
  with a byte order mark for Excel.
- **Verification.** 121 targeted tests passed, including the
  [download regression tests](tests/test_downloads_batch84.py) and official
  form checks. Generated PDF samples were visually reviewed. Batch 85
  followed up with desktop Excel and digital A4 previews. Official templates,
  approval hierarchy, manuscript requirements, permissions, workflow and
  audit history were preserved.

### Deferred Batch 83 — First-time user and physical phone checks

Resume only if requested. The [Batch 82 usability report](docs/batch-82-usability.md)
records the automated results.

1. Observe older first-time users attempting the six tasks with isolated demo
   accounts. Give each person a goal without naming the controls. Alternate
   between Volunteer Home and Find activities. Use the
   [session table](docs/batch-82-usability.md#recommended-next-checks-with-people)
   to record unaided completion, time, errors, confusing labels and requests for help.
2. Check how Coordinators and Directors reach their first masterlist action.
   The scripted desktop route took 22 forward Tab presses from each overview.
   Look for shorter existing routes before changing focus order or adding shortcuts.
3. Repeat on a physical phone at the participant's preferred text size. Check
   wrapping, touch targets and whether fixed navigation obscures focused controls.
4. Prioritize tasks people cannot finish independently. Retest any changes
   against the [Batch 80 comparison](docs/batch-80-usability.md) and Batch 82 checks.
   Preserve the [standing requirements](#standing-requirements-for-every-batch).

### Batch 82 published — Usability and accessibility (`566aa4ca`)

- **Profile.** Both Discard Draft buttons were 20 CSS pixels high. They now
  have a minimum target of 44 × 44 CSS pixels. The [profile check](scripts/qa_profile_settings.py)
  passed at widths of 320, 390, 768, 900 and 1,440 pixels, including keyboard
  focus, unobstructed button centers and no page-wide horizontal scrolling.
- **Workflow checks.** All five [accessibility journeys](tests/qa_batch_82.py),
  both [desktop journeys](tests/qa_batch_80.py) and 72 focused regression tests
  passed. Chromium covered emulated touch, keyboard navigation, simulated 200%
  zoom and a 200% root font size. The six tasks still took 17 actions from
  Volunteer Home or 18 through Find activities. These counts exclude data
  entry and Tab presses. The full Python suite was last verified in Batch 81.1.
- **Cover uploads.** Generated PNG, JPEG and WebP covers passed invalid-file
  recovery, draft reopening, posting, duplicate prevention and volunteer signup.
  The original image is unavailable. If the issue recurs, record the browser,
  file type and size, response status and visible error. Keep private data out of Git.

### Batch 81.1 published — Regression fixes (`9d40c75d`)

Batch 81.1 resolved all 278 cases carried forward from Batch 81. The local
`tmp/tests/batch81/remaining.csv` is now a historical inventory.

- **Home and reporting.** Director and Coordinator Home reuse analytics and
  group attendance, evidence and activity reference lookups. Coordinator Home
  checks readiness against the same rules as individual reports. With 1,000
  activities and 50,000 registrations, Coordinator Home used 57 database
  queries and Director Home used 61. Both passed the new 65-query Home limit.
  Report overview limits remain 20 for Coordinators and 25 for Directors.
- **Navigation and access.** Opening reports from the overview resets pagination
  and preserves filters. Historical report redirects retain supported filters.
  Coordinators need a campus assignment before dashboard or analytics redirects.
  Staff help checks topic access and lists all groups available to the role.
- **Regression coverage.** Updated outdated expectations for current screens,
  fallback pages, attendance defaults, reporting and activity posting. Replaced
  three expected failures for retired cancellation requests with direct withdrawal
  checks for stale confirmations, duplicate submissions and rollback after a
  failed save.

**Verification.** Across grouped runs and targeted reruns, all 1,715 collected
Python cases passed, with no unresolved failures or skips. This total includes
16 integration cases run on a temporary local MariaDB server. The server was
shut down after testing. Both separate [Chromium journeys](tests/qa_batch_80.py)
passed, covering endorsement, approval, history, posting, signup, withdrawal,
attendance and a private quarterly draft. Report exports passed with
Matplotlib/Pyparsing deprecation warnings. `git diff --check` passed.

### Batch 81 published — Workflow reliability (`9af36282`)

- **Cover uploads.** A replacement keeps the previous cover until the database
  commit succeeds. Failed saves discard the staged file. Tests covered first
  saves, replacements, invalid extensions, oversized files and rollback.
- **Director reminders.** Changed evidence permits a new reminder even if
  the previous notice is unread. Repeat clicks with unchanged evidence stay
  deduplicated. Schedule reminders stay within the reporting period, and
  missed-target evidence shows attendance and the target.
- **Workflow checks.** Chromium verified draft reopening, image contents,
  posting, stale-tab rejection and volunteer signup. The two-campus journey
  checked negative findings, outdated revisions, approval, duplicate posting,
  reporting and consolidation. The original cover was unavailable, so browser
  checks used generated images.

The initial Python run covered 1,706 cases in 49 groups while fixes were in
progress. **1,400 passed, 287 failed and 19 skipped.** All 287 failing cases
also failed at `c6d44761`. Messages matched exactly for 269. The other 18
may have different causes. Sixteen skips required optional database setups
and three covered retired withdrawal behavior.

All 15 final focused checks passed, including nine previously failing cases,
four new regression cases and two browser journeys. All 29 Node tests and
TypeScript checking passed. Batch 81 carried 278 cases forward after those nine fixes.
Batch 81.1 resolved them and verified the full suite across runs.

### Published Coordinator and Director fixes (`94e9d2b7`)

- **Coordinator posting.** Save and review activity now reports invalid cover
  images without losing the form. Cover filenames retain their extension even
  when sanitizing the name removes all other characters. JPG, PNG and WebP
  files are limited to 5 MB. Posting still requires a separate confirmation.
- **Duplicate prevention.** Once an activity is published, its approved proposal
  revision disappears from the preparation dropdown. Proposal and masterlist
  views link to existing activities. The server blocks a second posting from
  a stale tab or another draft for that revision. Existing records remain intact.
- **Both dashboards and Tasks and reviews.** Users can show newest or oldest
  tasks first and restore priority order. Task lists sort before pagination.
- **Director navigation.** Home replaces the repeated masterlist shortcut with
  explanatory text. Review remains available in Director actions. Documents and
  Open record move focus to the selected activity. Calendar shows Prepare
  Activity only to Coordinators.
- **Director follow-up.** Sent reminders move from All open tasks to Waiting
  for others. Completed reviews retain the decision history. When review
  storage is disabled, the queue matches saved notifications to current evidence.

All 79 targeted checks passed across runs, including two isolated
[Chromium journeys](tests/qa_batch_80.py). TypeScript and the React production
build passed. Browser checks covered invalid-image recovery, posting with a
larger PNG, saved image contents and Director focus at 390 × 844. Annual
reminder tests checked campus and year boundaries with review storage enabled
and disabled. The original upload failure was not consistently reproducible.
The full repository suite was not run.

### Batch 80 published — Regression and usability comparison (`abb3bdab`)

| Task | [Batch 72](docs/batch-72-usability.md) | Batch 80 |
|---|---:|---:|
| Coordinator endorses a masterlist | 5 | 4 |
| Director approves the masterlist | 3 | 2 |
| Director opens decision history | 2 | 1 |
| Coordinator posts an approved activity | 5 | 5 |
| Volunteer registers | 4 | 3 from Home or 4 through Find activities |
| Volunteer cancels registration | 2 | 2 |
| **Total actions** | **21** | **17 or 18** |

The Home shortcut saved four actions overall (19%). The full list saved
three (14%). The run used one pending masterlist and a newly posted activity
visible on Home. Counts exclude typing, dropdown choices, file selection,
sign-in, scrolling and refreshes. User speed and comprehension remain unmeasured.

Both [Chromium cases](tests/qa_batch_80.py) passed at 1366 × 768 using an
in-memory database and temporary uploads. Checks covered revision-specific
approval, review history, cross-campus denial, draft privacy, posting,
consent, separate NDA acceptance and withdrawal audit records. A completed
activity also covered attendance, terminal PDF verification and a private
quarterly draft. No report was endorsed in the browser.

All 147 targeted Python tests and 29 Node tests passed, as did TypeScript
and the React build. Three Python checks passed on rerun after updating
expectations for the incomplete queue, PDF source labels and annual report
prerequisites. Batch 80 changed tests and documentation only. The full
repository suite was not run.

To repeat the browser comparison after installing the tools listed below, run
`npm.cmd run build:react` then `python -m pytest -q -s tests/qa_batch_80.py`.

### Standing requirements for every batch

Preserve the PSU visual identity, approval hierarchy, manuscript requirements,
role and campus permissions, existing workflow and audit history. Reduce repeated
entry and unnecessary navigation while retaining required reviews, evidence,
consent and approvals. Keep official terms in formal documents. Use literal
action labels and make each next step clear to first-time and older users.
Check readability, keyboard use, visible focus, error recovery and mobile
controls throughout the work.

Batch 68 (`ecefbd0e`) rejects stale signup and withdrawal forms after schedule,
deadline or registration changes. Batch 69 (`e2ebcd40`) notifies registered
volunteers of withdrawal deadline changes.

Keep the existing desktop style and three roles (Director, Coordinator,
Volunteer). Departments submit by link without a separate account.

1. Director opens the university annual call.
2. Coordinator opens the campus call.
3. Departments submit proposed activities.
4. Coordinator includes accepted proposals in the campus masterlist and sends it for approval.
5. Director confirms the masterlist once.
6. Coordinator creates activities from approved proposals.

### Published fixes — Test folders and dependencies (`18f3218f`)

- Both remotes include the Vite lockfile fix (`c4c7382c`).
- Run `python -m pytest` from the root. Pytest now uses `tmp/tests/` for
  temporary files and cache, retaining failed test directories from up to
  two runs. Avoid pointing `--basetemp` at a shared folder because pytest
  clears it. The 44 browser QA scripts use [qa_paths.py](scripts/qa_paths.py)
  to write under `tmp/tests/qa/`.
- The Windows launcher installs or checks every dependency in
  [requirements.txt](requirements.txt) and runs `pip check` before touching
  the database on each start. The cssbeautifier range now accepts 2.0.3.
  For optional browser and PDF checks, run
  `python -m pip install -r requirements-tools.txt`, then
  `python -m playwright install chromium`.
- A clean Python 3.14.3 environment built React and seeded the 2026 demo
  with `-SkipServer`. An offline rerun reused the database and the Flask
  test client returned HTTP 200 for `/`. Dependency checks and 23 startup
  and Railway tests passed. The seed test was deselected because setup
  exercised seeding separately. Python 3.11 passed an offline dependency dry run.
- Pytest collected 1,690 tests. The full suite was not run. Three workflow
  tests and six browser landing checks passed. A separate profile check
  failed the 44 px control-size assertion in `scripts/qa_profile_settings.py`
  at line 55. This remains open.

### Local cleanup only

Removed 415 generated caches and 33 empty folders. Moved 167 old test folders
intact to the ignored `output/qa-archive-20261223/`. **Do not recursively
delete this archive.** Two archived folders, `.qa-publish-aop-staged` and
`.qa-publish-needs-temp`, contain junctions to the project's `node_modules`.
The operational database, uploads, dependencies and `.qa-report-year-temp/`
were preserved.

### Published fixes — Entry points and Windows setup (`f3e08d00`)

- On another Windows computer, install Git, Python 3.11 and Node.js 22.12+
  with npm. Clone `New-Flow` and run `.\setup-windows.cmd` from the project
  root for both first setup and later starts. See the [Windows setup guide](README.md#one-command-windows-setup-sqlite).
- The launcher prepares dependencies, builds React and serves the Hub at
  `http://127.0.0.1:5000` by default. Use `-Port 5001` if needed and available.
  It creates `instance\seed-2026.db` on first use and reuses it on later runs.
  A clone excludes local databases and uploads. Use `-Database` for a separate
  dataset. Only use `-Reset` when intentionally backing up and reseeding.
- [Windows setup](scripts/setup_windows.ps1) uses `npm.cmd`, checks the Node.js
  version and calls Flask through `app:create_app` for seeding and serving.
  The root `app.py` wrapper was removed. Production retains [wsgi:app](wsgi.py).
  [The 2025 report demo](scripts/report_demo.py) remains an isolated QA fixture.
- [The 2026 seed](app/seed_2026.py) now stores sample evidence in the private
  `milestones` folder and records verification for completed terminal reports.
  This fixes first-run consolidation without weakening evidence checks.
- All 24 startup and Railway configuration tests passed. An isolated Windows
  setup using installed dependencies built React and seeded 103 accounts,
  97 activities, 46 campus reports, nine masterlists and 27 proposals.
  All four quarterly consolidations included nine campuses. A second run
  reused the database. The Flask test client returned HTTP 200 for `/`.
  Setup used `-SkipServer`. The existing port 5001 process was left running
  with its original launch settings. Verify its database before restarting.

### Published fixes — Masterlist approval and activity posting (`66c4aac8`)

- Director approval forms mark required evidence with a red asterisk and explain
  what to attach. A brief toast and persistent “Approval saved” label confirm
  the save. Saving evidence alone leaves the masterlist awaiting confirmation.
- Reviewed History now includes existing workflow actions for masterlists and
  proposal revisions that reached the Director, even when finding reviews are
  disabled. Campus-only drafts stay private. The annual call table distinguishes
  missing campus commitments from approval state and revision coverage.
- The Director’s annual call and Coordinator’s endorsed masterlist refresh on
  return to a clean tab. Confirmed progress shows activity preparation available.
- Save draft shows saving and saved states. An approved office outside the campus
  department list stays linked to the proposal without blocking review through
  an invalid department default. More activity settings has a reversible arrow.
  An optional location no longer appears as a failed publication check.
- 71 distinct targeted tests passed across runs, including regressions in
  [masterlist review](tests/test_simple_hub.py) and [activity posting](tests/test_simple_hub_activities.py).
  TypeScript and the React build passed. An isolated Lingayen walkthrough
  verified evidence feedback, refreshed coverage, history, confirmed progress,
  draft reopening, private review and publication. A test volunteer registered
  successfully through the Flask test client. The settings toggle was checked
  by keyboard at 390 px. No full-suite rerun or live-data verification was done.

### Batch 70 published — Capacity and stale edits (`97479a8b`)

- The [activity API](app/routes/api_v1_activities.py) and [Coordinator save route](app/routes/coordinator.py)
  now use the [signup occupancy rule](app/services/roster_identity.py). Only
  confirmed and completed registrations occupy slots. Pending and withdrawn
  rows remain in the roster history. Saves below actual occupancy are rejected.
- The [edit version](app/services/activity_workflow.py) covers the original
  editable values, including venue. Missing or stale versions prompt a reload
  and preserve newer changes. Volunteer signup still uses its own review check.
- The [Coordinator editor](ui/activities/CoordinatorActivityEdit.tsx) displays
  occupied slots and keeps the save confirmation visible after reload by
  tying it to the activity path, which stays the same when the version changes.
- All 17 targeted tests, TypeScript and the React build passed. An isolated
  Chromium check used two tabs at 1366 × 768 and 390 × 844. A one-slot activity
  with a withdrawal and a confirmed replacement saved Hall C. The older tab
  prompted a reload and could not restore Hall A. No live data was changed.
  The full suite was not rerun.

### Batch 71 published — Venue changes (`a9403526`)

- [Volunteer signup](app/routes/events.py) checks the location reviewed before
  joining. A change clears consent and requires a fresh review. Withdrawal
  checks remain separate.
- [Coordinator edits](app/routes/coordinator.py) record old and new locations
  in the existing audit entry and notify pending and confirmed account holders
  once per change. Schedule and venue changes share one notice. Clearing a
  venue directs volunteers to the Coordinator. Unchanged locations send no notice.
- In an isolated 1366 × 768 Chromium walkthrough, an old Hall A form could
  not register after the move to Hall B. Fresh consent succeeded. Moving to
  Hall C created one location notice. Both edits appeared in the audit log.
- All 23 tests in `tests/test_volunteer_journey.py` and
  `tests/test_coordinator_activities_refined.py` passed, including recipient
  scope, combined notices and cross-campus denial. The full suite was not run.

### Published usability work leading to Batch 80

- **72** — Measured six tasks in isolated Chromium sessions. Endorsement took
  five activations, Director confirmation three, posting five from the confirmed
  record and signup four from Home. Field entry is counted separately.
- **73 and 73.1** — Clarified labels, instructions and validation across all roles.
- **74–76** — Simplified Director review and history, Coordinator masterlist
  preparation and access to posted activities, and Volunteer signup and cancellation.
- **77–78** — Simplified attendance, evidence review, quarterly report
  preparation, dashboard shortcuts, navigation and notification links.
- **79** — Improved readability, touch targets and keyboard navigation.

### Earlier verification for Batches 68–69

- Batches 68–69 passed 42 distinct targeted checks and a 1366 × 768 desktop
  walkthrough using isolated Lingayen and Urdaneta data for 2026–2028.
  The walkthrough used seeded reports and some authenticated API requests.
- The subsequent audit passed nine checks covering approval, campus access,
  multiple activities, report deduplication, exports and commitments. The local
  `instance/impact69_check.py` probe reproduced all four defects. It prints
  observations, so a passing probe does not establish that the defects are fixed.
- Keep private forms and local QA files out of commits. The older full-suite
  results below are historical. No full-suite rerun was performed for this audit.

## Current handoff, 18 December 2026

### Resume here

The code fixes are committed on `New-Flow`. The 18 December full Python
suite collected 1,644 tests. After rerunning files changed during that run,
1,311 passed, 314 failed, 16 skipped and three were expected failures.
All 52 annual-goal tests and 91 registration and signup tests passed.
Twenty-nine JavaScript tests passed. The remaining Python failures are
listed in the local, Git-ignored `instance/full-recheck-18/failures.csv`.
The QA records below are dated evidence, including earlier superseded counts.

The latest work reduces typing and backtracking for Coordinators and Directors.
Keep the flowchart and **one Director institutional approval per masterlist**.
The Coordinator verifies evidence, reviews the private quarterly draft and
explicitly endorses it. The Director reviews accomplishments and can request a
correction. Preserve frozen v1, keep v2 private until re-endorsement, and retain
the original attachment for results-only corrections.

The working form DOCX files stay private under `instance/rei-forms/2026/`.
No live database was changed.
The older 16 December next step is superseded. [Activity preparation drafts](app/services/hub_activity.py)
now use `activity:new:{proposal.id}:{proposal.version}` with legacy draft lookup.

### Four active outreach forms, 18 December

Use 1.1 Proposal, 1.2 Evaluation, 1.4 Terminal report and 1.5 Client survey.
The private 1.3 file is retired. Keep historical evidence and frozen reports.
Coordinators can add an editable five-year impact review under Recommendations
for each included activity. No scheduled task or additional approval is involved.

After delivery, Coordinators can first upload 1.2, 1.4 and 1.5. Existing
decisions and file replacement restrictions still apply. Verify each reviewed
file explicitly. The quarterly draft can fill matching decisions, editable
reasons and unambiguous verified attachments together. Review the selections
before endorsement. See the [four-form retest](docs/qa/REI_FOUR_FORM_WORKFLOW_2026-12-18.md).

### Earlier five-form implementation, superseded 18 December

Coordinators and Directors can open **Reports & analytics → Forms**.
The five 2026 DOCX working copies live in the Git-ignored
`instance/rei-forms/2026/` directory. Files use the names `proposal.docx`,
`post_evaluation.docx`, `impact_analysis.docx`, `terminal_report.docx` and
`client_survey.docx`. Keep these copies outside static assets and source
control. A separate installation needs its own private copies. Director
uploads remain versioned separately. The default local MySQL service was
offline. Verification used disposable databases.

Form 1.1 supplies proposal and planning suggestions. For a single included
activity, verified forms 1.2–1.5 can supply editable results for blank fields.
Review the source filename beside each suggestion. Terminal values take
precedence. Only an explicit individual survey rating that matches its
score is suggested. It is not a campus average. Photographs, scans and
ambiguous layouts require manual entry. Required post-activity forms can
be verified after completion without reopening applicability decisions.
The approval and endorsement sequence is unchanged.

The five original documents matched their source bytes. Blank originals
produced no suggestions. In-memory filled copies exercised all five readers.
Chromium verified staff access, keyboard navigation, responsive layout and
edited results on disposable data. The build and TypeScript passed. Five
test modules passed 74 tests before final refinements. A subsequent focused
run passed nine tests, including DOCX upload and PDF table extraction.
The full suite and click audit remain outstanding.

### PDF suggestions implemented locally, 18 December

1. The private quarterly editor suggests **Campus role** (Conducted or
   Participated) and **Beneficiary encounters** from the current verified
   terminal PDF for each included activity. Both remain editable. Zero counts
   are valid. The editor preserves saved choices and warns about missing details.
2. Selecting a campus memorandum PDF suggests **Submission period (days)**
   and **Campus commitment** from clear labels. Manual entries take priority.
   An open call keeps its deadline unless staff enter a reset period.
   The closing preview and explicit issuance confirmation remain in place.

Disposable Chromium checks covered memo replacement, a saved 30-day call
with commitment 12, the open-call deadline safeguard, editable warnings,
and endorsement freezing one conducted activity and 22 encounters. The React
build, TypeScript and diff checks passed. The Simple Hub, Simple Hub reports
and consolidated end-to-end suites passed 63 tests. Six focused tests passed
after further changes, including a new ambiguity test. The full suite and
end-to-end click counts were not rerun.

Next, repeat the workflow audit with both features enabled. An opt-in
shortcut for matching decisions during verification remains untested.

The **earlier simulations** yielded 33 clicks and four typed entries with complete
activity details, or 32 and four with attendance saved after delivery. The
simulation excludes choosing the optional campus PDF. No additional approval
is needed.

### Verified workflow

Use the [latest audit and stage breakdown](docs/qa/STAFF_WORKFLOW_AUDIT_2026-12-18.md#recheck-after-expanding-the-sample-proposal)
for comparisons. Six app runs and two simulations used disposable synthetic
records in desktop Chromium. Each reached Q2 2027 analytics with one approval.

| Current app path | Coordinator clicks | Director clicks | Total | Typed fields | Dropdowns |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard | 22 | 7 | 29 | 4 | 3 |
| Correction | 24 | 9 | 33 | 6 | 3 |
| Correction after delivery | 23 | 9 | 32 | 6 | 3 |
| Correction with Conducted and 22 encounters | 25 | 9 | 34 | 7 | 3 |
| Same completed details after delivery | 24 | 9 | 33 | 7 | 3 |
| Correction without prior decisions | 23 | 9 | 32 | 11 | 8 |

The **33-click, six-entry** run left classification and encounters blank.
Use **34 clicks and seven entries** as the baseline for complete activity
details. After-delivery runs saved attendance while the roster was still
editable and opened Documents directly. Matching runs assumed five existing
decisions and reasons, readable labeled PDFs and one eligible volunteer.
Counts exclude login, Home resets, native file selection and non-staff actions.
The six entries were planning reference ID, university target, submission
period, campus commitment, Director return reason and revised actual services.

### Implemented locally

- The [sample proposal](static/guides/sample-volunteer-proposal.pdf) supplies
  posting fields and all five editable expected quarterly results. Follow
  [proposal capture](app/services/proposal_record.py), [activity defaults](app/services/hub_activity.py)
  and [quarterly suggestions](app/services/hub_reports.py). Expected services
  stay separate from actual services.
- [Director evidence](ui/proposals/ApprovalEvidenceForm.tsx) suggests authority,
  ID and date from a labeled PDF. One shared PDF can cover selected revisions
  or all uncovered revisions. [Server checks](app/routes/simple_hub.py) validate
  exact revision coverage before separate institutional confirmation.
- [Activity documents](ui/activities/main.tsx) upload the first terminal PDF
  on selection. Verification stays explicit and can open a private draft.
  The [PDF reader](app/services/hub_documents.py) supports labeled values.
  Verified actual results and eligible closed attendance remain editable.
- [Matching decisions](ui/reports/MatchingReasons.tsx) fill blank decisions
  and reasons when activity records agree. The [endorsement summary](ui/reports/EndorsementSummary.tsx)
  reflects edits and proposed values, flags missing reasons, distinguishes
  source PDFs from attachments and links to missing activity details.
  Classification and encounter warnings are advisory. See [draft handling](ui/reports/CoordinatorReports.tsx)
  and [save and endorsement checks](app/routes/hub_reports.py).

The React build, TypeScript check and diff check passed during this work.
The latest proposal and reporting selection passed 12 tests. The full suite
was not rerun. The browser counts came from session-specific Playwright runs.
Use the audit's fixture and counting rules when repeating them. Skills used
included Headroom, Modern Web Guidance, PDF and webapp-testing.

## Current handoff, 16 December 2026

### Current state and next fixes

The attendance and Prepare Activity changes below belong to this source
checkpoint. They have not been deployed or applied to a live database.
Presentation rehearsal output, `docs/presentation-2026-12-16/serve.py`,
`package-lock.json`, and the separate Coordinator CSS edit remain outside this
checkpoint. Keep those working files intact.

Next workflow fix is independent activity preparation drafts. The current
`activity:new` draft key permits only one in-progress proposal per coordinator.
A draft for one confirmed proposal blocks preparation of another. Store and
resume drafts by proposal and revision, preserve staged files, and verify that
discarding one draft cannot remove another proposal's work.

Other work to evaluate after that is volunteer schedule conflict detection in
recommendations and registration, automatic slot offers when registrations are
cancelled, proposal revision comparison, and a year-end unresolved-work view.
Quarterly report creation already gathers eligible activities automatically.
The report workspace offers manual inclusion when more become eligible later.

Known test cleanup remains. A targeted 15 December run recorded five legacy
proposal publication failures and two external registration page failures.
Several older server-rendered page assertions also target routes that now
redirect into React workspaces. Investigate the failing fixtures and current
behavior before changing application rules. A full suite run has not been
completed for this set of changes.

### Local approved proposal shortcut

Prepare Activity displays the approved PDF beside the form on wide screens
and above it on narrow screens. Other file types have a download link. The
existing private document routes enforce campus access and revision checks.
The live To review list links to incomplete fields, including date and time
issues. Publishing remains a separate action. Chrome checks on a synthetic
two-page PDF covered both layouts, focus and retained input across pages.

The coordinator action is now **Prepare Activity**. Departments create the
activities. Coordinators prepare the approved details for posting and publish
in a separate step.

Coordinator Home opens the prefilled activity form for the selected confirmed
proposal and annual cycle. Opening the form does not create a draft. A matching
saved form can be resumed. A different saved activity draft takes the coordinator
to Saved Drafts first. Back to activities retains the year. The proposal picker
remains available on the activity list.

Five focused tests and the TypeScript and React build checks passed. Chrome
verified the Home link, populated fields, heading focus and return navigation
for a synthetic 2025 proposal at mobile and desktop widths.

### Local midnight attendance update

Unmarked confirmed and completed registrations for approved activities with
a known end become Not Attended (System Default) at Philippine midnight after
the end date. The default is computed on read, including for past activities
unless an explicit `ATTENDANCE_DEFAULTS_EFFECTIVE_FROM` cutoff protects them.
Recorded marks take precedence. No attendance rows or participation credit
are created. Roster filters, counts and reporting use the effective status.
Evidence and duplicate-presence checks still apply.

The midnight boundary test, consolidated reporting and two-campus journey
passed after updating the old missing-attendance expectations. TypeScript,
React build and isolated Chrome roster filter checks passed. Five older
page tests passed only with the legacy rendering path selected. The built
workspace redirects those URLs. No deployment or data migration.

### Feature recheck at `1f9f4d5`

- The 12 December activity-form notes below are historical. In
  `ui/activities/main.tsx`, “Registration and activity settings” opens by
  default. Required controls and publication checks already exist.
- Approved proposals prefill title, public description, location, start and
  end times, slots, participant target and SDGs. The focused
  `tests/test_simple_hub_reports.py::test_approved_posting_defaults` test
  passed on 15 December. In `app/services/proposal_record.py`, schedule
  extraction expects Start Date and End Date labels with YYYY-MM-DD HH:MM
  or YYYY-MM-DDTHH:MM values. Other formats may need manual entry.
- Existing features include attendance reminders, report deadline indicators,
  batch report actions, proposal and report histories, volunteer recommendations
  and participation history. Attendance establishes presence only. Do not
  derive verified hours from scheduled duration.
- Possible improvements to evaluate include warning volunteers about overlapping
  registrations and offering reopened slots to a waitlist. The current join
  route in `app/routes/events.py` checks capacity and duplicate signups.
  These ideas are suggestions, not approved changes.

### Regression recheck, 15 December

In addition to the passing prefill test, 65 tests passed and 7 failed across
`test_workflow_efficiency.py`, `test_proposal_record.py`,
`test_posting_essentials.py`, `test_consolidated_e2e.py`,
`test_external_advance_registration.py` and `test_notifications_drafts_ui.py`.
The earlier draft-list failure did not recur. Both external advance registration
cases still failed. Five proposal publication cases failed, covering record
visibility, rollback and three partnership variants. Check the older draft
fixture against the confirmed-proposal requirement before changing application
behavior. This was a targeted local run. No full-suite or browser verification.

### Workflow and presentation checkpoint

- The presentation package is published as `6f7a8e8` on `New-Flow` in both
  `origin` and `thesis`. It contains a synthetic 2026 dataset, sample PDFs,
  role-specific launchers, and a timed proposal-to-reporting walkthrough under
  `docs/presentation-2026-12-16/`. Each launcher copies the snapshot for a fresh
  local run. The demonstration uses loopback ports 5010–5013 for rehearsal and
  5020–5023 for the presentation. No real campus data was changed.
- This follow-up commits the accumulated local workflow changes and this
  handoff. They cover annual cycle rollover, duplicate attendance protection,
  proposal review and activity navigation, reporting deadlines and eligibility,
  Director reconciliation and consolidation, notifications, and related UI and
  regression tests. See `docs/qa/phase-6a-workflow-and-year-audit.md` for the
  year audit. Existing historical notes below describe earlier states.
- Verification for this follow-up passed on 15 December 2026. The focused
  workflow suite had 17 passes across cycle and roster, efficiency, attendance
  search, and consolidated end-to-end tests. Tailwind and React production
  builds passed. The first pytest attempt hit a local temporary-directory
  permissions error; rerunning with an explicit writable base directory passed.
- Presentation assumption: the 10 AM–noon slot is 16 December 2026 in
  Philippine time. The Director exports consolidated data for the official
  report prepared outside the Hub. The presentation dataset and credentials
  are synthetic and intended for local use only.
- No deployment or live database migration is part of these commits. Confirm
  that the local demo process is running before opening its role links. Later
  changes to the workflow require a fresh build and a targeted regression run.

## Local enhancements recheck, 12 December 2026

- Rechecked the user's Enhancements.txt after they reported unfinished fixes.
  Director generated-queue Inspect now opens prescriptive advice, including when
  Finding Reviews is disabled. The queue uses one stable shell across active,
  own-action, waiting and reviewed history, retaining enabled review tools.
- Both roles now use shared Analytics navigation: Reports/Analytics on the left,
  four mini-tabs on the right, selected state and stable placement across views.
  Upload evidence opens the picker on repeated clicks. Ended document correction
  requests are now blocked on the server and hidden in the UI. Home attendance-gap
  actions describe the lock rather than asking for an impossible edit.
- TypeScript/build, 11 focused tests, and desktop/mobile Playwright checks passed.
  Existing Home labels, activity-detail scrolling, report Apply filters and
  unpublished-call disabled/dimmed states were rechecked successfully.
- Full item-by-item results: `docs/qa/ENHANCEMENTS_RECHECK_2026-12-12.md`.
  Local preview refreshed on port 5000 using the same isolated demo database.
  Changes are uncommitted; unrelated Volunteer/auth work remains in the tree.
  The 15 December feature recheck above supersedes the earlier pending items
  for required settings and proposal schedule/location extraction.


## Volunteer journey remake, 12 December 2026

Local changes only. No commit, push, deployment, schema change or data reset. Preserve the independent Director edits below.

1. **Shell and account entry.** Home, Find activities, My activities and Profile share the volunteer frame and responsive navigation. Header notifications and secondary support remain available. Account creation, policy gates, recovery and volunteer session expiry retain the internal destination. Passwords and participation consent stay out of drafts.
2. **Discovery and joining.** Shared discovery filters, capacity and personal registration state drive the listing and JSON responses. Details lead to consent or the existing registration. Consent checks the displayed versions, uses the existing POST and verifies a lost response against the signed-in user's event registration. SQLite writes reserve the writer before capacity checks.
3. **Participation.** Home shows the next commitment, month schedule, notifications and secondary recommendations. My activities owns history, filters and registration links. Attendance and registration are separate. Withdrawal rechecks eligibility at submission and retains historical cancellation decisions.
4. **Account and supporting pages.** Profile returns to the relevant section, shows recommendation failures and explains participation levels. Volunteer notifications link to owned registrations or available activities. Signed external links support direct withdrawal with no sign-in or new signup form. Volunteers use the existing Jinja Saved Drafts page.
5. **Audit.** Isolated SQLite fixtures and loopback Chromium with CSRF enabled. Public discovery through sign-in, consent, registration, filtered history and withdrawal passed with JavaScript enabled and disabled. The lost-response simulation committed the join, discarded its response and recovered the registration via GET. Signed-link withdrawal passed without JavaScript. Checked 1440, 1100, 390 and 360 px for page overflow and initial focus, plus keyboard traversal at 360 px. Reviewed Web Interface Guidelines and corrected signup overflow, font-dependent navigation icons, active contrast and focus spacing. Local database access was read-only for aggregate counts.

Verification used the authentication, opportunity, registration, external advance registration, profile and notification/drafts suites followed by targeted reruns. All 11 new tests in tests/test_volunteer_journey.py passed, including concurrent last-place registration, changed requirements, account onboarding, expired recovery, rollback and ownership. Updated stale volunteer wording and redirect assertions. The legacy campus credit fixture now queries historical AOP results with an ended activity. TypeScript no-emit, Tailwind compilation to tmp, JavaScript syntax and git diff whitespace checks passed.

Remaining limitations. The wider run was not green. Both cases of test_advance_registration_from_attendance_and_external_pages expect legacy staff pages that now redirect. test_draft_labels_order_scope_resume_and_upload_discard expects Coordinator draft rows in server HTML while the built staff workspace loads them client-side. Three retired cancellation-request tests are marked expected failures. Reruns were targeted, not a second complete suite. Browser checks used Chromium and fixture data. No live email delivery, production database concurrency or physical-device testing.

## Local follow-up, 12 December 2026: external endorsement wording

- User clarified that documents are prepared and approved outside the app; the
  app stores copies and records their status. Updated consolidation package
  actions and confirmation to “Record external endorsement,” removed A/B action
  labels, and explained why an unchanged saved draft cannot be saved again.
  The dialog explicitly confirms an external decision and explains version locking.
  Matching fallback package copy, success message and new audit wording were updated.
- Existing package status codes, permissions, source validation, locking and retry
  behavior are preserved. Recorded-by is the app user recording the decision;
  this change does not add an external signatory/date/reference capture form.
- TypeScript, React build, whitespace checks and the endorsement retry/frozen
  figures regression passed. Playwright checked the actual full-year draft at
  1365px and 390px: dialog text, initial safe focus, Escape dismissal, saved-draft
  explanation, no page errors and no page overflow. No endorsement was made.
  Applied existing PSU typography/palette, native-dialog Modern Web Guidance and
  Web Interface Guidelines. These follow-up changes are local and uncommitted.
- At this checkpoint the activity-form simplification was interrupted.
  See the 15 December recheck for the current settings behavior. Broader
  document workflow alignment and the Home task-list plan were pending then.

## Current handoff, 12 December 2026

This checkpoint supersedes older local/publication and OVPREI workflow notes below.

- Published commit: `1246f82` on `origin/New-Flow`
  (`Xed-stack/Psu_VolunteerHub`). It contains the Director/Coordinator enhancements
  and system documentation version 1.1. No deployment was performed.
- Implemented: ended activities lock event changes, attendance, announcements,
  evidence decisions and verification. Older activities without an end time lock
  at their start. Coordinators may upload missing required evidence after the end,
  but cannot replace existing evidence or upload unrelated supporting files.
- Director consolidation exports CSV from the selected frozen package, with one
  row per included activity. New OVPREI submission/receipt actions are removed and
  their write routes return 410. Earlier recorded entries remain readable.
  Directors prepare the OVPREI report outside the system using exported data.
- Coordinator attention tabs filter and highlight the selected queue; Inspect
  opens the activity detail. Unpublished campus-call controls are disabled.
  Director Analytics keeps Overview, Comparisons, Needs Attention and Executive
  Brief under Analytics, with Open Reports only in Overview. Mobile tab wrapping
  and the Executive Brief selected state were fixed after Playwright checks.
- Documentation: `docs/plans/director-coordinator-enhancements.md` records the
  implemented scope. `docs/PSU_Volunteer_Hub_System_Documentation.docx` is version
  1.1 dated 12 December 2026 and describes the implemented workflow. Its content
  and Word structure were checked; final page rendering was blocked because the
  bundled LibreOffice executable is unavailable. Visual pagination is unverified.
- Verification: TypeScript and React production build passed before publication.
  Playwright checked Director/Coordinator screens at desktop and 390px mobile
  widths, selected Analytics views, CSV download (18 activity rows), unpublished
  calls and an Inspect destination without page errors or horizontal overflow.
  Latest focused runs passed 22 consolidation tests before reaching an obsolete
  queue assertion, then all 5 updated queue tests passed. The remaining run had
  37 passes and 5 failures; the lifecycle expectation was corrected and both
  ended-activity tests passed. Four legacy document-screen tests still expect the
  old rendered page instead of its existing redirect to React Activities. The
  full suite is not green. Staged whitespace checks passed.
- Local preview was launched on `http://127.0.0.1:5000` using an isolated copy,
  `instance/codex-local-20261211.db`. Verify the live process before reusing it;
  do not run a setup/seeding command against the user's existing database.
- Preserved unrelated local work: `skills-lock.json`, generated `.flowchart-inspect/`,
  `docs/diagrams/`, and the test upload under `static/uploads/events/`.

### Next plan: simplify the full Coordinator and Director process

Planning is complete enough for review, but implementation has not been approved.
The request to push the latest fix authorized publication of the earlier work.

- Agreed: retain every existing approval point; use each role's Home task list
  with direct links into existing workspaces; show one primary task per record,
  with a short checklist and warnings inside the record.
- Agreed: keep attendance locked after an event ends, include activities with
  missing attendance in reports, show a warning, and allow Coordinator endorsement
  and Director review/return/consolidation. This is planned behavior; the current
  eligibility rule still blocks activities with missing attendance.
- Proposed for review: carry incomplete attendance coverage through frozen
  reports, consolidation, CSV and Analytics; label known presence counts partial
  rather than implying a complete total. Preserve historical frozen records.
  Apply the same ended-event boundary to reporting for records without end times.
- Implementation should first align eligibility and attendance coverage, then
  task selection/direct links and record checklists, and verify the full role
  paths, locked writes, approval boundaries and CSV data with browser checks.
- Canonical planning Page:
  https://chatgpt.com/space/page_c44bbb02c1e4819193e401a68471d43b
  The last connection returned `page_read_forbidden`; the final detailed steps
  are in chat and pending reconciliation into that same Page when access returns.
- User preferences: apply antislop during implementation; ponytail was explicitly
  turned off. Headroom was reviewed and no compression integration was applicable.


## Publication checkpoint, 6 December 2026

- User requested committing and pushing all accumulated project changes before
  starting the next end-to-end alignment audit. Destination: existing New-Flow
  branch and its origin/New-Flow upstream (Xed-stack/Psu_VolunteerHub).
- Pre-push checks: 38 remade-screen regression tests passed in isolated databases;
  TypeScript, production Vite build and staged whitespace checks passed.
- Included all 65 changed/new source, UI, template, regression-test, QA-documentation
  and Windows setup files. Generated .flowchart-inspect/ files and the one-pixel
  static/uploads/events/ddfd118974d34f2483d403abbd5b1b5c.png test upload remain local.
  Ignored databases, environment files, build outputs and temporary artifacts are
  excluded. No database reset, seeding, merge to main or deployment was requested.
- Next work remains the cross-screen end-to-end alignment audit, beginning with
  Coordinator activity readiness through campus report endorsement, then Director
  return/revision and university package endorsement/submission/receipt.

## Director Reports list accuracy and navigation, 6 December 2026

- Updated the existing list, preserving its layout. Added Reports / Analytics /
  Consolidation navigation, dynamic quarter/full-year labels, distinct eligible
  campus coverage, scoped gaps and separate historical campus versions. Private
  drafts remain excluded. Returned, historical, campus-endorsed, awaiting-review
  and legacy campus submission states have explicit labels and suitable actions.
- New app/services/director_reports.py supplies Director/admin-only directory
  metadata through the existing workspace API; Coordinator payload is unchanged
  apart from a null director_directory field. Exact saved report IDs or frozen
  reference/version pairs establish package membership. Availability never implies
  inclusion. Package labels use real draft/endorsement/submission/receipt state;
  historical packages are identified. Additional memberships use native disclosure
  to keep the existing table compact. Current endorsed package is shown separately
  from any draft. University submission and receipt copy points to the package;
  existing campus-level submission records are retained and explicitly labeled.
- Review queue now also recognizes exact frozen reference/version membership and
  ignores historical endorsed package versions. It stays consistent with the list.
- Extracted DirectorReportsBoard.tsx and scoped director-list.css. List page and
  history state stay in URL; saved scroll/table scroll/focus restore on report
  return. Package links carry a validated same-origin return_to through package
  tabs/details. The shared inline navigation hook accepts data-inline-scroll=restore
  to avoid overwriting the list's restored position with the review page position.
- TypeScript/Vite and whitespace checks passed. 14 distinct list/review/package
  regression tests passed; the final expanded list assertions also passed (3).
  Isolated Chromium verified scoped counts, tabs, quarter/full-year labels, history,
  pagination, report/package return context and empty state. Read-only live checks
  passed Q4, Q3, full-year, report return and 1440/1100/860px overflow without
  browser errors. Scripts/screenshots: tmp/check_director_reports_list*.py and
  tmp/director-list-visual/. No live report/package records changed.
- Applied existing Frontend Design direction, Headroom scope review, Modern Web
  Guidance responsive-table guidance, and current Web Interface Guidelines audit.
  Antislop/Ponytail remain off by the user's earlier choice. Both previews refreshed
  with existing instance/seed-2026.db. Latest launchers: 5000 PID 17872, 5001 PID
  17852; verify child processes before restart. Changes remain local/uncommitted.

## University Consolidation Package states A–K, 6 December 2026

- Remade both consolidation source selection and selected-package views using the
  supplied screenshots: compact PSU header/filters, five workflow steps, campus
  coverage, eligible source table, unchanged saved totals, exact saved sources,
  package actions and version history. UI: ui/reports/DirectorConsolidation.tsx,
  director-consolidation.css, wired through ui/reports/main.tsx.
- Kept Summary, source details, Detailed Annex, protected Receipt Evidence and
  printable A4 brief. Existing ConsolidationPackage.tsx supplies the preserved
  detail/print views and delegates receipt actions to the new inline save flow.
  Filters, source pagination and selected version are represented in the URL.
- Added app/services/consolidation_workspace.py metadata. Source candidates use
  the existing server period/eligibility validators. Invalid saved selections are
  shown separately and never silently replaced. Historical/endorsed displays use
  their exact frozen source versions, including sources subsequently returned or
  superseded. Empty candidate lists do not hide saved packages.
- Saves create a real draft version. Revising an existing package retains its
  reference and increments its version, preserving the old row/snapshot. A newer
  draft does not supersede the current endorsed package; an older draft becomes
  historical when a newer saved version exists. An older endorsed package becomes
  historical only after a newer version under that reference is endorsed.
- Preserved existing backend deduplication and missing-value rules. Source snapshot
  metadata now includes report ID, campus name, activity count and endorsement
  date for future packages. Old snapshots remain untouched. Recorded presences,
  reported volunteers, encounters and unavailable distinct-person counts stay
  separate. Saving/exports do not imply endorsement, submission or receipt.
- Real saving, validation, failure/Retry and success states retain selections and
  entered/file values. Endorsement requires a native confirmation dialog identifying
  the exact package/version. Submission and receipt use existing endpoints and
  date/document validation. Receipt evidence review/correction/replacement remain
  available. Historical mutations are blocked in both UI and backend.
- Added saved request keys for safe replay of saves, endorsement and workflow
  actions. SQLite reserves the writer before reading retry state (FOR UPDATE is
  ignored there); other databases retain row locks. Retries confirm committed
  actions without duplicate versions/audit entries. Existing HTML behavior remains.
- TypeScript/Vite and whitespace checks passed. 38 distinct new/existing report
  tests passed (6 new consolidation cases). Isolated real-HTTP Chromium passed
  A–K, actual PDF receipt upload, evidence review, lost-save-response Retry,
  synchronized picker identity, historical locking and 1440/1100/860px overflow.
  Read-only live checks passed Summary/Sources/Annex/Receipt and empty period.
  No live package/report records changed. Scripts/screenshots:
  tmp/check_consolidation_refined*.py and tmp/consolidation-refined-visual/.
- Applied Frontend Design, Headroom scope review, Modern Web Guidance native-dialog
  guidance and current Web Interface Guidelines audit. Antislop/Ponytail remain off
  by user choice. Both previews reloaded with existing instance/seed-2026.db.
  Latest launchers: 5000 PID 15876, 5001 PID 17136; verify children before restart.
  Work remains local, uncommitted and unpublished.

## Director campus report review states A–G, 6 December 2026

- Replaced the selected Director report detail with the supplied PSU review layout:
  frozen identity and notice, findings/prior decisions, consolidation and return
  actions, evidence table, frozen result cards/narrative, and empty queue. The
  Reports list remains intact. New UI: ui/reports/DirectorReportReview.tsx and
  director-review.css; wired through ui/reports/main.tsx.
- Added Director/admin-only GET /api/v1/workspaces/report-review and presentation
  helper app/services/director_report_review.py. Drafts remain private. Returned
  frozen versions stay readable in this review endpoint, without relaxing the
  existing general report/document visibility rules.
- The queue uses actual current campus-endorsed versions, active period/campus
  filters, and saved endorsed package membership. Opening review or consolidation
  writes no approval state and does not automatically include or endorse a report.
- Findings use saved snapshot deficiencies. Current attendance/evidence checks are
  explicitly separate context. A roster greater than recorded presence is not
  treated as an error. Old snapshots with missing unit, partner-agency count or
  applicability reasons display missing data; no fictional F1–F5 verification or
  signature matching was introduced. Presence totals are labeled recorded presences.
- Real return validation (trimmed 3–2,000 characters), saving/navigation guards,
  failure with retained reason, safe Retry, saved decision and refreshed queue are
  implemented. Returned versions show the correct status/history and no repeated
  return/consolidation form. The exact returned version remains in the URL/reload.
- Return endpoint uses a conditional status update and confirms an already returned
  version without overwriting the original reason or duplicating audit/notifications.
  Frozen data is unchanged. Existing HTML redirects remain supported.
- TypeScript/Vite and whitespace checks passed. 37 report workflow tests passed,
  including 5 new review tests. Isolated Chromium passed A–G, lost-response recovery,
  real return/retry/reload, queue counts, field focus, list entry and desktop overflow.
  Read-only live checks passed at 1440/1100/860px. No live report records changed.
  Scripts/screenshots: tmp/check_director_report_review*.py and
  tmp/director-review-visual/. Modern Web Guidance forms/validation and the current
  Web Interface Guidelines were applied; Frontend Design and Headroom scope review
  were used. Antislop/Ponytail remain off by the existing user choice.
- Both previews reloaded with their existing instance/seed-2026.db environment.
  Work remains local, uncommitted and unpublished.

## Coordinator Analytics states A–F, 6 December 2026

- Matched the supplied desktop Analytics layout with scoped Coordinator styling:
  shared Reports/Analytics identity, applied/pending filter scope, metric cards,
  trend/funnel and live breakdown panels, annual source records, operational
  signals, coverage, and inline metric drill-down. Files:
  ui/analytics/CoordinatorAnalytics.tsx and coordinator.css. Existing functional
  Comparisons, Needs attention and Executive brief content remains available;
  Director interface was not redesigned.
- Added actual loading, empty, missing-target/incomplete and failed-load/Retry
  states. Year/quarter labels stay synchronized; pending filter values do not
  relabel already applied data. Failure keeps the requested filters and Retry
  repeats the real request. Request cancellation/timeout is handled. Switching
  Reports/Analytics preserves reporting year and period.
- Corrected Confirmed proposals to match its actual source; processing and
  proposal stages explicitly identify their annual scope. Category scope is
  described as live activity filtering, separate from endorsed totals, readiness,
  annual commitments and full-year trends. No new metric formulas were invented.
- Replaced Coordinator's misleading overlaid chart with three compact charts,
  each with its own labeled scale/source and shared exact-value table. Missing
  points stay gaps; an unavailable series displays an explicit missing state.
  Funnel percentages retain previous-stage denominators and overall conversion.
- Added app/services/coordinator_analytics.py records metadata only for the
  authorized Coordinator campus. Frozen drill-down matches the selected report
  year/quarter and metric total. Repeated activities contribute once across
  overlapping reports. Current live activity context is separately labeled and
  never substituted for frozen values. Links target exact report versions,
  proposal revisions, activity attendance or evidence sections. No blanket F1–F5
  requirement or approval claim was imported from the prototypes.
- Annual source records label annual scope separately from selected-period report
  coverage. Coverage no longer claims membership in a university package merely
  because a report is endorsed. Missing/zero targets retain no percentage.
- TypeScript/Vite, whitespace checks and 21 distinct new/existing Analytics tests
  passed. Isolated Chromium passed A–F, scope-correct drill-down/return focus,
  pending year labels, real loading/error/Retry, functioning subviews and desktop
  overflow. Read-only live checks passed at 1440/1100px; screenshots are in
  tmp/coordinator-analytics-visual/. No live records changed.
- Verified both local previews use instance/seed-2026.db, then reloaded their
  existing environment. Work remains local, uncommitted and unpublished. Applied
  CodeGraph, Frontend Design, Headroom scope review, Modern Web Guidance and Web
  Interface Guidelines audit. Antislop/Ponytail remain off by user instruction.

## Coordinator Reports states A–I, 5 December 2026

- Replaced the old Coordinator Reports board with the supplied desktop layout:
  report-type choices, scoped filters/metrics, selected and earlier quarters,
  separate annual/project tables, scoped history, and inline selected report.
  Implementation is ui/reports/CoordinatorReports.tsx and coordinator.css;
  Director Reports and Analytics screens retain their existing interfaces.
- Retained actual report preparation fields in an expandable section instead of
  importing the prototype's invented mandatory correction-summary field. Existing
  form decisions/documents, expected/actual results, indicators, exclusions and
  additional eligible activities remain available. Readiness uses the same server
  validators and quarterly eligibility as endorsement; Not applicable is respected.
- Added real inline save/validation/failure/Retry/success behavior. Requests retain
  field/file values on failure. Saving one section refreshes readiness and tables
  without losing unsaved values in other sections. Dirty guards cover navigation,
  refresh and Back; endorsement is separate and blocked while edits remain unsaved.
- Returned versions retain their notes. Revision reuses an existing revised draft
  instead of creating duplicates on Retry. Re-endorsement supersedes the original
  version while retaining history. Frozen rows use saved figures/evidence; links
  to current activity records are labeled explicitly. Missing snapshot units are
  displayed as missing rather than inferred from current records.
- Annual metric counts distinct activities from current endorsed quarterly
  versions, excluding annual/project copies; target is the campus call commitment,
  with an explicit missing state. Earlier-quarter and history lists respect the
  selected year. Deadline displays include actual reference and overdue state;
  selected report deadlines use that report's own period, not the list filter.
- Added app/services/coordinator_reports.py presentation helpers and API metadata.
  Existing mutation endpoints return JSON to inline callers; HTML redirects and
  role/campus authorization remain in place. No schema migration or new approval
  rules were introduced. Shared inline navigation now honors managed dirty forms.
- TypeScript/Vite, whitespace checks, 16 existing/new report tests plus the added
  datetime-deadline regression passed (17 distinct tests). Isolated Chromium
  replay passed A–I, real revision/save/endorsement, linked validation/focus,
  held saving response, failure/Retry, retained independent edits, read-only history,
  year scope and desktop overflow. Read-only live browser checks passed at
  1440/1100px. Preview screenshots: tmp/coordinator-reports-visual/.
- Both local previews restarted with existing seed-2026.db settings. No live
  report records changed. Work remains local, uncommitted and unpublished.
  Applied Frontend Design, CodeGraph, Headroom scope review, Modern Web Guidance
  and Web Interface Guidelines review; Antislop/Ponytail remain off by user choice.

## Edit scheduled activity states A–G, 5 December 2026

- Cloned the supplied desktop edit section inside the existing inline Coordinator
  detail panel: activity/status header, grouped information, two-column schedule,
  capacity fields, cover replacement, compact SDG/skills/AOP disclosures and footer.
  List controls and Director editing remain unchanged. Implementation lives in
  ui/activities/CoordinatorActivityEdit.tsx with scoped coordinator.css styles.
- Added real dirty/reset, validation/focus, saving, success, failure/Retry and
  read-only states. Failed requests retain values and the File input. Retry uses
  the existing server endpoint. Successful saves reload fresh record/list data,
  reopen the editor with feedback, and retain filters; moving schedule to another
  year updates the year filter. No prototype timer or in-memory fake save remains.
- Corrected reference inconsistencies: end strictly follows start; department,
  location and target remain optional; no invented target-versus-slots rule;
  existing registration capacity floor and server validation remain authoritative.
  Only upcoming published activities are editable. Started/cancelled snapshots
  show real saved values with disabled controls and no upload/save actions.
- API exposes read-only snapshots and actual registration count only in the
  authorized Coordinator summary. Mutation permission checks are unchanged.
  Navigation guard respects the editor's comparison against saved values; reverting
  values or checkbox selections clears dirty state. Collapsing preserves edits.
- TypeScript/Vite and five focused pytest cases passed. Isolated Chromium covers
  A–G, exact time validation focus, dirty/reset/navigation, held saving response,
  retained valid cover on failed save then real Retry success, fresh record values,
  read-only dates and desktop overflow. Existing six-state Activities replay passed.
  Read-only live verification passed at 1440/1100px; screenshot is in
  tmp/activities-refined-visual/live-edit-scheduled.png. No live records changed.
- Local previews on 5000/5001 restarted with their existing seed-2026.db settings.
  Work remains uncommitted/unpublished. Used Frontend Design, CodeGraph, scoped
  Headroom review, Modern Web Guidance and Web Interface Guidelines review.
  Antislop/Ponytail remain off per user instructions.

## Inline Coordinator activity detail reference, 5 December 2026

- Applied the supplied activity-detail reference only to the selected panel below
  the Activities table and pagination. Existing list controls, filters, search,
  queues and pagination remain unchanged. Closing restores the selection prompt.
- Scoped Coordinator styles match the workflow strip, Summary tabs with real
  counts, metrics, next-action callout, three-column record facts, disclosures,
  report handoff and confirmed proposal. Director styling is unchanged.
- Save feedback follows actual successful attendance, evidence or activity saves
  and reads refreshed server counts. No prototype completion or fake save logic
  was imported. Report preparation is server-gated by actual readiness and opens
  the authenticated campus workspace with the activity year and quarter.
- TypeScript, Vite build, four workflow tests, isolated six-state browser replay,
  and read-only live browser verification passed. List contents and controls are
  asserted unchanged after selection. Checked desktop overflow at 1440/1100px,
  keyboard/guard behavior, failed upload retention and disabled handoff states.
- Live Flask previews restarted with the existing seed-2026.db environment;
  no live activity records were changed. All work remains local, uncommitted and
  unpublished. Real counts and permitted actions intentionally follow server data.
- Used CodeGraph, Frontend Design, Modern Web Guidance save-announcement guidance,
  Web Interface Guidelines audit and Headroom scope review. Antislop and Ponytail
  remain off per the user's conversation instructions.

## Masterlists states A–H screenshot match, 5 December 2026

- Matched the eight follow-up Masterlists references: compact endorsement
  reference/status, unsaved badges and readiness warning, error/success banners
  with Retry save/Dismiss, returned frozen version, revised response panel above
  workflow, endorsed/confirmed frozen cards, and true no-eligible draft state.
  Required correction response has a character count, linked inline errors,
  interaction-timed invalid state, focus on failed submission, and recovery when
  corrected. Historical correction requests stop requesting action after
  re-endorsement; the saved response remains visible.
- Blocked-proposal metadata is available for any selected Coordinator masterlist,
  scoped to its campus/call. It is labeled separately from frozen membership.
  Frozen readiness describes retained revision data and policy, not eligibility
  of the current proposal pool. Unit verification remains informational. No
  approval stages, missing actors, or evidence transfers were invented.
- Confirmed Readiness includes exact activity shortcuts. Prepare activity invokes
  the existing membership card's guarded form; it does not create a second
  submission path. Resume/Open reuse exact supplied activity URLs. Frozen cards
  retain private PDFs and read-only verification indicators.
- TypeScript/Vite, whitespace review, four focused workflow regressions, isolated
  full-state Chromium replay, and read-only live verification pass. Replay now
  covers a failed save retaining all selections, Retry success, zero-membership
  retry/dismiss, response validation focus/ARIA, frozen rows, confirmed shortcut
  form dispatch, and a real empty masterlist. No browser errors or page overflow
  at 1440/1100px. Artifacts: tmp/masterlists-refined-visual.
- Modern Web Guidance required-field feedback and interaction-timed validation,
  plus current Web Interface Guidelines, informed review. Antislop/Ponytail
  remain off. Both previews were reloaded preserving seed-2026.db; all changes
  remain local, uncommitted, and unpublished.

## Activities states B–F screenshot match, 5 December 2026

- Applied the five follow-up state screenshots. No-match/empty-cycle views now
  omit table headers and the unrelated select-record placeholder, show the
  calendar empty icon and recovery action, retain accurate campus totals, and
  place the footer at the viewport bottom. Existing explicit selected records
  remain protected by the unsaved-edit guard.
- Documents now show compact requirement rows with actual verified/uploaded,
  missing, not-applicable, or decision-needed states. Native Upload/Replace
  disclosures reveal the existing file form and Save file action. N/A reasons,
  verification preview, versions, supporting photos, and reporting context stay
  available. Secondary context uses native disclosures instead of the sidebar.
- Ready results retain their task panel, View readiness focuses the checklist,
  and Open campus report links only to an actual supplied report version.
  Retained four real readiness rules; no fifth requirement was invented from
  the mockup. Cancelled details use a read-only inset, retained preparation
  status, non-applicable delivery stages, cancellation reason/time, and no writes.
- TypeScript/Vite, whitespace review, isolated six-state replay, and read-only
  live verification pass. Replay covers disclosure opening, file error retention,
  valid upload, unsaved edits/Escape/refresh, attendance save, readiness focus,
  cancellation, empty recovery, filter/Back state, and 1440/1100px overflow.
  Artifacts remain in tmp/activities-refined-visual. Modern Web Guidance native
  accordion/search-hidden-content and current Web Interface Guidelines applied.
  Antislop/Ponytail remain off. Changes are local, uncommitted, and unpublished.

## Activities screenshot match, 5 December 2026

- Matched Coordinator Activities to the latest screenshot: compact left-aligned
  header/toolbar, queue counts, filter/search layout, table headers and rows,
  rectangular status badges, action buttons, connected footer, five colored
  lifecycle stages, selected detail, four metrics, and prominent next-task panel.
  Coordinator list pages now hold ten records so seven records fit on one page;
  Director pagination remains five. Existing real filters and links are retained.
- Publication checks and the existing publish form now sit inside Record details.
  Checks derive from actual schedule/location/slots/unit and the existing server
  publication eligibility; no safety confirmation or approval evidence is invented.
  Review & publish focuses this section. Secondary preparation/edit/cancellation
  controls remain available as compact disclosures. Dates retain Philippine time
  with one timezone suffix per schedule range. No action due is shown as status.
- TypeScript/Vite and isolated Chromium replay pass: six UI states, upload errors
  retaining files, successful upload, unsaved Escape/refresh/navigation, real
  attendance save, Back/filter preservation, report readiness, and 1440/1100px
  overflow. Live verification also passes without changing activity records.
  Captures/scripts: tmp/activities-refined-visual, tmp/check_activities_refined.py,
  and tmp/check_activities_live.py. Modern Web Guidance responsive-table and current
  Web Interface Guidelines applied; Antislop/Ponytail remain off per user choice.
  Changes remain local, uncommitted, and unpublished.

## Masterlists screenshot match, 5 December 2026

- Matched the supplied Masterlists screenshot more closely: left-aligned cycle
  controls, compact type and spacing, full-width table inside its card, uppercase
  table headings, rectangular status badges, selected rows, green/orange workflow
  stages, endorsement divider/facts, compact readiness badge, and version history.
  Saved proposal cards precede other eligible revisions; checked cards are white
  and unchecked cards lavender, with verification badges at the upper right.
  Blocked cards now use the reference layout and specific navigation labels.
- Added the Masterlists breadcrumb and its Annual Proposals shell title. Scoped
  CSS specificity prevents shared Proposals styles from overriding this design.
  Real counts, workflow eligibility, version freezing, private files, correction
  responses, and action destinations remain backed by the existing records.
- TypeScript, Vite, whitespace checks, isolated browser replay (including blocked
  cards), and read-only live checks pass. Verified 1440/1100px overflow, native
  dialogs, unsaved edits, save/endorse/re-endorse, confirmed activity destinations,
  and empty states. Captures: tmp/masterlists-refined-visual. Both previews were
  reloaded using their existing seed-2026.db environment.
- Modern Web Guidance responsive-table/css-layout guidance and the current Web
  Interface Guidelines informed the review. Antislop/Ponytail remain off. Changes
  remain local, uncommitted, and unpublished.

## Coordinator Masterlists states and corrections, 5 December 2026

- Implemented the eight Coordinator Masterlist references in the existing React
  Annual Proposals workspace. Added actual status counts, selected records,
  cycle controls, editable membership, blocked proposals, saved readiness,
  frozen returned/endorsed/confirmed versions, correction responses, real actor
  and version history, private proposal PDFs, and exact activity links.
- Edited membership stays separate from saved membership. Endorsement requires
  saving changes first, opens a native confirmation dialog, and verifies the
  saved proposal/version snapshot on the server. Existing unit verification is
  informational; it is not an invented endorsement gate. Returned versions stay
  frozen and link to their revised draft. Re-endorsement requires the existing
  correction response. Confirmed records expose prepare/resume/open actions only
  when their exact proposal and linked activity support them.
- Native dialogs protect unsaved membership and correction-response edits on
  navigation, with refresh/close protection. Pending mutations prevent duplicate
  requests; validation and server errors retain edits. Create/save/endorse use
  JSON feedback while preserving native server callers and existing role rules.
- TypeScript, Vite build, whitespace checks, nine focused workflow regressions,
  isolated Chromium workflow replay, and the existing Submissions browser replay
  pass. Artifacts: tmp/masterlists-refined-visual; scripts:
  tmp/check_masterlists_refined.py and tmp/check_masterlists_live.py. Browser
  coverage includes draft creation, saved/edited membership, errors, native
  confirmation/Escape, unsaved refresh, returned/revised responses, endorsement,
  confirmed activity links, empty cycle/no eligible proposals, and 1440/1100px
  overflow. Live verification is read-only for workflow records.
- CodeGraph, Frontend Design, Headroom scope, Modern Web Guidance dialog search
  and guidance, and Web Interface Guidelines applied. Reviewed semantics, labels,
  focus, keyboard use, errors, frozen/empty states, and contained table overflow.
  Antislop/Ponytail remain off per the user's instruction. No schema changes.
- Local preview environment was preserved from the existing Flask process:
  instance/seed-2026.db (the currently running environment, not the older
  rehearsal database). Both local ports are reloaded. All changes remain local,
  uncommitted, and unpublished; preserve the other existing worktree changes.

## Coordinator Activities states and corrections, 5 December 2026

- Applied the six Activities references in the existing Coordinator workspace:
  four queues, cycle/schedule/category filtering, reference/unit search, selected
  row, task destinations, compact detail, and distinct empty states. Reuses the
  existing participant roster, attendance window, evidence decisions/uploads,
  publication prerequisites, and report links. No participant approval workflow
  was invented; registration status now remains visible beside its date.
- Added shared API readiness metadata using the same end-time, publication,
  attendance-gap, and evidence-gap checks as campus reporting. Missing end times
  cannot become ready; zero present with recorded outcomes is valid. Cancelled
  delivery views are read-only and reporting is not applicable. Reporting links
  identify actual report versions. Preparation choices are cycle-scoped and
  resume the exact proposal draft or saved unpublished activity.
- URL state retains queues/search/filters/record/detail; Back restores history.
  A native dialog protects edits on record/tab/navigation changes, with a native
  refresh/close warning. Failed uploads retain the selected file. Uploads now
  have explicit save controls, validation, and error feedback. Attendance saves
  return JSON for the React form and preserve the current URL while reloading;
  the existing ongoing-only write rule remains enforced on the server.
- TypeScript, Vite build, whitespace checks, 27 focused regressions, and a final
  four-test readiness/API run pass (28 distinct tests across the two runs).
  Isolated Chromium replay passes all six states, upload failure and success,
  unsaved dialog/Escape/refresh, attendance save, scoped navigation/Back, and
  1440/1100px overflow. Artifacts: tmp/activities-refined-visual; replay script:
  tmp/check_activities_refined.py. The live preview was checked without changing
  activity records; both local previews use the preserved rehearsal environment.
- CodeGraph, Frontend Design, Headroom scope, Modern Web Guidance, and Web
  Interface Guidelines applied. Antislop/Ponytail remain off per user instruction.
  Changes remain local, uncommitted, and unpublished; preserve other edits.

## Coordinator Submissions UI, 5 December 2026

- Implemented the seven approved Stitch review states in the existing proposal
  workspace, retaining the PSU sidebar and private PDF.js viewer. Separate state
  filters, selected-row styling, a document/review split, collapsed alternative
  decisions, saved feedback, and explicit read-only stages use actual API data.
- Previous/Next, Review next, Back to list, and newer-revision links preserve
  the active queue. Save findings keeps the current review available. Returned
  revisions retain API-authorized actions; accepted revisions retain findings
  editing. Endorsed/confirmed/superseded revisions expose permitted steps only.
- Unsaved review edits are guarded on links, browser Back, refresh, and close.
  Native dialog supplies focus containment, Escape, and Keep editing. Correction
  deadlines use the current UTC date (matching backend validation) and cycle
  bounds. Unit verification is distinct from document findings. The API now
  supplies stored proponent/email/planning alignment for the information panel.
- TypeScript, Vite build, and diff whitespace checks pass. Isolated Chromium
  replay covers scoped navigation, modal focus/Escape, refresh protection,
  findings/accept/return, date constraints, read-only stages, and 1440/1100px
  contained overflow. Screenshots/scripts are under tmp/submissions-visual and
  tmp/check_submissions_ui.py. Live 2026 queue is empty; no rehearsal data seeded
  or changed. Both preview servers were reloaded with the existing environment.
- Broader proposal/workspace regressions: 22 passed, 9 failed. Failures are
  older HTML/template-text assertions against routes already redirected to
  React workspaces (and the previous Home heading), outside this change.
- Headroom scope checked; CodeGraph, Frontend Design, Modern Web Guidance, and
  Web Interface Guidelines used. Antislop and Ponytail remain disabled by user
  instruction. All changes remain local and uncommitted/unpublished.

## Coordinator annual Calls UI, 5 December 2026

- Implemented the approved ready/open Calls reference in the existing React
  CoordinatorCallBoard. Includes saved-state workflow cue, labeled proposal
  counts, one Review submissions action, disabled unavailable state, and inline
  save validation/status. No backend call-opening policy changed.
- Opening/closing timestamps are treated as UTC from the call API and formatted
  in Asia/Manila. Optional reset days stay blank after save; the existing backend
  preserves the deadline for blank values and calculates resets from save time.
- Copy link uses the absolute public URL, native commands with a click fallback,
  visible success/failure feedback, and selectable manual-copy fallback.
- TypeScript and React build pass. Isolated browser replay covers opening,
  preserved/reset deadlines, saved commitment, unchanged zero submission count,
  clipboard success/failure, unavailable state, and 1440/1100px contained layout.
  Live port 5001 renders the rebuilt Calls page without modifying rehearsal
  settings. Its current 2026 data has no released call, so setup is disabled.
- Modern Web Guidance and Web Interface Guidelines applied. Antislop remains
  disabled by user instruction. Changes remain uncommitted/unpublished.

## Coordinator and Director Home refinements, 4 December 2026

- Applied approved desktop references to role-specific Home templates, with live
  next actions, scoped metrics, explicit reporting periods, and retained PSU shell.
  Director campus summaries use native disclosures with actual figures and links.
  Private campus drafts are excluded from Director cards and action records.
- Director queue follows campus endorsement, consolidation, onward submission,
  and receipt state. Annual call/masterlist tasks are labeled as annual. Coverage
  counts campuses rather than report versions and uses the selected campus scope.
- Five focused Home regressions pass. Isolated headless browser checks pass at
  1440/1100px, including keyboard disclosure, filter submission and destinations.
  External fonts were blocked in the isolated visual capture; authenticated live
  port 5001 render was then checked with fonts/icons loaded. Modern Web Guidance and Web Interface
  Guidelines applied; antislop disabled by explicit session instruction.
- Local servers on 5000/5001 reloaded with their preserved rehearsal environment.
  Changes remain uncommitted/unpublished. No seed/reset/migration was run.

## Three-path browser verification completed, 4 December 2026

- Python Playwright headless Chromium works. All three requested paths passed:
  Director return -> accepted replacement -> correction response -> re-endorse;
  participant/attendance five-row pagination, reload and combined filters; and
  confirmed proposal progress. The correction replay used an isolated SQLite
  copy; existing demo data was unchanged. Details and limits are in
  `docs/qa/DEMO_REHEARSAL_2026-12-04.md`.
- Fixed two issues discovered by the browser: React omitted roster filter
  parameters from API requests, and Coordinator masterlist detail did not
  recognize Confirmed status, showing stale readiness/timeline/action labels.
- Ten focused regression cases pass; TypeScript/build/diff checks pass. No
  browser page errors in the replay. Local demo remains on port 5001; rebuilt
  frontend assets load on refresh. Changes remain uncommitted/unpublished.
- Next: commit/push local follow-ups when requested, then policy disclosure.

## Proposal progress P1 completed locally, 4 December 2026

- Proposal progress now reads the latest masterlist containing the exact proposal
  ID/version in the same campus and call. Endorsed and confirmed steps include
  recorded dates; returned/revised drafts show correction and re-endorsement.
  A raw proposal status alone cannot fabricate completion. Director DTOs exclude
  draft/returned membership, and other campuses cannot access the proposal.
- Campus review distinguishes pending, blocked and completed states. The ordered
  timeline retains visible state text, native list semantics and aria-current.
  Existing PSU typography, spacing and colors are reused.
- Five focused regression cases pass. TypeScript, React build and diff checks
  pass. Modern Web Guidance accessibility and current Web Interface Guidelines
  applied; no fresh visual browser check is available. Changes remain local.
- Next: verify/publish local follow-ups, then policy disclosure per audit ledger.

## F16 legacy roster context completed locally, 4 December 2026

- Legacy internal attendance and activity-registration GET links now map scoped
  search/attendance/registration filters, external roster choice and page ordinal
  to the current workspace. Unsupported query keys cannot override event/campus.
  Legacy page 2 becomes workspace detail page 2 with five rows; original row
  offsets/order from 15/25-row legacy pages are not claimed to be identical.
- Added visible registration filter and clear-filter handling. Roster API clamps
  out-of-range pages, including empty results, rather than returning 404. Private
  named-roster filters remain Coordinator-only; ownership checks precede redirect.
- Two focused route/API tests pass for translated filters, seven names across
  pages, empty results, invalid values and cross-campus denial. TypeScript, build
  and diff checks pass. Modern Web Guidance forms workflow and current Web
  Interface Guidelines applied; no new browser verification is available.
- Audit ledger now records 12 fixed and 4 policy-resolved original findings;
  membership and F16 follow-ups remain local/uncommitted. Next code fix is the
  hardcoded Upcoming proposal progress indicators.

## Audit checklist reconciliation, 4 December 2026

- Added a current remediation ledger above the original evidence in
  docs/qa/FLOWCHART_AUDIT_2026-12-03.md: 11 fixed, 4 resolved by explicit user
  policy, and F16 partly open. Preserved the original dated findings/test counts.
- F16 remains open for legacy roster redirects that drop search/filter/page
  context, despite working filters in the current workspace. Next code fix is
  redirect context, then the rehearsal finding of hardcoded Upcoming proposal
  progress. Policy disclosure and browser verification/publication of local
  membership changes remain follow-ups. No new business rule was introduced.
- Clarified that the 3 expected failures cover retired cancellation-request
  paths, not 3 active demo defects. This documentation-only reconciliation ran
  no new tests and did not publish the local membership changes.

## Revised masterlist membership, 4 December 2026

- Selected draft membership options now include carried endorsed revisions as
  well as the latest accepted revisions from that call. Global creation choices
  remain accepted-only. Superseded carried revisions stay visible with replacement
  guidance and cannot be selected; endorsement UI asks to save corrected membership.
- Membership POST permits endorsed revisions only when already in that draft,
  rejects invalid mixed selections atomically, and still requires global newest
  revisions and at least one member. Original version membership and Director
  return notes remain intact; correction response remains required on re-endorsement.
- Three focused membership/correction/stale-revision tests passed; the new full
  retain/replace regression passed again after selected-option scoping. TypeScript,
  React build and whitespace checks pass. Modern Web Guidance native checkbox
  workflow and current Web Interface Guidelines reviewed. Browser access remains
  unavailable, so this change has no new browser visual verification.
- Local SQLite rehearsal server on 5001 restarted with the change. This follow-up
  remains uncommitted; previous release 13786c6 is on both remotes.

## Demo flow fixes and release checks, 4 December 2026

- Completed the local two-campus rehearsal through Director consolidation,
  recorded onward submission and receipt. References are explicitly REHEARSAL;
  private copied SQLite database, generated evidence and replay scripts remain
  under ignored instance storage. See docs/qa/DEMO_REHEARSAL_2026-12-04.md for
  exact coverage, synthetic schedule limits, records and verification.
- Fixed review submit target selection and Director return redirect. Revised
  masterlist endorsement requires a 3–2,000 character Coordinator response;
  workflow history retains actor/version/reason and the Director sees it.
- PDF.js now renders private PDFs locally in proposal/approval/activity previews
  and full-width viewer. Bundled worker, page controls, extracted page text and
  download fallback; shared Vite CSS imports resolve for each entry.
- Completed prior audit fixes: confirmed-proposal publication gate, globally
  current revision membership, report readiness/results validation, terminal
  report or reasoned N/A, correct frozen endorsement metadata, unknown beneficiary
  totals, derived participation history, roster filters and workflow notifications.
- TypeScript and React build pass after removing unused legacy layouts and
  correcting DTO declarations. Affected regression failures were resolved across
  focused reruns; 3 existing expected failures remain. Added a durable correction
  response audit/validation regression. Browser access became unavailable before
  final receipt re-observation; saved submission/receipt verified in SQLite.
- Publication authorized to New-Flow on origin and thesis; both were verified
  at 720188d before this release. Scratch flowchart extraction remains untracked.

## Flowchart audit and publication scope, 3 December 2026

- Checked every role/branch in all four pages of Flowchart New.pdf. Full matrix,
  prioritized findings, policy differences and evidence are in
  docs/qa/FLOWCHART_AUDIT_2026-12-03.md. Audit itself changed no application code
  or rehearsal records. Earlier feature changes listed below remain the completed
  implementation being committed; the newly discovered audit findings are open.
- Core regression: 87 passed/24 failed. Volunteer regression: 57 passed/7 failed/
  3 expected failures. Combined 144 passed/31 failed/3 expected failures. Many
  failures are old redirect/copy/destination assertions, but triage uncovered
  real external-attendance form, clearing-state and roster-search regressions.
- Three isolated audit probes confirm missing-required-document endorsement,
  stale frozen endorsement metadata, missing beneficiary-to-zero conversion,
  photo-only quarterly eligibility, and external attendance's missing operation
  fields. Independent proposal probes confirm stale-revision endorsement and
  acceptance with negative findings. See report for exact scope and limitations.
- User authorized committing/pushing completed fixes and audit documentation.
  Both origin/New-Flow and thesis/New-Flow were verified at a6b7de0 before this
  publication. Main branches are unrelated targets and are not being modified.
- Other laptop: setup-windows.cmd remains portable and rebuilds ignored React
  assets. It always backs up/reseeds the local database. For subsequent runs with
  existing data use PowerShell -File scripts/setup_windows.ps1 without -Reset.
  README now includes CMD pull/setup instructions. Setup was inspected, not run
  against this laptop's database. Local private uploads/database are not in Git.


## Campus reports below list and activity inclusion, 3 December 2026

- Coordinator and Director reports keep their board above the selected report.
  Summary matches prototype hierarchy: compact version header, progress line,
  four metric cards, readiness, version identity and endorsement record. Activities
  & evidence uses native activity disclosures with reference/category, separate
  exclusions, MOV index, and a collapsed draft editor for existing forms/results.
- Same-screen opening/tab navigation preserves scroll. Report selection is now
  authorized separately from the board's period filter: a Q3 or historical report
  can open below a Q4 list without changing that list's year/quarter scope. Campus
  and Director privacy restrictions remain enforced server-side.
- Included counts exclude explicitly excluded activities. Activity evidence
  completeness is saved for new frozen versions; old snapshots without it show
  Not recorded rather than inferring Complete from endorsement. Report-level form
  readiness remains distinct from activity evidence and authenticity/impact.
- Quarterly creation already automatically includes ended published campus
  activities in the quarter with complete attendance/evidence. Added Coordinator
  draft-only include-activities endpoint and an Include ready activities chooser
  in Activities & evidence for later-completed records. It revalidates eligibility,
  rejects other-campus/unready records, prevents duplicate items, preserves results
  and exclusions, and copies current activity evidence decisions into report items.
  Annual/project source-selection workflows remain intact; endorsed reports lock.
- Verified React build, diff check, focused inclusion/campus-permission tests and
  workspace regression (2 final tests passed). Inclusion tests cover repeated
  additions, excluded-count accuracy, current document version, preserving results
  and exclusions, and endorsed-version refusal. Existing TypeScript unused-id
  error remains; no new report errors reported.
- Browser checked list retention, scroll while opening and switching tabs, Q3
  detail under Q4 list, keyboard disclosure and 390px contained overflow. Final
  screenshots in .qa-overhaul-temp/report-inline. Modern Web Guidance accordion,
  antislop after-draft preference and current Web Interface Guidelines applied.
- Local preview wrapper PID 13216 uses the existing rehearsal DB/uploads on 5000.
  No preview records were added by these UI checks. Changes uncommitted/unpushed.


## Shared inline-detail navigation, 3 December 2026

- Added ui/shared/useInlineNavigation.ts for record/detail changes in Annual
  Proposals (including masterlists), Reports/consolidation, Calendar day details,
  and Staff partner/AOP details. Activities retains its equivalent existing router.
- Ordinary same-screen record/tab links update browser history and reload only
  authorized API data; existing content stays mounted. Saved scroll is restored
  when new data arrives, and restoration is cancelled when the user scrolls or
  interacts during loading. Different screens, scopes, downloads and modified
  clicks retain normal navigation. Default campus/year/view aliases are accepted
  only when equivalent to the already loaded scope.
- Call/masterlist API links now point directly to their annual workspace record,
  avoiding an intermediate server redirect. Reports observes consolidation ID
  changes and retains the workspace while loading. Staff API fetches observe
  query changes. Calendar day selection preserves the viewport for in-place clicks;
  its existing initial hash behavior remains available on direct entry.
- Inline navigation warns before leaving a POST form changed during the session.
  Cancelling preserves the current form. Existing permissions and ActionForm
  mutation behavior remain in use; this is a read-navigation change.
- Production React build passed. Two focused workspace permission/regression tests
  passed. Browser verified no reload and stable scroll for Director masterlist,
  consolidation (including annex tab), calendar day, Coordinator submission,
  masterlist, partner and AOP selections; Back navigation remained functional.
  Unsaved-selection cancellation passed. Existing repository TypeScript errors
  remain; none reported in the new hook. Web Interface Guidelines audit applied.
- Modern Web Guidance reviewed for scroll navigation; existing history/scroll APIs
  suffice, with no new dependency or experimental CSS requirement. Headroom scope
  checked; no application LLM context compression is relevant here.
- Local preview wrapper PID 18520 on port 5000 uses the existing panel rehearsal
  database and uploads. Changes remain uncommitted/unpushed.


## Activity inline navigation scroll, 3 December 2026

- Activity boards stay mounted during subsequent API requests instead of being
  replaced by a short loading message, preventing page-height collapse and
  browser scroll clamping. Initial load still shows its loading state; existing
  aria-busy signals subsequent loading. Search and page state remain mounted.
- Director/Coordinator action links now bubble to the existing workspace link
  router. Row click handlers ignore nested controls, preventing duplicate
  navigation while preserving ordinary links and modified/new-tab clicks.
- React build and diff checks passed. Browser checks for both staff roles
  verified unchanged scroll during a delayed request, after opening the record,
  and when switching Participants tabs, with no full document reload.
- Modern Web Guidance reviewed: initial scroll targeting is distinct from
  preserving an existing viewport; no new CSS scroll API or polyfill is needed.
  Changed interaction reviewed against current Web Interface Guidelines.
- Scope: ui/activities/main.tsx only. Changes remain local and uncommitted.


## Compact consolidation selection, 3 December 2026

- Consolidation source selection and saved version lists now show at most five
  records per page, with separate Previous/Next controls and range/page labels.
  Page numbers use source_page/saved_page URL parameters, clamped to valid pages.
- Source checkboxes persist across page changes. Hidden report_id fields submit
  all selected reports, including off-page selections; the selected count makes
  this explicit. Period changes reload the appropriate default source selection.
- Reduced heading, row and section spacing while preserving 44px checkbox and
  pagination targets, semantic headers, visible focus and responsive overflow.
- React build and diff checks passed. Browser verified five-row pages, checked
  and unchecked states across pages, off-page form IDs, keyboard activation,
  no console errors and no document overflow at 390px. Modern Web Guidance
  accessibility and current Web Interface Guidelines informed the UI review.
- Changes remain local; no backend or metric changes for this follow-up.


## Director consolidation and printable brief, 3 December 2026

- Saved Director packages now use the prototype structure: progress timeline,
  snapshot filters, Summary & Brief, Receipt Evidence, Detailed Annex and Source
  Versions. Campus/category filters narrow the visible activities; exports and
  printable brief retain the complete saved package. Period changes go through
  source selection. Demographic, SDG and annual target figures are not invented
  for older snapshots that do not store them.
- Existing saved figures supply all KPIs. Source version names resolve to their
  exact endorsed/submitted/superseded report. Campuses outside the selection are
  labelled excluded from this package, not presumed unendorsed. Coverage uses
  the current campus directory and explicitly says so.
- Package submission and receipt are now separately persisted in the existing
  ConsolidatedReport.frozen JSON, without a database migration. Director-only
  workflow enforces endorsement before submission, then receipt. It validates
  references/dates, prevents duplicate submission/receipt and records tracking.
  Optional PDF/DOCX receipt evidence uses signed protected document links.
- Receipt verification is a recorded human review (reviewer ID/date), after
  confirming that its private file exists. It does not claim automatic document
  authentication. Correction reason and evidence replacement are supported;
  replacement clears the previous review. Existing campus-report workflows remain.
- Information pills use native details/summary. Existing ActionForm supplies
  saving, inline errors and unsaved-input protection. Printable brief uses native
  window.print with A4 page breaks, repeated table headers and the PSU identity.
  The existing server PDF/Excel exports remain separate export formats.
- Verified production React build; no new TypeScript errors in the new component.
  Existing repository TypeScript errors remain (including unused id in reports).
  New workflow/receipt privacy test passed. Full focused report file: 12 passed,
  2 older failures (public proposal copy expectation; consolidation GET expects
  200 while the existing route redirects with 302). No unrelated fixes applied.
- Browser: all four tabs, 390px overflow, console and native print path checked.
  Rendered and visually inspected all 3 A4 pages for Q4 package CR-2026-0004 v1
  (18 activities, 9 sources). Larger packages paginate naturally. Sample:
  output/pdf/director-executive-brief.pdf. Physical printer not tested.
- Skills: Headroom (scope checked; no LLM context integration added), Modern Web
  Guidance responsive tables, frontend-design, antislop core/UI/human/mobile,
  ponytail project workflow, PDF and current Web Interface Guidelines audit.
  Antislop applied after draft per the user's prior choice. No new dependencies.
- Local rehearsal server restarted on port 5000, wrapper PID 8484, using the
  existing panel-rehearsal database/uploads. Changes are uncommitted/unpushed.
  Main files: ui/reports/ConsolidationPackage.tsx, consolidation.css, main.tsx;
  app/routes/api_v1_reports.py, hub_reports.py; hub_documents.py; tests.


## Analytics metric guidance, 3 December 2026

- Added a native “How to read these metrics” disclosure to Overview,
  Comparisons, Needs Attention and Executive Brief, with visible active scope.
- Copy follows existing calculations: proposal stages/processing use annual
  scope; category applies to live activities; endorsed results and annual
  commitments retain their own bases. Presence, reported volunteers and
  beneficiary encounters remain distinct. Missing values are not called zero.
- Existing API, formulas, filters and source links are retained. Modern Web
  Guidance informed the native details/summary interaction; the UI code was
  reviewed against current Web Interface Guidelines and the existing PSU style.
- React build and diff whitespace checks passed. No browser or screen-reader
  verification was performed for this change. Changes remain local.

## Current Handoff: Activity Document Verification, 3 December 2026

- The activity Documents preview drawer now has **Open in Full** and
  **Verify Document** actions. Verification checks that the selected file still
  exists and remains the current upload for that activity/form, then records
  reviewer ID and timestamp in the existing `ActivityEvidenceDecision.document`
  JSON. The activity API exposes that state; the MOV row changes from Uploaded
  to Verified. This is an internal review record, not cryptographic or external
  proof of authenticity.
- The drawer keeps the existing native modal behavior and PDF preview. Verified
  files retain the review date and no longer show a repeat Verify action.
- Focused verification test passes; React production build and
  `git diff --check` pass. Browser check confirmed the drawer actions and
  uploaded PDF preview.
- Commit `70f844f` (`Add document verification to preview drawer`) was pushed to
  `New-Flow` on both `origin` and `thesis`.
- Other pre-existing working-tree changes remain uncommitted. Do not overwrite
  or include them without an explicit request.

## Current Handoff: Compact legacy screens, 30 November 2026

### UI architecture

- The **prototype SPA is no longer the UI**. `COMPACT_UI_ENABLED` defaults to
  `false`, so the legacy Flask routes render the screens and keep all server-side
  flow, forms, redirects, CSRF, authorization and database writes authoritative.
- The old compact prototype remains only as a design reference (and an offline
  fixture build under `Stitch Design\prototype` at commit `a916c2a`). It is not
  served to users.
- Compact styling is applied per screen through scoped stylesheets in
  `static/styles/` (`compact-home.css`, `compact-auth.css`,
  `compact-attention.css`, `compact-public.css`, `compact-volunteer.css`) and
  rebuilt React bundles in `static/build/`.

### Screen status

- **Structural 1:1 clones on legacy routes:** Home (`/workspaces/home`),
  Proposals (`/workspaces/annual`), Activities (`/workspaces/activities`),
  Reports (`/workspaces/reports`), Analytics (`/workspaces/reports?tab=analytics`),
  Calendar (`/workspaces/calendar`), Needs Attention (`/workspace/follow-up`),
  Partners (`/workspace/partners`).
- **Compact styling applied:** public landing, Opportunities, Volunteer Dashboard,
  Registration History, Volunteer Profile, and the auth companion pages.
- **Annual call:** the real `Save annual call` form is now inline on the Proposals
  board and posts to `/hub/calls/<id>/edit`; the previous disclosure wrapper and
  the AOP shortcut were removed.
- **AOP Goals** was removed from the sidebar, breadcrumb context, Home shortcut
  and dashboard card. The underlying Flask routes and goal records remain
  intact; no data was deleted.
- Sign-in was returned to the original legacy template at the user's request;
  it still posts to `/auth/login` with CSRF.

### Verification

- Full HTTP regression sweep for Director, Coordinator, Volunteer and public
  routes: **0 failures**, all responses HTTP 200.
- Link crawl through 121 pages per staff role and 81 public pages: **0 broken
  links**, all followed URLs HTTP < 400.
- Browser sweep of the cloned staff screens and public Opportunities:
  **zero console errors**.
- Flow crawl found Director Home tracking links pointing at the Coordinator-only
  `/hub/proposals?call_id=...`; `hub_tracking.feed()` now sends Director/Admin to
  `/workspaces/annual?tab=submissions&call_id=...` instead. All 43 wire checks
  pass after the fix.
- "Open consolidation" previously linked to the POST-only `/hub/reports/consolidate`
  (HTTP 405 on click). The reports DTO and the Proposals board now point to the
  GET screen `/workspaces/reports?tab=consolidation&year=...&quarter=...`.
- Prototype-only labels such as "Synthetic demonstration data" were removed from
  all cloned screens; the remaining scope/role eyebrow text is retained.
- The Coordinator Activities screen was cloned separately from the Director
  read-only board: Prepare activity, List/Calendar, schedule/category filters,
  activity table with real attendance/evidence counts from `api_v1_activities`,
  and the in-place detail placeholder. `api_v1_activities` now supplies a
  per-row `summary` (registered, present, evidence files, real readiness gaps,
  stage, next action). "Complete evidence" opens `detail=documents`.
- The Complete Evidence screen was cloned from the compact prototype into the
  legacy `detail=documents` view: header with real reference/status/title/meta,
  five-step lifecycle progress, MOV checklist, document preview, attendance /
  participants / details tabs, structured results, and a report-readiness panel.
  It is driven entirely by real `hub_reports` gaps, milestones, decisions,
  registrations, and report items; uploads and announcements post to the real
  Flask endpoints. No verification is faked — applicability and approval stay
  in the quarterly report workflow.
- The Coordinator Reports screen was cloned separately from the Director board:
  Reports & analytics header with a real "Create campus report" form, Reports /
  Analytics tabs, Year/Period filters and deadline badge, four metric cards,
  selected-period / prior-quarterly / annual report tables, and a superseded
  history disclosure. `api_v1_reports` now supplies campus name, per-report
  coverage counts, a full campus directory, superseded history, and AOP-based
  annual progress; all figures come from real report and goal records.
- The Analytics Overview screen was aligned with the compact prototype: inline
  Overview / Comparisons / Needs attention segmented control with auto-applying
  filters, real proposal processing time and approval counts, verified attendance,
  evidence completeness, delivery/category charts, campus source records, and
  Live operational signals / Data coverage cards. `workspace_analytics` now
  supplies an `overview` block and the coordinator's campus name; proposals with
  undated calls and ended-activity windows are handled explicitly.
- The Calendar screen was aligned with the compact prototype: Sunday-first week
  grid with first-word activity chips, status select with Published / Cancelled /
  Unpublished draft options, badge-styled statuses, and an Unpublished Drafts
  section driven by real saved `activity:new` drafts (reference, title, proposed
  date, unit and resume link). `api_v1_calendar` now supplies `drafts` and a
  Sunday-first week layout without changing the shared legacy calendar context.
- The Report version detail screen was cloned, completing the partially cloned
  Reports flow: reference/status header, five-step workflow timeline, and
  Summary / Activities & evidence / History tabs. Metrics, readiness checklist,
  included and excluded activities, MOV index, version identity, endorsement
  record and history all come from the real selected-report DTO; real Flask POST
  forms are retained for form decisions, results, exclusions, endorsement,
  OVPREI submission/receipt and revision. `rtab` selects the detail tab.
- The Administrator workspace was cloned from the reference screen onto
  `/admin_dash` for Director and Admin roles: scope banner, User Accounts /
  Skills & Categories / System Settings tabs, active/deactivated/activity-log
  views, real account directory with working add/import/export/deactivate/
  reactivate/delete links, catalogue skills and categories with archive forms,
  and operational settings / college affiliation forms. A new
  `api_v1_admin` endpoint supplies real users, audit records, catalogue items,
  affiliations and settings; all writes still post to the Flask routes. The
  Director sidebar item now points directly to `/admin_dash` and is labelled
  Administrator (matching the reference), instead of opening the old Management
  directory first. "View Record" now opens an in-page USER RECORD drawer instead
  of the legacy `/admin/users/<id>` page: real account fields, reactivation and
  protection notes, and real Edit/Reset/Deactivate/Reactivate/Delete actions with
  the 30-day deletion rule enforced by the DTO and Flask routes. "Add User" now
  opens a CREATE ACCOUNT drawer that loads the real `/admin/users/create` form
  (name, email, PSU ID, password, role, campus, volunteer category, affiliation)
  and posts to that Flask route; no account is simulated client-side.
- The Saved Drafts register was cloned onto `/workspace/drafts`: saved-state
  notice, All Drafts / Proposals / Activities / Reports tabs, and a draft table
  with real type, title/reference, campus, last saved, completion blockers,
  informational exclusions and working Resume links. A new `api_v1_drafts`
  endpoint reads the signed-in user's `FormDraft` rows plus draft
  `DepartmentProposal` and `HubReport` records; campus-private drafts stay
  hidden from the Director.
- The Activity record detail screen was cloned for both roles: back link,
  reference/status badge, title and campus/unit/schedule meta, five-step
  lifecycle, and Details / Participants / Attendance / Documents / Results tabs.
  Details shows real record fields, metrics and Do Now; Participants/Attendance
  use the real roster and Flask attendance form; Documents reuses the cloned
  evidence screen; Results lists real report versions. `api_v1_activities` now
  supplies a per-selected summary (registered, present, evidence files, gaps).
  The Participants tab exposes the real "Add external participants" form
  (agency, group, typed roster or UTF-8 CSV, optional mark-present), and the
  Attendance tab now has PSU / External roster sub-tabs for presence recording.
  Calendar draft rows carry a `can_resume` flag: Coordinators get the real
  Resume draft link; Directors see "Not available to Director" instead of a
  link to the coordinator-only route that returned HTTP 403.
- The Coordinator's campus-call screen was also cloned (not just the Director's
  university-call screen): campus call state, commitment, submission counts,
  stage summary, real submission-date/commitment forms posting to
  `/hub/calls/<id>/open` and `/hub/calls/<id>/commitment`, and the account-free
  public submission link. `api_v1_proposals` now supplies `submission_summary`
  for those metrics.
- Cloned screens render with real DTO/data values; where the legacy database has
  no value the UI shows `Not recorded` or an explicit empty state rather than
  invented fixture numbers.

### Throwaway database

- `C:\Users\arlro\AppData\Local\Temp\opencode\psu_local_hub.db` is the active local DB.
- One test partner agency (`LGU Lingayen`, agreement `MOA-2026-04`) was inserted
  so the cloned Partners table could be verified. It is intentionally **kept as
  demo data** in this throwaway database; it is not production data.

### Backups

- Full legacy repo/DB backup:
  `C:\Users\arlro\AppData\Local\Temp\opencode\legacy-system-backup-20261129-225955`
- Prototype backup (wired Sup 3 UI):
  `C:\Users\arlro\AppData\Local\Temp\opencode\prototype-backup-20261129-223740`

### Documentation updated

- `README.md`: compact UI status and links to architecture/flow docs.
- `docs/SYSTEM_DOCUMENTATION.md`: UI presentation layer section.
- `docs/IMPLEMENTED_SYSTEM_FLOWCHART.md`: UI and Director tracking-link notes;
  remaining analytics clones clarified.

### Handoff rules

- No commit, push or deploy was authorized. All changes remain in the working tree.
- Do not reset/checkout away local changes; preserve the working tree.
- Demo accounts: `coordinator@psu.edu`, `director@psu.edu`, `student@psu.edu`,
  each with password `password`.

## Current Handoff: Calendar and Analytics, 28 November 2026

- Calendar now opens in React from the staff sidebar and Activities. It uses
  the existing campus and university calendar queries. Month, day, category
  and campus are in the URL. Activity links return to the selected date, and
  keyboard activation focuses the selected-day heading. Original calendar
  routes and the `legacy=1` fallback remain available.
- Reports Analytics now opens in React with Overview, Comparisons, and Needs
  Attention views. Live activity results, approved report versions, and annual
  targets have their own sections. Year, quarter, campus, and the live activity
  category are URL filters. Source links carry the reporting period and scope.
  Analytics preserves the selected year when looking up the Extension Agenda and
  annual commitments. Overlapping endorsed activity figures are counted once
  when the saved versions support a breakdown.
- TypeScript and the six-entry Vite build passed. The workspace/analytics
  regression suite passed 29 tests, followed by two focused final route checks.
  Browser checks passed for Coordinator and Director at 1440, 1024 and 375px,
  including month navigation, selected-day keyboard focus, source links,
  filters and Back. The isolated demo preview is refreshed on port 5087.
- Proposal, activity, and report editing still use their Flask forms. Retain
  the old views and actions during migration. University consolidation
  submission and receipt are still open product work.

## Current Handoff: Selected records and report versions, 28 November 2026

- React Proposals opens an exact revision with its saved workflow state and
  signed PDF links. Legacy calls and submissions with no explicit cycle year use
  their recorded dates for the list. Existing selected-record URLs still open
  their Flask views. Activities shows the saved stage and derives reporting
  readiness from attendance and evidence checks. Calendar remains reachable from
  Activities. Reports shows the selected version, recorded submission and receipt,
  and exact-version export links. Report drafts stay campus-private even when a
  Director adds a campus filter.
- Consolidation now saves the selected current campus versions before the Director
  endorses them. PDF and Excel use the same saved dataset, including deduplicated
  activities, categories, campus counts, evidence and exclusions. Report totals
  without a supported breakdown are left unrecorded when sources overlap.
  Existing saved exports are retained. The consolidation endorsement route only
  changes its status and endorsement timestamp.
- Hub reference allocation takes a transaction lock per record model using the
  existing system settings table. MySQL uses a locking read to avoid a stale
  transaction snapshot. SQLite concurrency passed in a test using two connections.
  Re-saving an activity category keeps its existing row.
- Local preview uses the cloned demo SQLite at port 5087. Release work still
  includes the full React migration of calendar, forms, detailed analytics and
  remaining review actions. The established Flask views are active for those
  workflows. University consolidation submission and receipt are still open
  product work. MySQL concurrency, the production image, and the full suite were
  not tested in this pass.

## Current Handoff: React UI modernization checkpoint, 28 November 2026

### Goal and local status

The user approved the phased React + TypeScript modernization plan. Work remains on
`codex/ui-workflow-overhaul` in the original local workspace. Nothing was committed,
pushed, deployed, or written to an operational database. Existing tracked and
untracked changes were preserved. Flask, SQLAlchemy models/services, role checks,
drafts, uploads, and mutations remain authoritative.

### Delivered checkpoint

- Same-origin Vite build entries now include Overview, Proposals, Activities, and
  Reports. Flask serves a legacy fallback when a built entry is unavailable; the
  workspace routes also accept `legacy=1`.
- Overview remains a read-only dashboard backed by its existing analytics and
  queue services. Proposals has read-only Calls, Submissions, and Masterlist lists;
  detail and approval actions stay on existing Flask pages.
- Activities has a role-scoped read-only event list and selected-record summary.
  Existing `details`, `participants`, `documents`, and `results` deep links keep
  opening their Flask pages. React links carry `view=react` so selections survive.
- Reports has a read-only, period-filtered version list, explicit unconfigured
  deadline state, and Director consolidation list. Preparation, endorsement,
  export, OVPREI submission, and receipt remain distinct Flask actions.
- Coordinator campus scope is account-derived. Director proposal/report drafts
  and Director/Admin non-published activity content are filtered from the new APIs.
  Binary paths and participant rosters are not returned by these list endpoints.
- Calendar, Needs Attention, Saved Drafts, AOP tools, recognition, notifications,
  announcements, registration, Coordinator Partners, and other legacy functions
  remain on their current Flask routes. Director Partners permissions are unchanged.

### Verification and limits

- `npm run build:all`, `node_modules\\.bin\\tsc --noEmit`, and Python compilation of
  changed Flask routes passed.
- Focused workspace tests passed: 12 tests, including new campus-scope, private
  draft, binary/roster omission, selected legacy URL, and report deadline checks.
- The in-memory Playwright preview passed for Coordinator and Director at 1440px,
  1024px, and 375px, with URL filters/Back, record selection, keyboard operation,
  contained table scrolling, and no browser errors. Screenshots and the script are
  in `tmp/manual-review/`.
- These are incremental React workspaces, not a full replacement of all proposal,
  calendar/activity, report-preparation, or analytics screens. Existing detail and
  action pages still render through Flask. Continue one validated vertical slice at
  a time before retiring any legacy route.
- Of the four older report defects below, quarter-in-reference checking, live
  category persistence, and merging categories from overlapping report versions
  are already implemented and covered by current source/tests. `next_reference()`
  skips all existing sequence values but still has a documented cross-worker
  read-then-insert race; solve that with transaction-safe allocation/retry before
  release, not by relying on a bounded candidate guess.
- The full test suite was not run. Existing baseline limitations remain as dated
  evidence in the older handoff sections. The production Docker image was not built.

### Next work

Continue the approved migration with exact-version proposal detail and review,
then Activities calendar/preparation/delivery views, then report preparation and
review/analytics. Preserve existing form submissions, uploads, external flows,
scope checks, browser history, and selected-record deep links. Add integration
coverage before switching each old entry route. Resolve the remaining reference
allocation race before release. Do not deploy, migrate production, or publish
without separate authorization.

## Current Handoff: Consolidated Design Remake, 28 November 2026

### Goal and status

The current goal is the proposal-driven outreach and volunteer workflow in `C:\Users\arlro\Desktop\Consolidated design.md`, replacing the older flowchart and the earlier Simple Hub plan. The four delivery phases (A correctness/data, B workspace shells, C public layout and accessibility, D verification and release preparation) are implemented locally. The system is NOT committed, pushed, deployed, or migrated against a real database. A dev server is running at `http://127.0.0.1:5000` against the throwaway SQLite at `C:\Users\arlro\AppData\Local\Temp\opencode\psu_local_hub.db`.

### Confirmed decisions and reasons

- Director office is Extension Services Director. Do not treat the Volunteerism Focal Person as interchangeable.
- Planning reference is the Extension Agenda. The document and identifier are not supplied, so the system shows an explicit unconfigured state. "Director issues an approved AOP" is not a manual requirement.
- Implementing units follow Campus to College to Academic Department or Degree Program. College-level proposals need no department. Coordinators verify each submission; uncatalogued units stay unverified and are never auto-created in the catalogue. Existing affiliations are not a complete directory and are not inferred from programs or history.
- Evidence form applicability is decided by the Coordinator per activity with a reason. The five supplied forms remain versioned uploads/templates, not long online questionnaires. Outreach Evaluation is post-activity evaluation, not proposal-approval scoring.
- Reporting uses calendar quarters. Campus endorsement and university submission dates are not supplied, so the UI shows "Reporting deadline not configured".
- The external-agency five-working-day post-activity deadline uses a university calendar file. No file is supplied, so no holiday is invented and an unconfigured state is shown.
- Indicator categories are confirmed: group 69 Outreach (health, nutrition and well-being; lifelong learning; gender equality) and group 82 Volunteerism (environmental protection and conservation; community development; public health). Coordinators may select multiple categories per activity, each code is retained, category totals are shown separately, and each activity is counted once overall. Conducted/Participated remains a separate Coordinator-entered classification from institutional records. This supersedes the earlier deferred-matrix default.
- Approval coverage requires approving authority, identifier, decision date, supporting document and the exact covered revision for every included proposal. One document may cover several proposals. The Director may return a batch for correction and a new revision is created before re-endorsement. "Confirm Institutional Approval" is gated on complete coverage and notifies the Coordinator. This records external authorization only; it does not replace committee, council, Presidential or BOR decisions.
- For a returned proposal, the Coordinator's return note states whether a new PDF is required. Prior revisions and approved/endorsed documents are never overwritten.

### Ruled out or deferred

Approving-office accounts, electronic signatures, full online recreation of the five forms, advanced automated impact scoring, HRIS/REI-IS replacement, invented institutional values, and automated inference of service hours or impact from attendance. The old "In-house review of proposal PDFs" step is not part of the implemented workflow; it only remains in source manual text and superseded Desktop planning files.

### Delivered locally

- Phase A: additive schema and migration `migrations/20261127_consolidated_design.sql` with guarded CLI; annual call fields and target/commitment rules; unit hierarchy and verification; proposal accept/return/reject and findings; strict approval coverage and notifications; activity prefill, clearance and calendar state; accomplishment eligibility; categories 69/82; exclusions, consolidation, separate OVPREI receipt, annual reuse; three analytics views with source links.
- Phase B: four workspace shells (`app/routes/workspaces.py`, `templates/workspaces/*`) wrapping existing `/hub` routes as deep links. Staff navigation leads with Home, Annual Proposals, Activities and Reports & Analytics; Volunteer navigation is unchanged and gets 403 on internal workspaces.
- Phase C: public submission, receipt, status and unavailable states; Saving/Uploading/validation feedback; scroll and filter preservation; responsive verification at 1440, 1024, 768 and 390 px with 44 px targets, visible focus, contrast checks and screenshots.
- Phase D: isolated-DB migration rehearsal and clean baseline for the two known legacy UI suites; full two-campus E2E; release summary in `docs/qa/CONSOLIDATED_PHASE_D_RELEASE.md`.

Key files: `docs/CONSOLIDATED_DESIGN_IMPLEMENTATION_PLAN.md`, `docs/qa/CONSOLIDATED_PHASE_A_*.md`, `CONSOLIDATED_PHASE_B.md`, `CONSOLIDATED_PHASE_C.md`, `CONSOLIDATED_PHASE_D_*.md`, `app/models/simple_hub.py`, `app/routes/workspaces.py`, `app/routes/simple_hub.py`, `app/routes/hub_public.py`, `app/routes/hub_reports.py`, `app/services/hub_*.py`, `templates/workspaces/*`, `templates/public/*`, `migrations/20261126_simple_hub.sql`, `migrations/20261127_consolidated_design.sql`.

### Verification

81 focused tests passed in Phase C; Phase D baseline added 33 passed / 3 xfailed registration tests and 13 passed UI-structure tests. Two-campus E2E (4 tests) passed. Migration rehearsal on an isolated SQLite file reported 53 schema changes, applied cleanly, retained legacy rows, and was idempotent on rerun. Python compile, Jinja parse (178 templates), whitespace and `npm run build` passed. Phase C screenshots are in `C:\Users\arlro\AppData\Local\Temp\opencode\phase_c_shots\`. CodeGraph status reports the index is up to date. The full suite is not green: stray `instance/*/tests/` duplicate module names cause collection errors, and the long full run did not complete within 15 minutes; sampled remaining failures are pre-existing obsolete assertions, not Phase A-D regressions.

### Next step and open items

Fix the four source defects found in Phase D before treating the system as release-ready:

1. `app/services/hub_tracking.py:216-229`: `next_reference()` returns an unchecked candidate after three collisions, so a UNIQUE insert can fail. Check all candidates and retry on `IntegrityError` under a transaction lock.
2. `app/routes/hub_reports.py:132`: the QR suffix is added after the uniqueness check, allowing duplicate `QR-2026-0001-Q4`. Include the suffix in generation and checking.
3. `app/routes/hub_reports.py:405-408`: indicator codes are saved only on the report item; no route calls `hub_categories.set_categories()` (`app/services/hub_categories.py:19`). Persist live categories in the save-item path.
4. `app/services/hub_analytics.py:271-282`: `setdefault()` keeps the first empty category list across overlapping reports and drops codes. Merge or replace when new codes exist.

Institutional values still needed: Extension Agenda document and identifier, verified unit directory, evidence-applicability checklist content, reporting dates and references, university calendar file, and retention/private-link expiry policy. These currently render as explicit unconfigured states.

Production migration, deployment and publishing require separate authorization. Preserve all pre-existing uncommitted work, including follow_up.html, AOP and external-agency changes, and the local demo seed constrained to the approved throwaway SQLite file.

Skills used during this work: antislop core/UI/Human/layoutmobile in during-work mode, ponytail full, frontend-design, web-design-guidelines, browser, caveman. The headroom skill was loaded after the AGENTS.md update but was not applied because no token-compression task was in scope.

## External Participant Entry Clarification, 25 November 2026

Upcoming approved activities missing an end time now show actionable guidance
and an Edit Activity Schedule link in the shared attendance timing notice.
Started/ended attendance locks remain unchanged. Local activity 2's external
page returned HTTP 200 with this action; four focused roster checks passed and
whitespace passed. No data or schedule was changed. Native-link/source audit
retains existing styles and permissions. This small template change is local.
The user confirmed advance external registration. It is now implemented with a
separate registration-window helper, existing named/CSV form and a direct action
on Attendance. Upcoming entries create confirmed registrations without Attendance
rows; early presence is rejected. Ongoing attendance and ended locking remain.
30 distinct focused cases and four Chromium groups passed; build, template parse,
syntax, whitespace, rendered critique and guideline/Antislop gates passed. QA and
limits: `docs/qa/EXTERNAL_ADVANCE_REGISTRATION.md`. Local activity 2's entry links
and registration-only form were verified HTTP 200 after preview reload. No preview
records were changed. Published to both configured remotes after verification. Preserve unrelated
`follow_up.html` changes.

## Director Activities Remake, 25 November 2026

Follow-up: removed the Director's Cancelled schedule tab at the user's request;
the available tabs are Upcoming, Ongoing, Past Activities and All Activities.
This removes the navigation entry without changing historical records or routes.

Director desktop Activities now reuses the Coordinator card layout with campus
selection, scoped tab counts, five-item pagination, SDGs and actual active
finding counts. A Director-only entry endpoint rechecks evidence: active findings
open event-scoped Needs Attention across all dates; otherwise Activity Details.
Existing review closure/change semantics and generated fallback are reused.
Direct details remain accessible from review source links. Coordinator behavior,
permissions, saved drafts, calculations and narrow layout are retained.

30 activity/review regressions and five browser groups passed; six route/card
tests passed again after final cleanup. Build, template parsing, contrast,
whitespace, rendered Design Critique, current Web Design Guidelines audit and
Antislop gate passed. QA and limits: `docs/qa/DIRECTOR_ACTIVITIES_REFERENCE.md`.
Existing port-5000 preview reloaded and Director Activities verified HTTP 200.
Skills continued: UI/UX Pro Max, Frontend Design, Design Critique, Ponytail full,
Antislop core/UI/Human during work, Web Design Guidelines and Webapp Testing.
The user authorized committing and pushing both the remake and Cancelled-tab
removal to both configured `codex/ui-workflow-overhaul` branches. Preserve concurrent unrelated edits,
including the generated queue return-link adjustment in `follow_up.html`.

## Reports Directory Historical Card Removal, 25 November 2026

Removed Historical Source Records and its historical-aggregate group copy from
`templates/workspace/reports.html`. The remaining group is People; Activity
Accomplishments, Annual Operational Plan, People Insights and Director Annual
Recognition remain available. This is a Reports directory removal, not deletion
of stored historical data or existing import/export routes. No CSS, mobile
layout, JavaScript, permissions or database changes.

Local Chromium checks passed for Director and Coordinator at 1440/1024px:
historical card/copy/link absent, all remaining report destinations HTTP 200,
keyboard entry into Activity Accomplishments and no page overflow/page errors.
Rendered review and the current Web Interface Guidelines audit passed. Evidence:
`.qa-overhaul-temp/reports-directory-removal/`. No Admin preview account existed;
the same shared template applies. Full-suite checks and CSS build were not
needed for this template-only removal and were not run.

Antislop gate: Hard PASS (browser/link/keyboard checks); Purpose PASS (requested
removal, existing PSU styles); Liveliness PASS (retained institutional 2/2/1
direction); Craftsmanship PASS (focused template change, rendered verification).
Skills continue from the current session: Ponytail full, Antislop core/UI/Human,
UI/UX Pro Max, Frontend Design, Design Critique, Web Design Guidelines and Webapp
Testing. The user authorized committing and pushing this removal to both
configured `codex/ui-workflow-overhaul` remote branches. Rollback restores only
this template edit and entry. Preserve unrelated work.

## Activity Accomplishments SDG Donut, 24 November 2026

Added desktop SDG Alignment beside Sex-Disaggregated Verified Attendance in
Summary and Participation Records for the shared staff report. Uses full
filtered activity-to-SDG links before pagination; deduplicates per activity,
groups smaller donut segments, lists every goal and reports unassigned counts.
Existing data loading, filters, permissions and mobile presentation are retained.
No schema, dependencies, exports or stored records were changed.

23 focused Python tests and six Chromium groups passed, including three desktop
widths, empty states, no-JavaScript/chart failures, enlarged text and narrow-layout
preservation. Build, template parsing, JavaScript syntax, contrast checks, Design
Critique, current Web Design Guidelines audit and Antislop gate passed. Skills
used: UI/UX Pro Max, Frontend Design, Design Critique, Ponytail full, Antislop
core/UI/Human during work, Web Design Guidelines and Webapp Testing. Evidence,
limits and rollback are in `docs/qa/REPORT_SDG_DONUT.md`. The port-5000 preview was
restarted without database seeding/migrations. The user authorized committing and
pushing this SDG addition to both configured `codex/ui-workflow-overhaul` remotes.
Preserve concurrent unrelated Activities-page changes in shared
route/styles and other working files.

## Coordinator Read-Only Finding Reports, 24 November 2026

Coordinator activity findings other than Record Attendance now open the existing
Combined Activity Report for that activity, with all recorded dates and the
selected reporting year. This includes unrecorded attendance, missed participant
targets, low attendance and missing-end-time schedule findings. Shared compact
activity-name links use the same destination; desktop titles/buttons already
consume the finding URL. Director actions, annual-plan links, reviewed-history
navigation, report presentation and attendance permissions remain unchanged.

Verification: 28 existing activity-journey/attendance-refinement tests passed.
Isolated rendered-link checks passed for all four read-only finding types with
reviews enabled/disabled, correct report/activity/campus/year, desktop titles
and buttons, compact activity links, ongoing attendance, Director compatibility,
cross-campus 404, and unchanged attendance/review row counts after GETs. Source
review against current Vercel Web Interface Guidelines found no in-scope link
issues; existing native links, focus styles and layout are retained. Required
local design skills were unavailable; no skills installed and no browser visual
audit claimed. The user authorized committing and pushing this change to the
Railway-connected `arlrom003/PSU-Volunteer-Hub` repository's
`codex/ui-workflow-overhaul` branch. This publication excludes unrelated
untracked scripts/uploads and requires no database migration.

## Current Handoff: Report Filter and Ended Outcome Fixes, 24 November 2026

Publication is now authorized by the user's request to push these report fixes
to both configured `codex/ui-workflow-overhaul` remote branches. Earlier
local-only statements in this entry describe the implementation stage.

Implemented the approved shared Coordinator/Director report corrections locally.
Approved and Conducted are disjoint delivery selections. SDGs are shown beneath
activity titles. Participant filters remove activities without matching eligible
registrations and scope named report rosters. Ended rates include unrecorded
registrations as non-attendees. Target outcomes use whole-activity recorded
presence, following the user's explicit choice, with that scope labelled.

New `row.participation` outcomes drive report tables, combined reports and
CSV/PDF/Excel. Raw recording metrics remain unchanged for review evidence and
fingerprints. No Attendance rows, activation settings, review decisions or
operational database state were changed. Desktop wrapping was adjusted for
enlarged text, with mobile-specific styling retained.

36 distinct focused Python cases and five browser groups passed. Three existing
legacy AOP/ASP tests remain failing outside this change. QA details, commands,
critique, audit, evidence locations and limitations are recorded in
`docs/qa/REPORT_FILTER_OUTCOMES.md`. The authenticated local participation report
returned HTTP 200 after starting the isolated preview. Work is local and has
no publication authorization.

## Live activation: Director review queue on Demo, 24 November 2026

The user reported that the local Director Needs Attention desktop review queue
was not appearing on the live Demo. Diagnosis: the code was published and
deployed automatically (commit `c49c150`; live CSS contained the new
selectors), but the persisted review workflow was still inactive.
`FINDING_REVIEWS_ENABLED` defaults to false in `config.py` and the two review
tables were absent, so `finding_reviews.available()` routed
`/workspace/follow-up` to the generated-findings fallback.

The user confirmed the exact Demo database name `railway` from the app console,
then performed the documented activation: the guarded
`migrate-finding-reviews --database railway` migration and
`FINDING_REVIEWS_ENABLED=true` in Railway Variables. The user confirmed the
live Director Needs Attention page now matches the local screenshot: Actions
Pending badge, Active/Reviewed tabs, Sort By, category counts, Audit Policy,
Export CSV and five-row review cards. The agent did not access live data,
change configuration or run the migration. Rollback: set the flag to false and
restart; retain both tables and their history.

Publication authorized on 24 November 2026 for the local Needs Attention phase
queue and five-row pagination: commit the route, templates, source/generated CSS,
adjusted pagination tests and this entry to both
`origin/codex/ui-workflow-overhaul` and `thesis/codex/ui-workflow-overhaul`.
Both remote heads were verified at `8d2fc8e` before publication. Focused tests
passed (36 cases) and the CSS build was rerun. Railway deployment of
`PSU-Volunteer-Hub-Demo` remains a separate user-operated step; verify the live
revision contains the new UI after redeploy.

The earlier publication authorization on 24 November 2026 covers the Director Needs Attention
desktop queue and Overview commitment KPI destination on both configured
`codex/ui-workflow-overhaul` remote branches. The separate generated-fallback
page draft remains local. Earlier local-only statements are historical.

## UI Follow-Up: Overview Commitment KPI Destination, 24 November 2026

Director Overview's Campus Committed Activities KPI now opens the AOP report,
retaining selected year and campus with Reports as the return destination.
Rendered local navigation and its destination were verified with HTTP 200.
The change is local and uncommitted.

## Current Handoff: Director Needs Attention Desktop Reference, 24 November 2026

Implemented the supplied desktop queue direction using the existing persistent
review workflow. A Director-specific template provides pending/tab/category
counts, scope controls, action/campus/title sorting, audit note, CSV export,
five-row pagination, expandable evidence, status labels, Review links and
eligible quick reminders. The original narrow presentation is retained, sharing
five-row Director pagination. Other roles retain their queue and page size.
Bulk selection/remind-all/close controls from the screenshot remain a limitation.
Closure continues through the existing required per-finding assessment and reason.

Browser checks passed in five groups at three desktop widths, with CSRF-enabled
reminder and closure flows in disposable data. QA, critique, audit and limitations
are in `docs/qa/DIRECTOR_NEEDS_ATTENTION_REFERENCE.md`. The local preview was
reloaded. These changes are local and have no publication authorization.
47 distinct focused Python cases passed across the final full run and the
missing-Coordinator follow-up checks. A scope-wide notice keeps that exception
visible when the affected finding is on a later page.

Publication authorization on 24 November 2026 covers the completed AOP report,
restored Director AOP Goals page, desktop deliverables removal and new-goal form
updates on both `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. The separate pending Needs Attention edits
remain in the working tree. Earlier local-only statements below are historical.

## UI Follow-Up: Director Create Goal Reference, 24 November 2026

Implemented the supplied Post AOP Goal reference for the Director's unpublished
goal form on desktop. New notice, form hierarchy, counters, truthful calendar
coverage, date guidance, cancel and gold publish styling reuse existing form
names, date picker, draft validation and publication workflow. Revision styling
and mobile-specific styling are retained. The official campus count is supplied
through the creation-form route context.

22 workflow tests passed. Four browser groups cover save/resume/publish/revise,
cancel warning, three desktop widths/enlarged text, and JavaScript-disabled date
fallbacks. Build, template parsing, JavaScript syntax and whitespace checks passed.
The isolated port-5000 preview was restarted. QA, critique, audit and limitations
are in `docs/qa/AOP_CREATE_REFERENCE.md`. Work remains local and uncommitted.

## UI Follow-Up: AOP Deliverables Removal, 24 November 2026

The user requested removing the pictured deliverables section from Director AOP
Goals. Desktop CSS now hides the table, its search/status filters, pagination and
AOP Records history/export links from 1024px. Summary, campus tiles, goal creation
and drafts remain visible. Mobile-specific styling is retained. Browser checks
passed at 1440/1280/1024px, along with CSS build and whitespace checks. Evidence
is recorded in `docs/qa/AOP_RESTORED_DESKTOP_REFERENCE.md`. Work remains local.

## Current Handoff: New Railway 2026 Seed, 24 November 2026

Implemented `seed-railway-year` for a separate **empty** Railway MySQL database.
The selected source is the existing Railway demo's four default accounts; passwords,
IDs, roles, profiles, campus identity and existing policy acceptances transfer
privately without source writes. No default password is introduced. No Railway
provisioning, account transfer, operational migration, deployment, commit or push
was performed. Existing and concurrently changing UI work remains separate.

The 2026 year contains 25 published Director goals and 25 submitted campus
commitments, allocated 3/3/3/3/3/3/3/2/2 across the nine campuses. Initial goal
states are five not started, ten in progress, seven met and three above target.
There are 90 activities (65 ended, two ongoing, 15 future, four drafts, four
cancelled), 180 volunteers, nine coordinators, two retained Directors and 90
external participants. Normal generated names/references/documents carry no
visible demo markers; provenance remains in the private seed audit.

Includes independently assigned recorded sex and actual sex-disaggregated report
totals, participant/attendance outcomes, agencies/MOAs, validated proposal records,
135 PDFs, drafts, cancellation requests, notifications, AOP histories and real
Needs Attention findings with assessments/follow-ups/closed reviews. No attendance
or completion is assigned to future activities. Current calculation services and
feature flags are unchanged. Dates follow Philippine time at execution; the
reviewed seed window is 1 November through 20 December 2026.

Dry run writes nothing. Exact destination app/host/name checks, source read-only
transactions, suppressed mail, empty-target enforcement, transactional inserts,
exclusive upload copies, failure cleanup and strict repeat verification protect
existing data. MySQL DDL can remain after rollback; there is deliberately no
automatic reset/recovery that deletes a populated or partially provisioned target.

Implementation/CLI: `app/railway_year_dataset.py`, registered in `app/commands.py`.
Operator instructions: `docs/operations/RAILWAY_YEAR_DATASET.md` (linked in README).
Verification: 62 focused seed/Railway/AOP/review cases passed, followed by a final
14-case seed rerun and one separate MariaDB integration. Focused tests include
retained photos/policies, omitted reset tokens, row/file
rollback, collision preservation, wrong targets, dry run and changed-data refusal.
Local MariaDB 10.4 integration passed on a newly initialized, isolated server at
port 33319 with unique disposable source/target schemas; original local databases
were never opened. Headless Chromium runner `scripts/qa_railway_year.py` passed
30 checks using CSRF and four synthetic-source login passwords, annual reports,
CSV/PDF exports and protected document download. Representative generated PDF was
rendered with Poppler and inspected. Evidence is ignored under
`.qa-railway-year-browser-temp/77f3542df9/` and `.qa-railway-mysql-temp/`.
Skills used: Antislop core (no UI changes), Ponytail full, PDF and Webapp Testing.

Next: publish the reviewed seed implementation together with the intended app
revision, provision the separate empty Railway destination, supply private demo
source credentials/photos, review dry run, seed once while private, verify uploads
and logins, remove source credentials and enable presentation access. Do not run
`init-production`, old reset commands or migrations before this fresh provisioning.
Railway-specific networking/volumes, actual retained accounts and restore checks
remain operational verification, not claims from local QA.

## Current Handoff: Restored AOP Goals Desktop Reference, 24 November 2026

Implemented the approved restoration of the AOP Goals sidebar destination and
goal-route selection. The Director desktop page now follows the latest reference
with compact context, scope/date panel, official navy summary, uncapped percentage,
per-goal remaining work, submitted-campus detail disclosure and official campus
tiles. The summary, tiles and list share campus scope. New styles apply from
1024px, with additional desktop elements hidden at narrower widths. Other page
headers use the base layout's original default through a new header-context block.
The prior Reports upgrade remains available and links to goal management.

33 focused Python tests and 13 existing Director browser groups passed. Additional
prepared-preview checks passed at three desktop widths for both staff roles.
All 142 templates parsed, CSS build/syntax/whitespace passed, and the isolated
port-5000 preview was restarted. Evidence, critique, current guideline review,
Antislop gate and limitations are in `docs/qa/AOP_RESTORED_DESKTOP_REFERENCE.md`.
No commit or publication was requested for this task. Preserve unrelated queue,
Railway dataset, documentation and other working changes.

## Current Handoff: AOP Desktop Report Upgrade, 24 November 2026

Implemented the approved AOP report and management navigation upgrade locally,
with the user's desktop-only styling override. The AOP report has a prominent
Manage AOP Goals link, navy achievement panel, compact desktop scope controls,
grouped exports and aligned evidence tables. Admins receive View AOP Goals.
The report directory now has one annual-plan entry. Desktop hides the separate
AOP Goals sidebar entry from 1024px. Reports is selected throughout goal routes.
Management provides a scoped return link. Existing role enforcement supplies
the effective Coordinator campus before generating navigation URLs.

Desktop saved drafts move above the management list through a small script that
keeps DOM and keyboard order aligned and restores the original narrow layout.
Mobile-specific styles are untouched. Shared navigation content and links apply
across widths. Existing routes, calculation services, forms and exports are reused.

Verification and limitations are in `docs/qa/AOP_DESKTOP_REPORT_UPGRADE.md`.
The isolated port-5000 preview was restarted using the existing database launcher.
Pre-existing Needs Attention changes and unrelated untracked work were preserved.
This task is local and has no publication authorization.

## Current Handoff: Director AOP Goals Reference Layout, 24 November 2026

Publication authorization: the user subsequently requested committing these
completed UI changes to both `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. This includes the Coordinator Overview,
Director AOP Goals layout and corrected headers, source/generated CSS, focused
tests, browser runners and current QA/handoff notes. Exclude unrelated untracked
SQL proposal files, old QA notes, documents, images, output/tmp and private data.
No deployment or operational database action is authorized by this publication.

Implemented the approved Director-only AOP Goals list overhaul locally on
`codex/ui-workflow-overhaul`, preserving the earlier uncommitted Coordinator
work. After the user's correction, table headers exactly match the reference:
Activity Title, Category, Campus Commitments, Director Baseline, Progress / Status.
Dates are retained beneath the activity title; Category displays Not Assigned
because no goal category is currently stored. Progress Status remains the
approved functional filter instead of Strategic Thrust. No new taxonomy,
schema, dependency or publishing workflow. Native campus/year scope, navy-headed
annual summary and searchable/paged deliverables table retain PSU identity.

Summary totals use the entire annual campus scope independently of table filters.
Director baselines remain university-wide when a campus is selected; completed
and committed contributions then use that campus. Remaining work is summed per
goal after flooring at zero, so one overachieved goal cannot conceal another's
remaining work. Existing per-goal completion/eligibility rules remain unchanged.
The table exposes exact progress including above 100%, dates, descriptions and
all campus commitments via native disclosures. Search is GET `q` over titles/
descriptions; GET `progress_status` accepts not_started/in_progress/met/above.
Legacy `status`/program/office/basis links still open history. Filters apply before
ten-row pagination and to all matching CSV/PDF rows. Director selected-campus
exports use the displayed university baseline; Coordinator behavior is preserved.
Create Goal, detail links, Saved Drafts, history, period-revision confirmation,
permissions and notifications remain available.

Verification: 30 focused AOP list/workflow tests plus 16 Overview regressions
passed (46 distinct cases). Browser runner `scripts/qa_director_aop_list.py`
passed 13 groups at 1440/1280/1024/768/390/320px, including pagination/search,
stable scope totals, exports, disclosures, keyboard, long content, text reflow,
empty states and no JavaScript. All 142 templates parsed; CSS build, contrast
and whitespace checks passed. The actual port-5000 prepared preview was restarted
without seeds/migrations and both Director/Coordinator AOP Goals returned HTTP
200. Existing local SQLite, sessions and uploads remain. No full-suite,
operational MySQL, physical-device, screen-reader or true-zoom claim.

QA, rendered critique, guidelines audit, Antislop gate and rollback:
`docs/qa/DIRECTOR_AOP_GOALS_LAYOUT.md`. Ignored browser evidence:
`.qa-overhaul-temp/director-aop-list/`. Skills: UI/UX Pro Max, Frontend Design,
Design Critique, Ponytail full, Antislop core/UI/Human/Layoutmobile during work,
Search UX, Web Design Guidelines and Webapp Testing.

Implementation and verification were local; publication is subsequently
authorized above. No deployment, operational database change, migration
or dependency addition. Preserve unrelated working files and the earlier
Coordinator changes. Restart Python after future route changes; template-only
reload does not load changed Python code.

## Current Handoff: Coordinator Reference Overview, 24 November 2026

Runtime follow-up: the port-5000 preview retained an older Python route while
auto-reloading the new template, causing `campus_achievement is undefined`.
Restarted the confirmed preview with `.qa-overhaul-temp/run_existing_aop_preview.py`
against the same prepared SQLite database, uploads and session secret, without
seeding or migration. Actual Coordinator and Director Overview requests on port
5000 now return HTTP 200. The launcher suppresses startup seeding only, then
restores normal template mode so no demo-directory banner is enabled.

Implemented the approved Coordinator reference layout locally on
`codex/ui-workflow-overhaul`, based on published Director revision `983bb73`.
The Coordinator page now contains existing scope controls, a navy campus AOP
achievement panel with three embedded metrics, then Your Campus Schedule beside
Needs Attention (60%/40% desktop, stacked below 1280px). It ends there. Separate
KPI/annual sections, lower delivery/sex charts and footer shortcuts are removed
from this page; sidebar/mobile navigation retains Reports, AOP Goals, Partners
and Calendar. Saved drafts, routes, permissions and report calculations remain.

Campus achievement sums existing annual campus AOP row actuals divided by campus
commitment quantities, with no additional queries. It can exceed 100%: 13/10
shows 130% and 3 above target. Eligible activities count once per linked goal;
commitments alone earn no credit. The selected year and signed-in campus apply
independently of period/participant/activity filters. No commitment gives an unset
percentage and campus AOP link. Existing goal-met calculations are unchanged.
Conducted Activities/Verified Attendees retain report scope (presences include
repeats); Campus Commitments is the submitted annual activity quantity.

The agenda still has the next five approved ongoing/upcoming campus activities,
independent of report filters, including eligible attendance links. Needs
Attention shows all four generated finding categories and factual next actions;
it does not expose Director review-decision permissions or copy the reference's
certification claims. Coordinator guide order is scope, annual achievement,
metrics, create activity, schedule and findings. Reused Director panel/card styles
retain the existing PSU identity. Rendered fixes include singular finding copy,
room for the desktop donut label and single-column scope fields below 480px.

Verification: 41 distinct Python cases passed (160.19s), including Coordinator
calculations/isolation, staff/Director regressions, existing attendance windows
and saved drafts. Two finalized Next Action cases also passed separately.
Coordinator browser: 21 groups passed; Director browser: 20 groups passed.
Both runners use isolated synthetic SQLite and temporary servers, six widths
from 1440 to 320px, and script fallbacks. All 141 templates parsed; CSS build,
changed JavaScript syntax, contrast and whitespace checks passed. No full-suite,
operational MySQL, physical-device, screen-reader or true-browser-zoom claim.

QA, design critique, current guidelines audit, Antislop gate, limits and rollback:
`docs/qa/COORDINATOR_REFERENCE_OVERVIEW.md`. Browser runner:
`scripts/qa_coordinator_reference.py`; ignored evidence:
`.qa-overhaul-temp/coordinator-reference/`. Existing Director browser runner's
obsolete five-metric Coordinator assertion now checks the approved layout.
Skills used: UI/UX Pro Max, Frontend Design, Design Critique before/after,
Ponytail full, Antislop core/UI/Human/Layoutmobile during work, Web Design
Guidelines and Webapp Testing.

This Coordinator work remains uncommitted/unpushed. Prior Director publication
does not authorize publishing this change. No deployment, database migration,
operational data change or dependency addition. Unrelated untracked documents,
SQL proposal files, review images, output/tmp and older QA notes remain intact.

## Current Handoff: Director Reference Overview, 24 November 2026

Implemented the approved supplied-reference layout locally on
`codex/ui-workflow-overhaul`, after the user-requested reset to origin `3a158fe`.
The Director Overview now has scope controls, one navy annual achievement panel
with three embedded metrics, then Needs Attention beside Campus Annual
Commitments and Accomplishments. It ends there; lower charts, annual/secondary
summaries and footer shortcuts are removed from this page. Shared shell/footer,
Reports, Coordinator screens and administrative access remain.

AOP achievement sums completed per-goal activity contributions against summed
university Director targets. It can exceed 100%: 13/10 displays 130% and 3 above
target. Campus commitments alone earn no credit. Year/campus scope applies to
annual figures independently of period/participant filters. Campus subsets keep
the university denominator, explicitly labelled. Existing AOP eligibility and
goal-met calculations are unchanged. Conducted/attendee metrics retain reporting
scope; campus commitments are annual submitted quantities. Every selected campus
appears alphabetically; no submission differs from zero completed contributions.

Reused the review card, category/queue/history navigation and generated-findings
fallback. Next Action is derived from actual category counts, without invented
certification deadlines. Updated the Director guide to scope, achievement,
metrics, reviews, campus commitments and Reports. Readable mobile records,
keyboard focus, gold-badge contrast and donut boundary contrast were verified.
The source has merged administration into the Director role; tests exercise
management/settings rather than constructing an unsupported Admin role.

Verification: 71 distinct Python cases passed across focused/cross-screen runs;
the final AOP/administration subset passed all 7 cases. 20 synthetic headless
Chromium groups passed across both review modes at 1440/1280/1024/768/390/320px,
including 130%, five evaluation periods, navigation, guide, long names, enlarged
text, empty states and script fallbacks. CSS build, 141-template parse, both
changed JavaScript syntax checks, contrast calculations and whitespace passed.
No full-suite, operational MySQL, physical-device, screen-reader or true-zoom
claim. Browser servers used disposable in-memory SQLite and were stopped.

QA, design critique, current guidelines audit, Antislop gate and rollback:
`docs/qa/DIRECTOR_REFERENCE_OVERVIEW.md`. Reproducible browser runner:
`scripts/qa_director_reference.py`; ignored evidence:
`.qa-overhaul-temp/director-reference/`. Skills used: UI/UX Pro Max, Frontend
Design, Design Critique before/after, Ponytail full, Antislop core/UI/Human/
Layoutmobile during work, Web Design Guidelines and Webapp Testing.

The user subsequently authorized committing and pushing this reference Overview
implementation to `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. Both remote heads were verified at `3a158fe`
before publication. Include this task's implementation, generated CSS, tests,
browser runner, QA and this entry; exclude unrelated untracked files. No deployment,
migration, dependency or operational database change was authorized or performed.
Unrelated untracked documents, SQL proposal files, review images, output/tmp,
private previews and older QA notes remain intact. The relevant untracked AOP
test was adapted to this approved layout; the older untracked browser runner
remains historical and is not the current verification command.


## Current Handoff: Dated AOP Goals and Campus Commitments, 23 November 2026

Implemented the approved AOP-only workflow on `codex/ui-workflow-overhaul`.
The user subsequently authorized committing and pushing this AOP work to both
`origin/codex/ui-workflow-overhaul` and `thesis/codex/ui-workflow-overhaul`.
Both remote heads were verified at base `d3fc627` before publication. Include the
AOP implementation, generated CSS, tests, browser runner, QA and migration guides,
and this entry. Exclude the unrelated SQL update/guide/test/handoff entry, DOCX,
review JPGs, output/tmp and ignored private preview data. Deployment and operational
migration remain unauthorized. Git HEAD identifies this publication's revision.
The existing port-5000 database/preview was not migrated or restarted into this workflow.
Existing databases require the explicit reviewed upgrade before running the new source.

Directors publish university activity targets with required inclusive Start/End Dates
within one AOP year. Coordinator commitment submission immediately establishes the
campus target, without Director approval. Draft revisions leave submitted targets
unchanged. Positive counts may exceed the university target. Published periods can
be revised only after a signed impact preview/confirmation; original links/history
remain when activities become ineligible. Published years cannot change.

Completion is derived from distinct explicitly linked approved activities whose entire
schedule lies within the goal period in Philippine time and whose end has passed.
Attendance completeness does not gate new AOP credit; existing attendance windows,
reports and recognition calculations remain unchanged. Earlier eligible activities
can be linked after commitment submission. Original targets remain visible; remaining
work is floored at zero and overachievement is shown separately. Existing activity
creation/editing preserves optional AOP selections in drafts, validates campus/period
at publication, and records mappings plus named publication snapshots.

Existing annual models/history/mappings are reused with workflow kinds, parent goal
references, period fields, unique campus constraints and optimistic versions. Shared
request-local batches keep annual/campus queries bounded. Publication/change and
commitment notifications use active in-app recipients and commit transactionally.
Unpublished Director/campus draft content remains private in rendered history.
Historical proposal/evidence writes are blocked; old office/program/status/basis URLs
open explicit AOP History rather than broadening their scope.

ASP is removed from active models, forms, navigation, imports, summaries, reports,
help and synthetic datasets. The explicit `migrate-aop-commitments` CLI defaults to
dry run and requires an exact configured database name. It archives retired rows
and dependent history before transactional retirement; ambiguous references or
archive identity conflicts abort. MySQL DDL is separately committed/rerunnable;
the enum narrows only after retirement. No operational migration was executed.
Old AOP remains read-only. Explicitly shared historical evidence is read from the
retirement archive to preserve prior AOP assessments, including aggregates and
unique-person counts, without converting retired targets/results or crediting new
AOP goals. Original events, attendance, AOP evidence and authored sources remain.

Verification: main annual/workflow/history/campus/report/presentation group 96 passed,
1 MySQL integration skipped. Final AOP/posting group 37 passed, including draft and
publication links; existing partner/attendance regressions passed separately. Final
archive/history/schema group 35 passed, followed by the two shared-evidence checks.
Browser runners passed 17 AOP groups and 30 existing shared-picker/partner/Overview
groups at desktop/tablet/mobile widths, including 320px, CSRF, native date fallbacks,
keyboard/enlarged text, touch targets and period revisions. CSS build, Python/JS
syntax, 140-template parsing and whitespace checks passed. Isolated synthetic SQLite
and headless Chromium only; no full-suite, operational MySQL/multi-process migration,
manual screen-reader, physical-device or true browser-zoom claim.

QA/critique/current guidelines audit and evidence: `docs/qa/AOP_GOALS_AND_COMMITMENTS.md`.
Migration review, interfaces, limitations and rollback:
`docs/operations/AOP_GOALS_AND_COMMITMENTS.md`. Local evidence is ignored under
`.qa-overhaul-temp/aop-commitments/`; preview servers shut down after checks.

Skills: UI/UX Pro Max, Frontend Design, Design Critique before/after, Ponytail full,
Antislop core/UI/Human/Layoutmobile during work, Web Design Guidelines and Webapp
Testing. No dependency added. All unrelated SQL catalogue/proposal work and handoff,
DOCX, JPGs, output/tmp files and private data remain intact. Source rollback must
retain data; an operational downgrade requires matching DB recovery with retention
of post-upgrade commitments, mappings, history and archive, rather than code alone.

## Director AOP Campus Navigation, 24 November 2026

AOP Goals campus cards now open Reports → Annual Achievement → Annual
Operational Plan (`workspace.aop`) with the selected year and clicked
`campus_id`, so the report displays that campus's commitments and targets.
Existing card presentation and report calculations are retained.

Verification: 11 existing Director AOP tests passed; an isolated rendered-link
check followed all nine campus cards and verified HTTP 200, reporting year,
campus filter and target scope. Whitespace checks passed. Reviewed the link
against current Vercel Web Interface Guidelines (native navigation and URL
scope). Required local design skills were unavailable; no skills installed.
No browser visual audit performed. The user authorized committing and pushing
this navigation change and handoff to `origin/codex/ui-workflow-overhaul`.
Unrelated untracked scripts and uploaded images are excluded.

## Publication Authorization: 23 November 2026

The user authorized committing and pushing this chat's attendance/queue,
Overview card, partner-agency and date-picker refinements to both
`origin/codex/ui-workflow-overhaul` and `thesis/codex/ui-workflow-overhaul`.
Both remote heads were verified at `cedbf23` before publication. Include the
implementation, generated CSS, focused tests, browser runners, QA notes and
these UI handoff entries. Exclude the separate SQL catalogue/proposal update,
its guide/test/handoff entry, DOCX, review JPGs, output/tmp and ignored local
preview databases, scripts, uploads and screenshots. Publication does not
authorize deployment, operational database changes or review-flag activation.

## Current handoff: Overview Card, Partner Agencies and Date Pickers, 23 November 2026

Running-preview follow-up: port 5000 was still using a cached older MOA template
from `.qa-overhaul-temp/run_finding_review_preview.py` (debug/process reload off).
Restarted that confirmed preview with template auto-reload enabled, retaining
its existing SQLite file and uploads. The preview's random session key rotates,
so existing browser sessions need to sign in again. Actual port-5000 browser
verification now opens the date-only MOA dialog with no JavaScript errors and
without submitting an agreement. Evidence: `.qa-overhaul-temp/running-moa-dialog.png`.
Hour/minute arrows also use centered SVG chevrons matching the AM/PM caret style;
the 30-group isolated browser rerun passed. Python-source edits still require
a preview restart. Details are in the QA note below.

Implemented the approved reference-based plan locally on
`codex/ui-workflow-overhaul`. Director Needs Attention now uses the supplied
amber-header/donut/category-row composition with actual values and original
categories. Persisted Active Reviews and generated fallback Findings retain
distinct labels and scope. Queue/history actions remain; the guide identifies
persisted state explicitly. Coordinator Overview layout is unchanged.

Activity time suggestions flow within the dialog, with independently scrollable
lists, 44px arrows, narrow-screen reflow and explicit focus return. Add MOA now
uses matching formatted date buttons/dialog styling, without time controls as
the user confirmed. Historical/same-day dates, inclusive validity, date-only
storage, native no-JavaScript input and draft/upload restoration remain.

Create Activity retains one Primary Agency/MOA and supports multiple optional
Additional Partner Agencies using the existing searchable checkbox panel.
The optional `additional_agency_ids` array is stored in existing proposal JSON;
normalization removes duplicates/primary IDs, validates structure and enforces
campus ownership at draft/stage/publication boundaries. Partner detours retain
the list; No External Partner clears it. Published snapshots freeze agency names.
Primary MOA applicability and Expected Partner Participants calculations remain.
No dependency, schema migration or review-feature activation is introduced.

Verification: clean 56-case refinement/Overview/review/staff and 57-case existing
proposal/posting/partner runs passed, covering 113 distinct Python cases. Browser
verification passed 30 new groups, 29 existing posting groups and 32 staff checks.
CSS build, all-template parsing, changed syntax, contrast and whitespace checks
passed. Isolated synthetic in-memory SQLite/Chromium only; temporary servers
stopped. Full critique, current guidelines audit, Antislop gate, evidence and
limitations: `docs/qa/OVERVIEW_PARTNERS_PICKERS.md`.

Skills: UI/UX Pro Max, Frontend Design, Design Critique before/after, Ponytail full,
Antislop core/UI/Human/Layoutmobile during work, Web Design Guidelines, Webapp
Testing. No full-suite/operational-MySQL/physical-device/manual-screen-reader/
true-browser-zoom claim. No commit, push, deploy or operational-data change.
All prior attendance/queue refinements and unrelated SQL, DOCX, JPG, output/tmp
work remain intact. Presentation rollback must retain additive JSON parsing
compatibility so saved additional-agency selections continue to open; retain
uploads, publication snapshots and review history. No DB rollback is needed.

## Current handoff: Needs Attention and Attendance Refinements, 23 November 2026

Implemented the approved plan locally on `codex/ui-workflow-overhaul`.
Enabled/fallback Needs Attention queues show start/end schedules in Philippine
time, use Review Category, retain old exact-type URLs with a removable scope note,
and hide Advanced Filters in Reports only on this page. Ongoing attendance
findings offer one Remind Coordinator button; enabled finding-title links retain
assessment/history access. Existing POST paths preserve authored decisions,
signed evidence/concurrency guards, active-campus recipients and unread reminder
deduplication. Current/end-of-submission timing checks prevent stale reminders;
legacy attendance notification links now open the activity workspace.

Both attendance rosters restore All Attended for displayed rows only, retaining
individual exceptions and explicit saving. Labels use Attended/Not Attended.
New Excused writes are rejected; existing records and unchanged legacy form
submissions are preserved. Historical calculations, enum and locking remain.
Outstanding Recognition uses the existing Reports card pattern; rankings remain.

Verification: main 79-case regression run, additional 57-case compatibility/edge
run and final 23-case refinement run all passed (overlapping cases). Four Node
tests, 30 new browser groups and 37 existing roster browser groups passed.
All-template parsing, CSS build, changed Python/JS syntax, contrast and whitespace
checks passed. Isolated in-memory SQLite/synthetic Chromium only; no operational
database writes. Rendered critique repaired missing Active/Reviewed tab spacing,
selection and 44px targets. Full critique, current guidelines audit, Antislop gate,
evidence, limitations and rollback: `docs/qa/ATTENTION_ATTENDANCE_REFINEMENTS.md`.

Skills: UI/UX Pro Max, Frontend Design, Design Critique before/after, Ponytail full,
Antislop core/UI/Human/Layoutmobile during work, Web Design Guidelines and Webapp
Testing. No full-suite/operational-MySQL/physical-device/manual-screen-reader/
true-browser-zoom claim. No commit, push, deploy, dependency, migration or rollout
flag change. Existing SQL work/handoff, DOCX, review JPGs, output/tmp remain intact.
Rollback only this task's files/generated CSS; retain attendance and review data.

## Current handoff: Director Finding Review Workflow, 22 November 2026

Implemented the approved persisted review workflow locally on
`codex/ui-workflow-overhaul`. The Director Overview now has an Active Reviews
KPI and four-category Needs Attention donut when enabled. Active/Reviewed queues,
Director assessment/closure/reopening, contextual notifications, retained evidence
snapshots and paginated history are implemented. Coordinators can read completed
occurrences for their own campus. Material changed evidence returns closed
findings to Active without GET writes or loss of previous completed decisions.
Underlying attendance, targets, annual calculations and editing rules remain.

Rollout is explicitly gated: `FINDING_REVIEWS_ENABLED` defaults to false and ordinary
startup excludes the two review tables. An exact-database migration command and
MySQL/MariaDB SQL alternative are supplied; neither was run on operational data.
Enable only after an authorized migration and restart. Disable the flag to roll
back while retaining review history. The real role model merges administration
into Director; no separate read-only Admin role was introduced.

Verification: 79 unique focused regression cases (combined run plus corrected
edge-case check), seven isolated MariaDB migration cases, and 20 synthetic browser
groups. Browser sizes cover 1440/1024/768/390/320px, enlarged text, native no-JS
saving, chart failure, campus permissions, changed evidence, print and empty
states. SQL tests used a separate disposable port/data directory and that server
was shut down. CSS build, template/Python/JS syntax and whitespace checked.
Final workflow-only regression rerun passed all 22 cases (85.43 seconds).
Migration CLI dry run planned two tables without changing the isolated schema.

Skills: UI/UX Pro Max, Frontend Design, Design Critique (before and after), Ponytail
full, Antislop core/UI/Human/Layoutmobile during work, current Web Design Guidelines
and Webapp Testing. Operator instructions and limitations:
`docs/operations/FINDING_REVIEW_WORKFLOW.md`; detailed verification and critique:
`docs/qa/FINDING_REVIEW_WORKFLOW.md`. No full-suite/operational migration/MySQL8/
physical-device/manual-screen-reader claim. No commit/push/deployment/dependencies.
All unrelated working files and prior handoff entries remain intact.

The user subsequently authorized publishing this workflow to both
`origin/codex/ui-workflow-overhaul` and `thesis/codex/ui-workflow-overhaul`.
Both remote heads were verified at `b59a2b0` before publication. Include the
workflow implementation, migration, tests, generated CSS and documentation.
Exclude the separate catalogue/proposal SQL work and its handoff entry, DOCX,
output and tmp. Publication does not apply the migration or enable the feature.


## Current handoff: Director Overview Refinement, 22 November 2026

Implemented the approved refined plan locally on `codex/ui-workflow-overhaul`.
Director-only headlines now show Conducted Activities, Verified Attendees, Campus
Annual Achievement (existing campus rollup), and Findings to Review (raw generated
findings, not unique activities or persisted unresolved reviews). Campus
Accomplishments and Needs Attention lead the page. Approved Activities/all-time
Volunteer Accounts remain below; full annual details then delivery/attendance
charts and workspace links are retained. Top controls and Coordinator/Report
presentations retain their current behavior. Admin uses its existing layout branch.

Needs Attention shows up to four issue groups with scoped links. The existing
queue validates optional `finding_type`, filters before pagination, identifies the
selected type and clears it without losing report scope. No review/closure states,
notification changes, historical changes or new calculations. Help/guide updated.

Verification: 53 unique focused cases (52 combined plus a new preview-limit case),
32 staff browser groups and 53 attendance/report browser groups passed. Running
Jinja templates, CSS build, changed Python/JS syntax and whitespace checks passed.
Rendered critique fixed a five-column CSS override and the annual KPI jump offset.
Evidence, detailed audit, limitations and rollback:
`docs/qa/DIRECTOR_OVERVIEW_REFINEMENT.md`.

No full-suite/live-MySQL/physical-device/browser-zoom/manual-screen-reader claim.
No commit/push/deployment, operational database, schema or dependency change.
The existing SQL update/guide/test and its handoff entry, DOCX, output/tmp and
deferred audit findings remain intact. The user's source plan file is unchanged.
Rollback only this task's source, generated CSS, tests and notes; no DB rollback.

The user subsequently authorized committing and pushing this Director Overview
refinement to both `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. Both remote heads were verified at `218fccf`
before publication. Include this entry, implementation, generated CSS, focused
tests, browser checks and QA notes. Exclude unrelated SQL files and their handoff
entry, DOCX, output and tmp. No deployment or operational database change is
authorized by this publication.

## Current handoff: Campus Delivery Lines and Comparison Dropdown, 22 November 2026

Implemented the approved report changes locally on `codex/ui-workflow-overhaul`.
Active campus comparisons now show one named delivery line per included campus,
with stable colors, markers/dashes, shared period bins, zero values and a scoped
text table. Unassigned conducted records are identified when in scope. Series
use full filtered rows before pagination and add no per-campus database queries.
Coordinator/dashboard aggregate rendering and existing report calculations remain.

Top Report Filters clear comparison selections on submission, including All
Campuses. Applying comparison clears the primary Campus selection, preserves
other filters, resets pagination and returns to the chart anchor. Legacy URLs
with both controls retain their intersection until a form is applied.
Compare Campuses is a closed native disclosure with a floating, viewport-bounded
panel, four standard visible rows, scrolling, Escape/focus return and outside
closure. Native no-JavaScript operation and text/Plotly-failure fallbacks remain.

Verification: 30 focused regressions, 16 new browser groups and 53 existing
staff/report browser groups passed. All templates, CSS build, changed Python/JS
syntax, contrast and diff checks passed. Desktop/mobile/enlarged-text critique
fixed fallback alignment, panel width and trigger overlap. Details and evidence:
`docs/qa/CAMPUS_DELIVERY_COMPARISON.md`.

No commit/push/deployment, operational database, schema or dependency change.
No full-suite/live-MySQL/physical-device/manual-screen-reader claim. Unrelated
SQL/guide/test and its handoff entry, DOCX, output/tmp and deferred audit findings
remain intact. Rollback only this task's source, generated CSS and documentation;
no database rollback is needed.

The user subsequently authorized publishing this report comparison change to the
current branch, `origin/codex/ui-workflow-overhaul`. The remote head was verified
at `4b92021` before publication. Include this entry, report implementation,
generated CSS, tests, browser runners and QA notes. Exclude unrelated SQL files,
their handoff entry, DOCX, output and tmp. No deployment or operational database
change is authorized by this publication.

## Current handoff: Create Activity Posting Essentials, 22 November 2026

Implemented the approved shorter form locally on `codex/ui-workflow-overhaul`.
Approved Proposal → Activity Details → Registration and Partners → Review and
Publish retains uploads/capture, manual fallback, replacement selection, saved
drafts, scheduling, skills/SDGs, registration settings and campus partner/MOA
controls. Budget and other detailed proposal sections no longer need re-entry or
block publication. Only posting capture needs confirmation. Explicitly labelled
public descriptions can be captured; private rationale is not made public.

Posting-specific stage/final validation preserves existing operational checks.
Authored structured draft details and attachments remain; legacy drafts retain
an explicit non-destructive conversion. New publication JSON is marked
`posting_essentials_v1` and uses a compact staff record; historical full records
retain their rendering. No invented zero budget/N/A values or data backfill.

Verification: 71 unique focused cases validated (56 existing regressions and a
final clean 15-case posting suite), 29 isolated Chromium groups, all templates,
CSS build, changed Python/JS syntax and diff checks. Responsive review fixed
320px review overflow, partner label grouping and enlarged-text step wrapping.
Details, evidence, critique, audit, limitations and rollback:
`docs/qa/CREATE_ACTIVITY_POSTING_ESSENTIALS.md`.

No commit/push/deployment, operational database change, schema or dependency.
Existing SQL update/guide/test and its handoff, DOCX, output and tmp remain intact;
the earlier audit fixes remain deferred. Capture still requires readable labelled
text; scanned files need manual entry. No full-suite/live-MySQL/manual
screen-reader or physical-device claim.

The user subsequently authorized committing and pushing this Create Activity
change to `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. Both remote heads were verified at `a995140`
before publication. Include this entry, implementation, generated CSS, focused
tests, browser runner and QA notes. Exclude the separate SQL update/guide/test
and its handoff entry, DOCX, output and tmp. No deployment or operational database
change is authorized by this publication.

## Current handoff: Campus Comparison Navigation and Donuts, 22 November 2026

Implemented the approved UI-only plan locally on `codex/ui-workflow-overhaul`.
Director Overview now says Campus Accomplishments; Compare Campuses opens report
Summary at its Campus Comparison anchor, initially removing campus restrictions
while retaining period and other report filters. The existing detail table remains.

Director comparison include/exclude choices moved from More Filters into the
report chart panel: four standard visible rows with native vertical scrolling,
Apply Comparison anchored to that panel, and a comparison-only reset. As explicitly
selected, the primary Campus dropdown stays above and its restriction is named
inside the panel. Whole-report/export filtering, Coordinator campus scope, annual
KPI calculations, routes and unrelated charts remain. Other report tabs link back
to comparison; native hidden parameters preserve applied scope between forms.

Both staff Overviews and shared report attendance panels now use donuts with
centered totals and server-provided rounded shares. Exact four-group PSU/external
tables, zero groups, empty/failure states and print values remain. PDF/Excel chart
formats and CSV contents stay unchanged. Help/tour and focused assertions updated.

Verification: **51 focused regressions and 53 synthetic browser groups passed**,
covering both roles, 1440/1024/768/390/320px, anchored navigation and filtering,
four-row scrolling, keyboard/focus, 200% text, donut totals/shares, single/empty
data, record tabs, exports/print and no-JavaScript/Plotly-failure fallbacks. Build,
131-template parse, JS syntax, contrast and diff checks passed. Details, critique,
gate, evidence paths, limitations and rollback: `docs/qa/CAMPUS_COMPARISON_DONUTS.md`.

No full-suite, operational/MySQL, physical-device or manual screen-reader claim.
At implementation completion there was no commit, push, deployment, operational
data, schema or dependency change.
The previous audit fixes remain deferred. Existing SQL/guide/test and its handoff,
DOCX, output and tmp are preserved separately.

The user subsequently authorized publishing this UI change to both
`origin/codex/ui-workflow-overhaul` and `thesis/codex/ui-workflow-overhaul`.
Both remote heads were verified at `4a68c00` before publication. Include the UI,
generated CSS, tests, browser checks, QA notes and this entry; exclude the unrelated
SQL update/guide/test and its handoff entry, DOCX, output and tmp. No deployment
or operational database change is authorized by this publication.

## Current handoff: Dashboard and Report Visualizations, 22 November 2026

Implemented the approved plan locally on `codex/ui-workflow-overhaul`. Both staff
Overviews now show delivery and sex-disaggregated verified attendance; Summary,
Participation Records, and Combined Activity Reports share the same breakdown.
Director Campus Comparison starts with sorted bars; Expand Campus Details opens
the complete existing annual/evidence table and its links. Existing five KPIs,
Coordinator schedule/actions, annual scopes, follow-ups, routes and drafts remain.

Recorded Sex now explicitly includes PSU and external participants, as approved.
Affiliation remains account-only. Four groups keep missing sex separate from
Prefer Not to Say. Confirmed/completed registrations with recorded presence at
approved, conducted activities contribute; repeated attendance counts per activity.
System defaults and unrecorded attendance never verify presence. Batched per-event
counts aggregate before pagination and match the scoped headline and exports.

CSV appends four verified-sex columns; Excel adds matching activity columns and a
Verified Attendance by Sex sheet/chart; PDF adds a chart/table/total section.
Native disclosures, visible exact values, Plotly-failure/no-JavaScript fallbacks,
responsive chart resizing, print expansion/restoration, and Help/tour text updated.
No new endpoint, schema, dependency, attendance-policy activation or operational
database change. Existing unrelated SQL/guide/test, DOCX, output and tmp preserved.

Verification: **116 regression cases passed** (verified-sex, attendance repairs,
year demo, Help, workspace permissions/drafts/exports), plus an initial **21**
Overview/report-journey cases (overlapping), and **one final export follow-up** after
label/Excel-chart refinement. **52 feature browser groups and 27 existing staff
groups passed** on synthetic in-memory SQLite. Build, 131-template parsing, changed
syntax, contrast and whitespace checks passed. New PDF section and print values
were rendered/reviewed; the native campus disclosure prints its rows and restores
closed state. See `docs/qa/DASHBOARD_REPORT_VISUALIZATIONS.md` for critique, audit,
Antislop gate, evidence paths, limitations and rollback.

No full-suite, operational/MySQL, physical-device, manual screen-reader, native
Excel-rendering, or Safari/Firefox claim. Source was local/uncommitted at
implementation completion; no deployment. No database rollback is required.

The user subsequently authorized committing and pushing this dashboard/report
change to both `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. Both remote heads were verified at `db4b20a`
before publication. Include this entry, implementation, generated CSS, tests,
browser scripts and QA notes. The separate SQL update/guide/test and its handoff
entry, DOCX, output and tmp remain local and outside this publication.

## Branch publication authorization, 22 November 2026

The user requested publishing the completed Activity and Panel Refinement Repairs
to both repository branches: `origin/codex/ui-workflow-overhaul` and
`thesis/codex/ui-workflow-overhaul`. Both remote heads were verified at `03f8fe8`
before publication. Include the repair source, built CSS, tests and QA notes.
Exclude the unrelated documentation DOCX, `output/`, and `tmp/`.
The implementation-time local-only notes below remain historical snapshots.
This authorization does not activate the attendance policy, change operational
data, publish main, or deploy the app.

## Current handoff: Activity and Panel Refinement Repairs, 21 November 2026

Implemented the approved combined regression/refinement plan locally on
`codex/ui-workflow-overhaul`, based on `03f8fe8`. This entry supersedes older
implementation-status claims for these controls; historical evidence remains below.
No commit, push, deployment, dependencies, migration, or operational data changes.
The unrelated documentation DOCX, `output/`, and `tmp/` were preserved.

Shared PHT date/time dialog now serves full proposal creation, legacy saved drafts,
and Edit Activity, with native fallback and restored canonical values. Removed the
required temporary-date blocker. Required/conditional markers, accessible errors,
collapsible section states, current-step Continue validation, and incomplete Save
Draft/back/row actions added. Existing four routes, proposal capture/source review,
budget precision, agency return flow, policies, permissions, and lifecycle locks remain.

Total Participant Target retains its original calculation. Optional Expected Partner
Participants refers to the selected primary agency (legacy MOA partner), is validated,
and uses existing audience JSON plus the publishing snapshot. Conducting Department
uses campus choices independently from notification departments. Overview removes
the completed-event correction action while retaining an explanation; other links
say View Activity Report. Annual Plans uses View {Campus} Annual Evidence with
trusted scope/year instead of a misleading Back link.

Attendance defaults are implemented as labelled derived state, never inserted
evidence: confirmed/completed internal/external registrations missing attendance
after an approved event ends strictly after a configured activation timestamp.
Recorded values win; historical/unknown-end/cancelled/pending cases are excluded.
Roster filters, counts, workspace and legacy reports/exports share the policy.
Only recorded presence verifies participation. `ATTENDANCE_DEFAULTS_EFFECTIVE_FROM`
must be an ISO timestamp with an explicit timezone; unset disables the policy.
The actual environment was not changed. No schema change is needed for this pass.

Verification: 89 proposal/workspace/attendance regression cases and 67 final
acceptance/activity/proposal/UI/help/catalogue cases passed (overlapping runs).
17 new acceptance cases plus four activity cases passed again after export cleanup.
60 viewport/interaction browser groups plus a subsequent 25-group interaction run
passed. Build, 131-template parse, changed syntax and diff checks passed.
An expanded old reporting class stopped at an existing `/analytics` 302-versus-200
expectation; the baseline already redirects that route. No full-suite/MySQL/manual
screen-reader/physical-device claim. Detailed findings, verification and rollback:
`docs/qa/UI_REFINEMENT_REPAIRS.md`.
Six supported legacy export checks also passed; two old admin-fixture export tests
fail because the baseline role enum already removed admin in favor of Director.

Fresh isolated preview: `http://127.0.0.1:5003/workspace/create/1`.
Coordinator: `coordinator@proposal.example` / `password`.
Restart: `.venv/Scripts/python.exe scripts/qa_proposal_record.py --serve --port 5003`.
Synthetic in-memory data resets on restart. Existing private previews are separate.
The operational attendance policy remains off until an authorized rollout timestamp
is configured. Extraction limitations (scans/ambiguity/manual review) are unchanged.

## Branch publication authorization, 21 November 2026

The user requested pushing the latest fixes to the current branch. This revision
contains the proposal capture/activity/agency implementation, tests, build output,
and QA documentation. Publish to the configured tracking branch,
`origin/codex/ui-workflow-overhaul`; main and deployment remain outside scope.
The existing local dashboard/recommendation commit `f3be6da` is also ahead of origin.
The local/uncommitted notes below describe the implementation-time snapshot.
Generated sample proposals, unrelated DOCX, `output/`, `tmp/`, databases/uploads,
and private QA artifacts are excluded. No operational migration is authorized.

## Current handoff: Proposal Capture and Agency Setup, 21 November 2026

Implemented the approved combined full-proposal and upload-to-form plan. Readable
PSU PDF/DOCX values and identifiable tables fill new creation drafts locally, with
initial capture/source states, manual completion, replacement comparison, and explicit
review before publication. The actual blank reference yields no authored values.
Full sections I–XVIII, bounded repeatable rows, exact PHP budget totals, separate
beneficiary/volunteer/capacity/report targets, and staff-only proposal snapshots added.

Agency contacts remain reusable/campus-scoped. New proposal → Partners → Add Agency →
Use This Agency returns with the draft retained. One primary partner, existing MOA /
renewal / new / none, activity-specific roles/duration, and private draft agreements.
Draft agreements never become signed MOAs or alter report calculations. Existing
MOA start-date checks, routes, policies, notifications, covers, and calculations remain.
Unversioned drafts retain the old path and may explicitly upgrade without losing input.

Additive `activity_proposals` table has an explicit exact-target, dry-run migration.
Normal development startup excludes it; production startup remains non-migrating.
Only disposable SQLite migration/rollback tests were run. No operational database or
existing private-preview migration, new dependencies, commits, pushes, or deployment.

Final: **20 focused tests passed**, **50 Chromium groups passed**, Tailwind,
130-template parsing, changed syntax/contrast/diff checks passed. A broader run had
122 passing cases and one missing-Help-link failure; that failure was fixed and
verified in the final focused run. No full-suite/MySQL/manual-screen-reader/physical
claim. Analysis, critique, preservation, evidence, migration and rollback:
`docs/qa/PROPOSAL_CAPTURE_REMAKE.md`.

Review the separate synthetic in-memory preview at `http://127.0.0.1:5002/workspace/create/1`.
Coordinator: `coordinator@proposal.example` / `password` (Director/Volunteer equivalents
in the QA report). Restart with `.venv/Scripts/python.exe scripts/qa_proposal_record.py --serve`;
its synthetic database resets when stopped. Port 5000's private data/drafts/uploads
were preserved. Files remain local/uncommitted on `codex/ui-workflow-overhaul`.

Remaining limitation: no completed real proposal was supplied. Capture is conservative;
ambiguous PDF columns, scans/handwriting and missing values require manual completion.
No OCR, electronic approvals/signatures, generated documents, or multiple partners.
Current user's skill responsibilities and during-work Antislop choice remain active.

## Current UI/UX Skills and Working Order — 16 November 2026

UI/UX Pro Max is the primary skill for UX structure, interaction and design decisions.
Frontend Design must also be applied for visual redesign, layout, component styling,
animation or frontend aesthetics; use both for combined UX/visual tasks. Do not invoke
Frontend Design for backend-only tasks. Read relevant .md instructions before frontend
work. Follow **analyze → design → implement → test**, completing each phase in order.

Retain PSU identity, routes, backend business rules and design consistency. Supporting
skills actually used in the profile pass: Ponytail full; antislop core/UI/human/mobile
during work (existing session choice); Webapp Testing; current Web Design Guidelines
audit. Existing Tailwind tokens/components retained. Older skill choices below are
dated evidence and do not override the user's current primary/design requirements.

## Current handoff: Full-Year Report Demo, 17 November 2026

Implemented the separate synthetic January–December 2025 report demonstration.
Open `http://127.0.0.1:5001/demo`; the original preview remains on 5000. The demo
does not copy, read, migrate, or seed operational databases. Source remains local
on `codex/ui-workflow-overhaul`; no commit/push/deployment in this pass.

Run `.venv/Scripts/python.exe scripts/report_demo.py --serve` (or `--dry-run`).
Only `.sqlite` targets under `.qa-report-year-temp` are accepted; marked existing
fixtures rerun without resetting records. Local credentials and manifest sit next
to `annual-reports-2025.sqlite`; all generated data/files are ignored by Git.
Demo accounts: `director@psu.edu`, `coordinator@psu.edu`, `student@psu.edu`, all using
`password` per user request. Details are also in `annual-reports-2025-credentials.json`.
These addresses identify fictional local accounts; operational accounts are unchanged.
Renamed the three existing demo accounts in place, preserving IDs and report data;
updated fresh seeds and browser checks. All 24 demo tests passed after the change.

216 activities; 450 volunteer accounts; 180 named external people; 8,342 registrations;
5,984 recorded present; 27 separate historical records. All twelve months and nine
campuses populated. Campus annual rollup: 8/36 achieved, 16 pending. University
targets stay separate: AOP 2/3 achieved; supported activity cohort explicitly linked.
Calculated charts, detail records, recognition and profile insights reuse services.
Canonical and legacy report downloads are labelled synthetic within the demo only.

Verification: **29 focused/existing report tests, 65 Chromium groups**, Tailwind,
126-template parse, Python compilation and whitespace checks passed. Existing
Matplotlib deprecation warnings only. No full-suite/MySQL, physical-device,
manual screen-reader, actual toolbar-zoom or page-by-page export visual audit claim.
Screenshots: `.qa-report-year-temp/screenshots/`. Full coverage, commands,
limitations, skills and scoped rollback: `docs/qa/REPORT_YEAR_DEMO.md`.

## Current handoff: Director Documents, 16 November 2026

Completed analyze → design → implement → test for read-only Director documents.
Director activity workspaces now have Documents and a single prominent Approved
Proposal section above the long description. Proposal filename/download and View
All Documents reuse existing protected routes. Supporting evidence is paginated.
No Director announcement queries, draft Resume queries, upload/publish/discard
controls or mutation permissions. Requests for announcement view show Documents.
Coordinator scope, workflows and private downloads remain intact.

34 focused cases passed (8 new Director cases + 26 existing document/update cases),
including real Coordinator publication then exact Director proposal downloads in
two campuses, unfinished-draft isolation, denied forged writes and no history queries.
18 final Chromium groups passed across 320–1440px, landscape, 200% text/keyboard,
pagination, Help/Back, two-campus downloads and print. Build, 124 templates and
current UI audit gates passed. No full-suite/physical/manual-screen-reader claim.
Evidence/design/preservation/rollback: `docs/qa/DIRECTOR_DOCUMENTS.md`.

Preview refreshed at `http://127.0.0.1:5000/`; existing activity 7 Documents checked
for all three roles (Director/Coordinator 200, Volunteer 403). Data/uploads retained;
test publication isolated. Work local/uncommitted on `codex/ui-workflow-overhaul`;
no migrations, new dependencies, commits, pushes or deployment. Established UI/UX
Pro Max + Frontend Design and supporting skills applied during work. Next: review
Director Activities → activity → Documents and the proposal download.

## Current handoff: Activity Documents and Announcements, 16 November 2026

Completed analyze → design → implement → test. Documents and Updates now has separate
paginated Documents/Announcements views and connected Upload Evidence/Compose screens.
New GET/POST routes reuse existing guarded coordinator writes. Private downloads,
recipient query, schedule/lifecycle behavior and legacy POSTs are preserved. Inline
preview is escaped; recipient rules and Schedule Notice limitations are visible.

Separate canonical drafts and authorized legacy Resume are supported. Submission
consumes only its half of a combined legacy draft, atomically with the main commit.
Invalid staged replacements retain prior valid attachments. Failed final uploads
roll back and clean only the new UUID file. Other drafts/consent/password exclusions
remain intact. Shared legacy Discard explicitly warns that both parts are removed.
Page-specific focus handling keeps enlarged-text controls visible under the shell.

26 new cases plus 7 existing focused regressions passed (33 total across runs);
34 final Chromium groups passed, including 320–1440px, landscape, 200% text/keyboard,
no-JavaScript saves, failed draft saves, restoration, duplicates and private downloads.
Build, 124 templates, syntax/contrast/whitespace and current UI audit gates passed.
No full-suite, physical-device or manual screen-reader claim. Evidence, preservation,
design and rollback: `docs/qa/DOCUMENTS_ANNOUNCEMENTS.md`.

Private preview refreshed at `http://127.0.0.1:5000/`; activity 7's four document
screens and new Help article verified. Operational data/uploads retained; fixtures
isolated. Local/uncommitted on `codex/ui-workflow-overhaul`; no migrations, new
libraries, commits, pushes or deployment. UI/UX Pro Max primary + Frontend Design
composition and established supporting skills during work. Next: review Documents,
announcement history, an upload draft and a restored compose preview.

## Current handoff: Attendance and Participant Rosters, 16 November 2026

Completed analyze → design → implement → test for Coordinator rosters and staff
registration records. Reused activity identity/navigation, replaced stacked panels
with responsive labelled rosters, explicit recording deadlines and one page save.
Unrecorded/Attending/Not Attended/Excused remain distinct. Locked schedules show
text and report/correction guidance. Director registration access is preserved.

Added Coordinator/campus-owned GET/POST `/workspace/activities/<id>/external/new`
using the same external write handler/parser; legacy POSTs remain. Dedicated input
retains ordinary values and linked validation errors; expiry rejects all writes
and retains typed names for recovery. Existing CSV rules/mark-attending option,
transaction checks and attendance boundaries preserved. Search/page/return context
is retained. The existing unsaved script now serves active rosters and entry;
attendance/entry are explicit-save forms, excluded from generic draft autosave.

21 new acceptance cases and 49 existing workspace cases passed across focused runs;
37 final Chromium groups passed, including 320–1440px, landscape, 200% text/long
names, focus, no-JavaScript saves, validation and all schedule locks. Build, 122
templates, syntax/contrast/whitespace and current UI audit gates passed. Existing
plotting deprecation warnings remain. No full-suite/physical/manual-screen-reader
claim. Analysis, design, coverage, evidence and rollback: `docs/qa/ATTENDANCE_ROSTERS.md`.

Preview refreshed at `http://127.0.0.1:5000/`; four roster screens verified against
existing Coordinator activity 7. Private data/uploads retained, fixtures isolated.
Local/uncommitted on `codex/ui-workflow-overhaul`; no migrations, new libraries,
operational data changes, commit/push/deploy. UI/UX Pro Max primary + Frontend Design
composition, with established supporting skills during work. Next: review an ongoing
activity's two rosters, dedicated entry and ended read-only presentation.

## Current handoff: Notifications and Saved Drafts, 16 November 2026

Completed analyze → design → implement → test for both supporting workspaces.
Notifications now uses a divided list, explicit Read/Unread labels, All/Unread URL
views, retained/clamped page context after read actions and matching header counts.
Existing ownership, CSRF, guidance decoder and native POST actions remain intact.
Action forms opt out of autosave. Drafts has clear labels, aligned Resume/Discard,
native confirmation, pending guard and accessible failure/retry. Existing draft
keys, resume/upload behavior and user/campus isolation retained. Both screens have
Philippine-time timestamps, connected Help and useful empty/no-JavaScript states.

34 focused regressions and 54 final Chromium groups passed across all three roles,
320–1440px, landscape, 200% text, focus, no-JavaScript, discard retry and print.
Build, 120 templates, script/Python checks, contrast, guidelines and antislop gates
passed. Four older prescriptive-guidance failures are recorded separately (removed
Admin enum/legacy route and reminder fixture expectations); no full-suite claim.

Analysis, wireframes, preservation checklist, evidence, limits and scoped rollback:
`docs/qa/NOTIFICATIONS_DRAFTS.md`. Before/after screenshots and browser JSON under
`.qa-overhaul-temp/notifications-drafts/`. UI/UX Pro Max primary + Frontend Design
visuals; Ponytail full and existing accessibility/audit skills applied during work.

Private preview restarted at `http://127.0.0.1:5000/`; verified both screens with
all three preview roles. Private data/uploads retained, test fixtures isolated.
Local/uncommitted on `codex/ui-workflow-overhaul`; no migrations, new dependencies,
operational data changes, commits, pushes or deployment. Next: review Notifications
and Saved Drafts in each role. Preserve all earlier work and unrelated files.

## Current handoff: Refined Navy Sidebar, 16 November 2026

Applied approved shared navy sidebar to all roles: white selected row/navy text, gold
accent, consistent 22px icons, quieter inactive/group text, balanced brand and grid
account footer with readable names/campuses and separate native Log Out action.
Consolidated earlier sizing overrides; 240px width/desktop offsets and drawer script
preserved. Single scroll region, safe-area spacing and enlarged-phone width clamp.
About helper/presentation mapping updated; its existing public destination retained.

10 navigation/CSRF tests and 33 Chromium groups passed, including all roles/sizes,
short-height keyboard reachability, focus trap/Escape, outside tap, 200% text/long
labels, selected hover, offsets, public links and logout. Build, 119 templates, diff,
contrast and current guidelines/antislop audit passed. No physical/screen-reader or
full-suite claim. Evidence/design/rollback: `docs/qa/REFINED_SIDEBAR.md`.

Private preview refreshed at `http://127.0.0.1:5000/`. Local/uncommitted on
`codex/ui-workflow-overhaul`; no route/business-logic/schema/data/dependency changes,
commit/push/deploy. Preserve all earlier work and unrelated files. Next: review each
role's desktop/sidebar and phone drawer. Current skill/workflow requirements above apply.

## Current handoff: Volunteer Profile Workspace, 16 November 2026

Completed the approved four-phase profile redesign: compact common identity, desktop
left section navigation, wrapping phone navigation, independent native account rows,
photo preview, selected counts, linked preference errors, and consistent milestone
workspace. Existing section URLs, forms, campus/security rules, archived choices,
uploads, recommendations, measures and registration destinations preserved.

User explicitly authorized one minimal backend exception after browser testing found
an existing post-save campus draft-cleanup error. Cleanup now matches the user's
submitted draft against its trusted previous campus, preserving other drafts/access
checks. Isolation regression passes. No API, model, migration or calculation change.

Evidence: 51 focused profile/account/archive cases passed; follow-up 42 account/
workspace cases passed (overlapping runs). 16 profile Chromium groups passed. Build,
119 templates, syntax/diff/contrast and current UI audit passed. Old profile tests now
exercise the correct connected sections/registration details; supported role coverage
preserved. No full historical-suite/physical-device/manual screen-reader claim.

Analysis, design, feature checklist, artifacts, exception, limits and scoped rollback:
`docs/qa/PROFILE_WORKSPACE.md`. Preview refreshed at `http://127.0.0.1:5000/profile`;
Volunteer login remains `student@psu.edu` / `password`. All work local/uncommitted on
`codex/ui-workflow-overhaul`; no push, deploy or operational database changes. Preserve
all earlier passes/private data and unrelated DOCX. Next: review the three profile views.

## Current handoff: Director Catalogue Management, 16 November 2026

Added Management → Skills and Activity Categories with tabs, literal search, pagination,
skill-to-interest forms, usage counts and Archive/Restore. General protected. Legacy
category links redirect; old delete endpoint archives without reassigning events.
Database mapping/active choices feed signup, profile and activity selectors. Existing
archives can be retained in edits; forged new archive assignments rejected; drafts
explain unavailable choices. Help/nav updated. No rename or Interest CRUD introduced.

Explicit migration adds two flags, interest-skill mapping and one-time backfill marker.
Backed up and upgraded only the private preview after dry-run, repeated upgrade and
backup-restore rehearsal. Existing data/relationships matched. Production migration
and publish remain separate. `docs/qa/SKILLS_CATEGORIES.md` gives commands/rollback.

Verification: 34 auth/signup/catalogue cases, 11 catalogue/workflow cases, 7 activity
cases and 10 legacy/profile follow-up cases passed across overlapping runs; 11 catalogue
and 15 signup browser groups passed. Build, 119 templates, syntax/diff checks passed.
Six old profile-repair layout/Admin-enum tests remain documented; no full-suite claim.
SQLite migration verified; MySQL runtime and physical/screen-reader checks not performed.

Preview refreshed at `http://127.0.0.1:5000/workspace/catalogue`. Director login remains
`director@psu.edu` / `password`. Private uploads/mail protections retained. Local and
uncommitted on `codex/ui-workflow-overhaul`, no commit/push/deploy. Preserve all earlier
working changes and unrelated DOCX. Backup/evidence under `.qa-overhaul-temp/catalogue/`.

## Current handoff: Compact Signup Footer, 16 November 2026

Added PSU identity plus About Us and Help and Guides beneath both signup steps. Thin
divider, natural wrapping, 44px links and no fixed positioning. Sign In unchanged.
Build, 117 templates and 15 Chromium groups passed, including footer links/layouts.
Phone screenshot inspected; current guideline/antislop audit passed. Evidence/rollback:
`docs/qa/SIGNUP_ONBOARDING.md`. Private preview refreshed; all changes local/uncommitted.

## Current handoff: Signup Actions and Categories, 16 November 2026

Removed the interests/skills review panel as requested. Back to Interests and Skills
now sits left and Create Account right in the final desktop action row; phones stack.
Public signup offers Student/Faculty/Staff only, with server rejection of External
submissions and required PSU ID/affiliation. Existing accounts/external attendance
workflows unchanged. Drafts and step navigation preserved, including old category drafts.

10 focused tests, browser signup checks, build, 117 templates, syntax/diff checks and
current UI audit passed. Evidence and scoped rollback in `docs/qa/SIGNUP_ONBOARDING.md`.
Preview refreshed at `http://127.0.0.1:5000/auth/register`; private data/mail protections
retained. Local/uncommitted, no push/deployment. Earlier descriptions of external public
signup and the named summary are superseded. Physical/screen-reader limits unchanged.

## Current handoff: Two-Step Signup Workspace, 16 November 2026

Redesigned interests/skills and account creation using a centered 960px workspace,
visible step progress, compact choice rows and grouped two-column desktop fields.
Phone layouts stack deliberately. Selected interests reveal mapped skills; Step 2
shows selected names, dynamic category requirements, campus-dependent affiliations,
integrated password toggles and readable policy controls. Obsolete Admin copy removed.

Ordinary fields/preferences restore in the browser tab; POST values take precedence.
No passwords, consent or tokens stored. Existing signup draft key/success cleanup
retained; storage failures now visible. No-JS choices, campus options and complete
registration verified. Existing routes/server auth policy/role assignment unchanged.

Evidence: combined 42 focused regressions passed (2 unrelated casing assertions
excluded), follow-up 10 signup cases passed with overlap; 14 Chromium groups passed.
Build, 117 templates, script syntax, contrast and diff checks passed. Fixed enlarged-
text overflow found during QA. See `docs/qa/SIGNUP_ONBOARDING.md` for full analysis,
preservation, screenshots, current guideline audit, limitations and scoped rollback.

Preview refreshed at `http://127.0.0.1:5000/auth/interests`; private data/uploads and
suppressed mail retained. All work local/uncommitted on `codex/ui-workflow-overhaul`.
No commit/push/deployment. Next: review both signup steps on desktop/phone. Preserve
all earlier local passes and unrelated DOCX. No physical/manual screen-reader claim.

## Current handoff: Full-Height PSU Sign In, 15 November 2026

Replaced the compact photo/form card with the approved edge-to-edge 50/50 desktop
layout. Navigation and flash messages now sit in the white workspace; below 1024px
the image is hidden. Integrated password toggle, identifier hint and error recovery
link. Existing auth, CSRF, safe-next, password exclusion, consent and reactivation
behavior retained. Default auth-base blocks preserve other auth screens.

Verification: build, 116 templates, diff check, measured contrast, 31 focused tests
and 17 Chromium groups passed. Four unrelated legacy assertions remain excluded.
Desktop/mobile before-after screenshots inspected. Full evidence, feature preservation,
audit, limitations and scoped rollback: `docs/qa/LOGIN_FULL_HEIGHT.md`.

Preview refreshed at `http://127.0.0.1:5000/auth/login`, with private data/uploads and
suppressed mail. Work local/uncommitted on `codex/ui-workflow-overhaul`; no push or
deployment. No physical-device/manual screen-reader/actual toolbar zoom claim.
Next: user review of the full-height desktop and compact phone Sign In.

## Current handoff: Compact Photo-Split Sign In, 15 November 2026

Implemented unified 45/55 desktop photo/form frame with existing PSU photography,
focused Sign In copy and compact phone/tablet form. Login-only body/style hooks leave
other auth layouts intact. Preserved fields, autocomplete, CSRF, safe-next, throttling,
password visibility, error focus, role redirects and no-JS reactivation. Updated
reactivation wording to Director, including the success message; no auth policy changes.

Verification: 31 focused authentication/recovery cases passed, four unrelated legacy
password-policy/copy assertions deselected and documented; six auth JS tests passed;
14 Chromium groups passed. Build, 115 templates and diff checks passed. Desktop/phone,
landscape, 200% text, all-role email/ID login, blank passwords after errors, Escape/focus,
no-JS and duplicate reactivation checked. Current guidelines audit: no in-scope findings.
No physical-device/manual screen-reader or complete historical-suite claim.

Design, evidence, limitations and scoped rollback: `docs/qa/LOGIN_PHOTO_SPLIT.md`.
Screenshots: `.qa-overhaul-temp/login-photo-split/{before,after}/`. Preview refreshed at
`http://127.0.0.1:5000/auth/login`; private data/uploads retained, mail suppressed.
All work remains local/uncommitted on `codex/ui-workflow-overhaul`; no push/deployment.
Preserve all prior passes and unrelated DOCX. Next: user review of desktop/phone Sign In.

## Current handoff: Unified Navy Landing Footer, 15 November 2026

Follow-up: compacted after user feedback. Desktop height 373px → 225px (~40% shorter),
with wrapped inline links, smaller spacing/logo and the redundant description removed.
All links and 44px targets remain. Existing 12-group landing browser pass/build/diff
checks passed; evidence under `.qa-overhaul-temp/landing-footer-compact/after/`.

Replaced the landing's separate Help strip and white footer with one navy section:
PSU identity, Explore links and integrated Help, then dynamic-year/Back to Top row.
One Help-directory link plus direct public-safe guidance articles. Back to Top is
native and focuses navigation without JavaScript. Other public/auth/role footers and
the restored landing/carousel remain unchanged.

Design/evidence/audit/rollback: `docs/qa/LANDING_FOOTER.md`. 21 footer/landing tests,
12 Chromium groups, 115 templates/build/diff and contrast checks passed. Before/after
footer captures under `.qa-overhaul-temp/landing-footer/`. No physical/manual
screen-reader testing or full historical-suite claim.

Preview refreshed at `http://127.0.0.1:5000/`; private data/uploads retained, mail
suppressed. Next: review desktop/phone footer and links. Changes stay local and
uncommitted/unpushed. Preserve every earlier UI pass when rolling back this footer.

## Current handoff: Restored Carousel Landing, 15 November 2026

Restored the user-selected pre-overhaul photo-carousel composition using the remade
landing page's wording and current data/links. Five existing photos, full-width hero,
feature rhythm, horizontal activity cards, historical band, completed stories and
dark Help band now use scoped compiled Tailwind. Root-route queries are unchanged.
No old direct-join controls, obsolete copy, audited/year claims or legacy stylesheets.

Six-second photo rotation has pause/resume, manual controls, keyboard/reduced-motion/
hidden-page handling, deferred secondary photographs and a usable no-JS fallback.
Current conditional Dashboard/Sign In and Become a Volunteer behavior remain. The
refined signed-in header and role-based Help center are preserved.

Analysis/copy mapping/audit/screenshots/verification/rollback:
`docs/qa/LANDING_RESTORATION.md`. Evidence: 15 focused cases, 11 Chromium groups,
115 templates, build/script/diff/contrast passed. Before/after artifacts under
`.qa-overhaul-temp/landing-restoration/`. Full historical suite and physical/manual
screen-reader checks were not performed; older homepage assertions are documented.

Preview RUNNING at `http://127.0.0.1:5000/`, retaining existing private data/uploads and
suppressed mail. Public and three-role live smoke passed. Next: visual review of the
restored desktop/phone landing and carousel. Work stays local/uncommitted/unpushed;
preserve all earlier UI passes and unrelated files. No new dependency/schema action.

## Current handoff: Refined White Header, 15 November 2026

Implemented locally on `codex/ui-workflow-overhaul`, preserving all earlier uncommitted
work. Signed-in header now has larger navy page identity, a short gold rule, clearer
context, coordinated soft-blue controls and a desktop Notifications label. Phone
controls remain accessible icon buttons. Existing header actions/extension blocks,
unread count, sticky offsets, drawers/dialogs and print behavior are preserved.

Evidence/design/audit/rollback: `docs/qa/REFINED_WHITE_HEADER.md`. Before/after captures
under `.qa-overhaul-temp/refined-header/`: 30 browser groups, 16 focused regressions,
115 templates, build/script/diff and contrast checks passed. Includes long labels,
unread badge, extra actions and 200% fixtures. No physical-device/screen-reader session.

Private preview refreshed at `http://127.0.0.1:5000`. Existing credentials below remain
valid (password `password`); data/uploads retained and mail suppressed. Next: local
visual review on desktop and phone. No new features, dependencies, migrations, commits,
pushes or production actions. Keep rollback scoped to this header presentation pass.

## Current handoff: Sticky Header and Help Center, 15 November 2026

Implemented locally on `codex/ui-workflow-overhaul`, preserving prior uncommitted
Accounts/Imports and Partners/MOAs changes. Signed-in headers now remain sticky below
drawers/dialogs, with ResizeObserver-based offsets for anchors and validation focus.
Public/auth headers are unchanged. Print hides the application header.

Help now retains the signed-in application shell and selected navigation. A reviewed
25-topic source catalog provides role-first directories, literal search, focused
articles, role-filtered actions/related topics, preserved q/Back, guide replay and
task-specific info-tip links. Public topics remain accessible. The obsolete unused
Help template with outdated attendance/cancellation instructions was removed.

Evidence, source/design findings, content coverage, before/after screenshots, audit,
limitations and scoped rollback: `docs/qa/HELP_STICKY_HEADER.md`. Final Help tests:
16 passed. Session/UI regressions: 25 passed plus one old removed-Admin-enum fixture
failure before application logic. Chromium: 27 groups; 115 templates/build/script/
diff/contrast checks passed. No physical-device/manual screen-reader testing.

Private preview RUNNING at `http://127.0.0.1:5000`; existing data/uploads retained and
mail suppressed. Three-role login/Help/article smoke passed. Credentials below remain
valid, all password `password`. Next: review Help for each role and sticky behavior
on long pages. No new dependencies, migrations, production changes, commits or pushes.

## Current handoff: Partners and MOAs, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul`, preserving the uncommitted
Accounts/Imports work below. Partners now has dedicated agency create/edit, agency
record, Add MOA and agreement-detail screens. Existing legacy POST and protected
download URLs remain. Coordinator-only, own-campus permissions are unchanged.

Activity creation now saves before opening Partners. In explicit creation context,
Use This MOA validates the saved start date and merges only agreement_id into the
existing draft, preserving uploads and other input. Current validity is separate from
activity applicability. Old URL-key drafts resume through new forms, including uploads.

Analysis, wireframes, feature preservation, screenshots, tests, current-guidelines and
antislop gate, limitations and scoped rollback: `docs/qa/PARTNERS_MOA_JOURNEY.md`.
Evidence: 23 focused partner cases, 51 workspace/search/submit regressions, two existing
account-form cases; 34 partner and 60 account/import Chromium groups; 116 templates,
build/script/diff/contrast checks. Existing plotting warnings and historical stale
tests remain documented. No production/migration/library/commit/push actions.

Private preview RUNNING at `http://127.0.0.1:5000`, retaining existing private data,
uploads and suppressed mail. Coordinator `coordinator@psu.edu` / `password` opens
Partners. All three role logins passed. Next: review agency records and the complete
Create Activity → Partners → Use This MOA return path. Preserve unrelated files and
the prior Accounts/Imports changes when rolling back this pass.

## Current handoff: Accounts and Imports, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul` after published baseline
`b76a620ede55835371c021d325cd7812e615a6fa`. This pass is uncommitted/unpushed;
the earlier publication instruction below describes that earlier snapshot.

Management is grouped into Accounts, Data and Configuration. Account lists lead to
dedicated User Record, Edit Account and Reset Password screens. Ordinary drafts,
submitted validation values, filtered return paths and account protections remain;
passwords never become drafts. Existing eligible deletion now handles reset tokens.

All three imports use Upload → resumable/paginated Review → explicit full-file Confirm,
with replacement/discard, private integrity/owner checks, existing importer semantics,
and truthful source-row versus entity-count explanations. User stages remain hashed.

Analysis, wireframes, preservation, QA, current-guidelines/antislop audit, screenshots,
limitations and rollback: `docs/qa/ACCOUNTS_IMPORTS_DESIGN.md`. Evidence: 27 account/import
and historical tests, 50 workspace/annual-import regressions, two filter/casing checks,
60 Chromium groups, 112 compiled templates, build/script/contrast checks. Old account
tests still use the removed Admin enum role and fail before routes; documented separately.

Private preview RUNNING at `http://127.0.0.1:5000`, using existing preview data/uploads
and suppressed mail. Director `director@psu.edu`, Coordinator `coordinator@psu.edu`,
Volunteer `student@psu.edu`, all password `password`. Three-role login smoke passed.
Next: local review of Management → User Accounts and Import Data. No new schema,
libraries, production changes, migrations, commits or pushes. Preserve the unrelated DOCX.

## Branch publication instruction: 14 November 2026

The user authorized committing and pushing the accumulated implementation to
`codex/ui-workflow-overhaul` on both `origin` (Xed-stack/Psu_VolunteerHub) and
`thesis` (arlrom003/PSU-Volunteer-Hub). Earlier local-only/no-push notes below
describe the boundaries of those implementation passes. Main and deployment
branches remain outside this publication action. The unrelated DOCX, local
databases/uploads, preview files and ignored QA artifacts are excluded.

## Current handoff: Simplified Activity Forms, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul`. Cover upload is visible in
Activity Details (step 2), not a disclosure. Custom event agreement/NDA and Specific
Volunteers controls are removed from Create/Edit/review. New activities use the
published default agreement and department targeting; existing activity consent,
versions, acceptances and historical audience data remain untouched. Scoped draft
cleanup ignores obsolete fields while retaining ordinary values and upload metadata.

Departments in creation and Skills/SDGs in creation/edit now use native checkbox
panels with button/Enter filtering, selected summaries/removal, clear, bounded lists,
44px rows and no-JS fallback. Empty selections survive validation/refresh. Edit uses
catalogue records directly, including skill names containing commas. A browser-found
clean-draft submit retry issue was fixed by deferring requestSubmit to the next task.

Analysis, wireframes, preservation, implementation, test evidence, audit and rollback:
`docs/qa/ACTIVITY_FORM_SIMPLIFICATION.md`. Completed overlapping evidence: 17 focused
pytest cases; six final cases; 50 workflow/registration cases passing before an old
registration-redirect assertion failed; 30 final form and 23 existing polish browser
check groups. Build, scripts, templates, source/contrast checks and three-role local
login smoke passed. The historical redirect assertion and plotting warnings remain
documented; do not claim the full historical suite passed.

Preview is RUNNING at `http://127.0.0.1:5000`, reusing the existing private database
and uploads without reseeding and with mail suppressed. Sign in again after restart.
Fresh fixture before/after, selected/mobile/200% and live screenshots are under
`.qa-overhaul-temp/activity-forms/`. Prior stopped-preview notes below are history.
No commit/push/deploy, schema/new dependency/imagery or unrelated cleanup. Next step:
local review of Create Activity steps 2/3/4 and Edit Activity.

## Current handoff: Reports and Annual Plans, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul`: grouped Reports directory;
Summary/Activity Records/Participation Records views; read-only combined activity
report with paginated roster/full exports; annual campus rollup separate from
university targets; unit-grouped verified charts; exact merged indicator details,
source/coverage/member actions/history; consistent evidence/proposal/report shells.
Legacy view/filter links, safe Back context, shared obligations and unknown evidence
are preserved. Residual live annual participation-breakdown panel is removed.

Design/analysis/preservation: `docs/qa/REPORT_JOURNEYS_DESIGN.md`.
Implementation, tests, audit, limitations and rollback:
`docs/qa/REPORT_JOURNEYS_DELIVERY.md`. Completed overlapping evidence: 28 pytest
regressions; five new report tests and 15 preservation assertions directly rerun
with fresh in-memory fixtures; 142 report, 129 filter and 23 polish browser checks.
Final build, script syntax, complete template compilation and source checks passed.
Two old annual tests expect non-redirect responses at legacy routes; documented
separately. Final large pytest session completion was unavailable after tool-session
change; retry hit Windows temporary-directory denial. Do not claim the full suite.

IMPORTANT: localhost preview is currently STOPPED. Its restart was rejected because
automatic approval review hit a usage limit, not because it found an unsafe action.
Do not bypass approval. Restart the existing isolated launcher when execution is
available, then capture `scripts/qa_reports_preview.py --stage after`. Before private
preview and after disposable-fixture screenshots are already saved separately under
`.qa-overhaul-temp/report-journeys/`; matching after private captures are pending.

No commit/push/deploy, operational data/schema change, new dependency/imagery or broad
cleanup. Earlier working changes and unrelated DOCX preserved. Next step: restore
the local preview, capture matching after images, then local user review.

## Current handoff: Activity Journeys, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul`, following analyze → design →
implement → test. Compact Volunteer workspace, phone calendar agenda, schedule-row
discovery, focused activity/consent/registration screens and contextual staff next
actions replace the prior banner/action stacks. Workspace tabs retain connected
destinations. Root activity overview no longer repeats the identity title.

Registered activity details now open the actual registration. Successful join and
withdrawal return to that record with filtered-origin context. Cancelled copy and
the built-in fallback agreement now match direct withdrawal. Published/authored
policies, recommendation ranking, default calendar rule, drafts/uploads, campus
authorization and attendance locks remain unchanged. Removed only unused styles
for the replaced components; unrelated working changes and DOCX are preserved.

Analysis/wireframes/preservation checklist: `docs/qa/ACTIVITY_JOURNEYS_DESIGN.md`.
Delivery, audit, evidence and scoped rollback: `docs/qa/ACTIVITY_JOURNEYS_DELIVERY.md`.
Completed overlapping evidence: 68 focused workflow tests; 12 prior staff/filter
tests; six final navigation/template checks; 113 final journey Chromium checks;
23 existing polish browser checks. Build, script syntax, source diff and contrast
checks passed. Prior plotting deprecations remain; physical-device/screen-reader
certification and full historical suite are not claimed.

The private preview is refreshed at `http://127.0.0.1:5000`, reusing its private
database/uploads without reseeding and suppressing mail. Sign in again after restart.
Before/after screenshots and disposable QA evidence are under
`.qa-overhaul-temp/activity-journeys/`. No commit/push/deploy, operational data change,
new schema, dependency or imagery. Next step is local user review.

## Current handoff: Minimal Filters and Newspaper Case, 14 November 2026

Implemented locally on `codex/ui-workflow-overhaul` using analyze → design →
implement → test. No commit/push/deploy, operational data changes, new schema,
application library, generated imagery, search service/logging or broad cleanup.
Prior mixed working changes and unrelated DOCX are preserved.

Reports now has five primary fields, one collapsed More Filters section with an
active count, relevant-only Quarter/Half-Year/Custom Date controls, and one
Apply/Reset pair. AOP shows only year/campus. Active activity/history/evidence/
account lists follow the approved primary/More inventory; simple lists omit More.
Selections stay enabled when collapsed. Existing GET names, repeated campuses,
legacy aliases, literal search, authorization, Back/pagination and export values
are preserved. Stale selected options retain their constraints. Annual scopes and
the five KPI definitions are unchanged; the staff Overview fix remains intact.

Headline-style labels and sentence-style prose were reviewed across 89 active
templates/partials, with 83 existing templates changed. Python/Jinja presentation
labels and guide/generated-control copy were also aligned. No runtime generic
casing of database/user values; authored content and export field names remain.

Design/inventory: `docs/qa/MINIMAL_FILTERS_DESIGN.md`. Verification, screenshots,
commands, limitations and scoped rollback: `docs/qa/MINIMAL_FILTERS_DELIVERY.md`.
Completed overlapping evidence: 26 focused tests; 85 workflow/report/profile tests
plus one corrected import-heading assertion passing separately; later nine focused
checks; final seven filter/template checks; 129 final filter/browser checks and
23 final guide/draft/navigation checks. Build, scripts and diff checks passed.
Existing plotting deprecations and unverified physical screen-reader/device/
production capacity remain documented. Do not sum overlapping runs.

The private preview at `http://127.0.0.1:5000` was refreshed without reseeding;
all three role logins/dashboard smoke checks passed. Fresh same-preview screenshots
and separate disposable QA evidence are under `.qa-overhaul-temp/minimal-filters/`.
Sign in again after restart. Next step: local user review; release actions remain
separate.

## Current handoff: focused staff Overview redesign, 14 November 2026

Implemented the approved analyze → design → implement → test pass locally on
`codex/ui-workflow-overhaul`, preserving prior mixed working changes and unrelated
DOCX. No commit/push/deploy, operational data changes, new schema, application
dependency, imagery, or broad cleanup. Three approved skills are installed in the
user skill directory: codebase-analysis (plus required support modules),
design-system and webapp-testing. Existing frontend-design was preserved/applied;
UI/UX Pro Max remained a supporting reference. No other repository configuration
or skill imported.

Director Overview now leads with a campus comparison table and restored weighted
campus annual rollup, explicitly separate from university-wide targets. The five
headline KPI definitions remain unchanged. Repeated findings are grouped with the
individual evidence/reminders retained in the full queue. Coordinator Overview
uses a compact chronological five-activity agenda and urgent work/annual summary
side column. The user selected this agenda instead of an embedded full calendar;
the full calendar remains linked. Staff-only CSS avoids reshaping other screens.

Analysis, source evidence and checked preservation list:
`docs/qa/STAFF_OVERVIEW_ANALYSIS.md`. Pre-build wireframes/tokens/components:
`docs/qa/STAFF_OVERVIEW_DESIGN.md`. Exact test results, artifact paths, skill
installation details, limitations and rollback:
`docs/qa/STAFF_OVERVIEW_DELIVERY.md`.

Completed overlapping runs: 20 focused tests; 57 workflow/query tests; final seven
staff/template checks; 27 staff browser checks and 23 existing polish checks.
Build, scripts and diff checks passed. Rollup presentation executes zero SQL;
populated-goal query growth regression passed. Existing plotting deprecations and
unverified physical screen-reader/device/production load remain documented.

The private preview at `http://127.0.0.1:5000` was refreshed without reseeding;
all three role login/dashboard smoke checks passed. Fresh same-preview before/
after screenshots and separate disposable populated/empty screenshots are under
`.qa-overhaul-temp/staff-overview/`. Sign in again after restart. Next: user review
of staff Overviews; broader website and panel gaps remain separate work.

## Current handoff: complete UI reimagining, 14 November 2026

The approved reimagining is implemented locally on `codex/ui-workflow-overhaul`,
preserving earlier working changes and the unrelated documentation DOCX. This
pass used UI/UX Pro Max as its sole design/review skill, per the user's explicit
direction. No commit, push, deployment, schema migration, operational database
change, new library, image generation, or skill installation was performed.

The shared shell and three role dashboards now use task-led navigation/layouts.
Restored destinations include staff calendars, consolidated follow-up and campus
details, annual recognition, AOP/ASP context, supplemental Reports measures and
advanced scopes/filters, historical exports, profile insights, registration
filters/deadlines/history, and pre-publication cover/NDA options. Shared activity
identity and safe contextual Back links keep connected tasks navigable. Existing
drafts, permissions, direct withdrawal, attendance locks, and permanent records
remain in force. Legacy Analytics links translate old affiliation semantics.

Read `docs/qa/UI_REIMAGINING.md` for the feature checklist, definitions, exact
destinations, screenshot locations, UI/UX Pro Max review, limitations, commands
and rollback instructions. Completed overlapping evidence: 51 focused tests;
14 final reimagining/UI tests; 245 full Chromium checks followed by bounded
35-screen and 23-polish checks. All completed browser runs have zero errors.
Tailwind, complete template compilation, script syntax and diff checks passed.
Do not sum overlapping runs. Existing plotting-library deprecations remain;
physical screen readers/devices and production-scale load are not certified.

The refreshed isolated preview is running at `http://127.0.0.1:5000`; all three
role logins/dashboard smoke checks passed. Its existing private database copy
and uploads remain under `.qa-overhaul-temp/`, with mail suppressed. Sign in again
after restart. The next step is local review; release actions remain separate.

## Current handoff: UI polish, 14 November 2026

The approved professional UI/search/guidance pass is implemented locally on
`codex/ui-workflow-overhaul`, over the previously published overhaul baseline.
These new changes remain uncommitted and unpushed. Main/deployment branches,
operational databases, existing credentials, and the unrelated untracked DOCX
were not changed. No new migration, imagery, frontend library, or skill installed.

Shared Tailwind/Jinja components now cover search controls/chips, literal escaped
matching and highlighting, list context through nested Back links, scoped report
department choices, child navigation selection, aligned KPI links, accessible
information tips, and the restored three-role dashboard guides. Guide dismissal
uses the existing endpoint/preference; replay is available on dashboards and Help.
Native validation has inline messages and linked summaries; role changes use an
explicit Apply role action. Business rules, drafts, recommendations, and reports
remain backed by the existing implementations.

Read `docs/qa/UI_POLISH_SEARCH_GUIDANCE.md` for the design read, skills used,
verification, current Web Interface Guidelines review, antislop delivery gate,
screenshots, limitations, and local reproduction/rollback instructions. Completed
runs: 86 focused regressions; a later overlapping 55-case run; six new UI/search
tests; complete template compilation; 204 browser checks and a focused 18-check
post-fix pass, followed by a final 19-check pass including Apply role. Do not add
overlapping runs into one test total. A repeated full
browser run hit Windows `ERR_NO_BUFFER_SPACE`; that interruption is documented
separately from completed results.

The local preview is running at `http://127.0.0.1:5000` using its existing private
database copy and uploads under `.qa-overhaul-temp/`. Director, Coordinator, and
Volunteer preview login/dashboard smoke checks passed. Rebuild Tailwind after
style changes and restart this isolated launcher after Python edits. The next
step is local review; publishing or operational migration requires its own action.

## Overhaul branch publication: 13 November 2026

The user authorized committing the reviewed overhaul on
`codex/ui-workflow-overhaul` and publishing that same branch to both `origin`
(`Xed-stack/Psu_VolunteerHub`) and `thesis` (`arlrom003/PSU-Volunteer-Hub`).
Main and watched deployment branches are outside this publication. The unrelated
system documentation DOCX, local databases/uploads, and ignored QA/preview files
are excluded. The implementation/verification notes below describe the prior
uncommitted state; the feature branch now carries that work for review.
No production migration or deployment is authorized by this branch publication.

## Complete UI/workspace overhaul: 13 November 2026

The user approved and requested implementation of the full UI and workflow plan.
Source changes are local and uncommitted. No push, deployment, existing-database
migration, data reset, or operational-account credential change was performed.
The existing untracked system documentation DOCX remains untouched.

Implemented compiled Tailwind with Flask/Jinja, shared components, connected
task/detail screens, server-side allowlisted drafts and private staged uploads,
four-step proposal-first activity publishing, agency/MOA records, audience
targeting, combined Director/Admin permissions under Director, event cancellation
without deletion, direct volunteer withdrawal, and attendance writes restricted
to the scheduled event window. New Reports/dashboard screens use five explained
KPIs, campus/monthly charts, approved annual evidence, and PDF/Excel/CSV exports.
Interests-only positive cosine matches prioritize the preferred campus; profiles,
registrations, administration, and historical records have separate destinations.

Read `docs/operations/UI_WORKSPACE_OVERHAUL.md` before running against an existing
database. The new columns/tables and role consolidation require the explicit
workspace migration; development `create_all()` does not upgrade old tables.
Use the standalone `scripts/migrate_workspace.py` for dry-run/apply without
starting the application factory. No migration has been run on existing data.
MySQL-specific DDL and the multi-stage Docker build still need staging validation;
the local Docker daemon was unavailable.

Verification: pinned Tailwind build, complete Jinja compilation, JavaScript syntax,
and diff-whitespace checks passed. A focused suite passed 85 tests; overlapping
supplemental runs passed 33 and 23 cases. The expanded disposable Chromium run
passed 186 checks, including 320–1440px layouts, 200% text sizing, keyboard mobile
navigation, creation steps, profile sections, and PDF print/export output. A
separate nine-check re-run verified refresh restoration and cleanup using the
actual form draft key. Do not add overlapping runs as a unique test total.
The complete older repository suite was not rerun; some older UI tests encode
intentionally replaced workflows. No full WCAG or production-capacity claim.

QA evidence and the current Web Interface Guidelines/antislop delivery-gate notes
are in `docs/qa/UI_WORKSPACE_OVERHAUL.md`. Skills used: antislop during work,
antislop-ui, antislop-human, antislop-layoutmobile, frontend-design, ponytail full,
KPI dashboard design, and web-design-guidelines. No new skills were installed.

Next release step is review, staging backup/migration validation, and full target
container verification. Publishing remains a separately authorized action.

## Startup connection retry fix: 12 November 2026

User supplied logs showing MySQL connection-refused errors during production
catalogue validation, followed by successful restarts. Added bounded retries in
`app/__init__.py`: at most five attempts, two seconds between retries, only for
MySQL connection errors 2002/2003/2006/2013. Failed sessions are removed and pooled
connections disposed before retry. Logs contain numeric code/attempt, not driver
details. Unsupported catalogues, credentials/schema errors, and exhausted retries
still fail startup; no validation is skipped and no schema/data writes are added.

Verification: 23 production-startup/build checks plus 12 fixed-campus checks
passed (35 total). Tests cover recovery, exhaustion, non-retryable failures,
fresh-session validation, log detail exclusion, and real invalid-catalogue rejection.
User requested committing/pushing this tested fix to both main branches and
the watched live branch. Publish the same files to all three and verify Railway
deployment plus public login/home responses. Latest preceding cleanup release:
`origin/main` `a6d13c6`, `thesis/main` `c79d726`, watched live branch `e5e634c`;
Railway reported success and public login HTTP 200. Persistent database outages
still require service repair; retries only absorb brief startup unavailability.

## Current handoff: 12 November 2026

This section supersedes older local/published-state notes below. Latest task:
clean the project root without losing documents, database data, or working code,
and record the resulting locations here. Cleanup is complete locally. No database
reset, migration, dependency install, or deployment was part of this cleanup.

### Published release and analytics documentation

Latest release verified in this chat: application/documentation commit `664e165`,
published to both `codex/volunteer-profile-settings` branches. Both repositories'
`main` branches contain the complete release, not only selected fixes:

- `origin/main` (`Xed-stack/Psu_VolunteerHub`): `2f81923`.
- `thesis/main` (`arlrom003/PSU-Volunteer-Hub`): `2c9c2b9`.
- Demo's watched `thesis/codex/performance-workflows`: `b20715b`.

All three release trees matched exactly. Railway deployment
`edb7858a-3881-42ec-bec3-0b4128b03ada` was verified ACTIVE / Deployment successful
for `https://www.psuvolunteerhub.tech`; login returned HTTP 200. This supersedes
older statements that the main branches lacked the complete live release.
The separate Railway service named `psu-volunteer-hub-main` was observed deploying
after main pushes; its database remained offline. Its success was not verified.

Event Readiness Forecast and `forecast_turnout()` were removed. A later cleanup
removed 14 unused analytics methods and obsolete tests; 47 focused analytics,
historical-import, and report checks passed. `analytics.py` retains 9 active
analytics methods plus 2 helpers. Shared screen analytics also live in
`app/dashboard.py`, `app/reports.py`, and `app/annual_goals.py`.

Plain review notes now document analytics, all 7 recommendation-engine functions,
and 106 functions across the dashboard/report/annual-goal and goal/event/coordinator
route modules. AST comparison confirmed executable code unchanged by those notes.
Do not treat that documentation-only check as a new full-suite test run.

Historical CSV packaging is included in the release. User's live dry run showed
`216 created, 0 updated, 0 unchanged`; actual import completion was not confirmed
in this chat. Do not infer successful import from packaging or dry-run success.

### Root cleanup and recoverable archives

Archive base (outside this repository, on the same local machine):
`C:/Users/arlro/.codex/visualizations/2026/11/11/01a1c9ba-3c3c-71a3-bbfd-a40c15fc76d9/`.

- `project-cleanup-20261112-01/`: original `.codex-build/`, `output/`,
  `outputs/`, `tmp/`, and `work/`. Manuscripts, presentations, source scripts,
  and rendered artifacts were moved, not discarded. Eleven regenerable cache
  directories were deleted from the project, including root npm/pytest caches.
- `project-cleanup-20261112-02/`: original `.skill-install-tmp/`,
  `.qa-presentation-temp/`, `.codex-remote-attachments/`, `venv/`, and remaining
  `.qa-profile-cards-temp/` evidence. Saved QA MariaDB data and attachments are
  preserved here. No running process referenced these paths before moving them;
  no MariaDB server was running. Spare `venv/` is archived for restoration,
  not a portable replacement environment; active `.venv/` stays in the project.
- Empty `tools/` and `.qa-title-final-temp/` folders were verified empty and removed.
- Seven root `.log` files moved into ignored `logs/`; SHA-256 checks confirmed
  unchanged contents. No tracked launch scripts referenced the old log paths.

Older relative screenshot/log paths under the archived folders now resolve by
prefixing the corresponding archive directory. Preserve those archives when
reviewing old QA or manuscript evidence; they are not part of either Git remote.

Four root-contained QA worktrees were clean, had only regenerable ignored caches,
and had no running process references. They were retired with `git worktree remove`
without force; branches/commits remain referenced in Git:

- `.qa-performance-baseline-temp`: detached `c960159`.
- `.qa-profile-cards-temp/publish-live`: `codex/ui-updates-live`, `0b9a576`.
- `.qa-profile-cards-temp/publish-origin`: `codex/ui-updates-origin`, `e004b5c`.
- `.qa-profile-cards-temp/publish-thesis`: `codex/ui-updates-thesis`, `6b9397d`.

Other registered worktrees outside the project root remain intact, including
`password-live`, `forecast-main-origin`, and `forecast-main-thesis`, used for
publishing while preserving each repository's history. Do not recursively delete
registered worktrees; use Git's worktree commands after checking their changes.

### Cleanup tracking and publication

- `.gitignore` now includes `/.agents/` and `/logs/`, retaining `*.log` as well.
- Twenty previously tracked `.agents/skills/security-audit/` files are removed
  from Git tracking so the ignore rule takes effect; their local copies remain.
  These are Git tracking removals, not deleted local skills.
- The user subsequently requested committing/pushing this cleanup to both
  repositories and live. Publish the ignore rules, skill tracking removals, and
  this handoff together, keeping both main branches and the watched live branch
  identical. Release IDs above describe the preceding application release;
  the cleanup changes no deployed application code or database state.
- `docs/PSU_Volunteer_Hub_System_Documentation.docx` remains an untracked finished
  document in place. Do not include it in a routine source commit without a
  specific request.

Preserved: application source, `.git`, active `.venv`, `.agents`, `.opencode`,
`instance/` databases, `Database/` exports, uploads, migration files, and finished
documentation. No runtime tests were rerun for filesystem organization alone;
verify ignore rules, preserved local skills, tracked application parity, remote
branch parity, and the requested Railway deployment when publishing.

## Live profile release: 11 November 2026

The user explicitly requested merging the profile settings into live. Demo's
watched branch `thesis/codex/performance-workflows` was fast-forwarded from
`a9694e5` to tested application commit `97ba1aa`. Railway deployment
`fa40b10b-bba6-4208-b721-16295700b402` is Active / Deployment successful on
`https://www.psuvolunteerhub.tech`. Main and both repositories' main branches were
left unchanged; main's MySQL stays offline. This supersedes the earlier statement
that profile settings had not been deployed.

Verified from the new container: exact revision, three POST-only profile account
routes, compiled profile template, database connectivity and mail suppression.
Public login and profile assets returned HTTP 200; JavaScript/CSS hashes match the
tested source. Account/password edits were not submitted during live validation.
No migrations, seed/reset commands, region moves or configuration changes.
Before/after counts: users 97/97, registrations 433/433, attendance 296/296,
annual targets 30/30, cancellations 24/24. Activities increased 29/30 while the
app was in use; network logs show POST `/create_activity` -> 302 at 13:44:41 GMT+8,
consistent with that addition. No event creation was performed by the agent.
Only aggregate database counts were read. Full account checksum verification was
rejected by automatic approval review and replaced with aggregate checks.

The logged-out browser correctly requires sign-in. Signed-in live editing and
password-change submissions were not exercised; existing local feature/security
and MariaDB concurrency results remain the functional evidence. Screenshot:
`.qa-presentation-temp/profile-live-20261111.jpg` (ignored local artifact).
Rollback, if necessary: revert the profile feature on Demo's watched branch;
no schema rollback is required. Do not overwrite user account edits.

## Volunteer profile settings: 2 November 2026

Current local branch: `codex/volunteer-profile-settings`, based on `a9694e5`.
Implemented independent change-name, campus/college and password forms for all
volunteers, with native disclosures, validation, focused errors and unsaved-change
protection. Password changes serialize on the account row, enforce the shared
policy and five-failure limit, revoke other sessions and unused reset tokens,
and keep the current browser signed in after a successful commit. No migration,
dependency or dataset reset. Live account credentials were not changed.

The user authorized committing and pushing this feature branch to both `origin`
(`Xed-stack/Psu_VolunteerHub`) and `thesis` (`arlrom003/PSU-Volunteer-Hub`).
Deployment remains a separate step. Do not merge into deployment branches as part
of this push. Main remains offline; Demo remains on its existing release.
See `docs/qa/PROFILE_SETTINGS.md` for behavior, commands, verification and UI audit.
New tests cover 30 account cases and two optional real MariaDB concurrency cases;
Chromium checks cover five desktop/mobile widths. An unrelated password-recovery
expectation also fails on unchanged `c960159`; do not claim the full suite is green.

## Performance candidate: 2 November 2026

Active branch: `codex/performance-workflows`, based on published `c960159`.
The performance implementation was committed/pushed as `e743b4f` to the candidate
branch on `thesis`, then deployed to Demo. Demo now watches that branch; main stays
on its previous code. The user explicitly chose to keep main and its database
offline while finishing Demo. Follow-up validation documentation/tools record the
completed workload; Docker-copied application inputs remain identical to tested
`e743b4f`. No main release is intended in this handoff.

Implemented: request timing/SQL fingerprints without parameters; request-local
reuse; grouped annual evidence and unique counts; selected-view analytics;
SQL Top 5 volunteers; lightweight recommendation candidates with identical-term
score reuse; policy checks combined into one query; bounded capacity/status
lookups; SQL pagination; actual single-statement attendance page saves; batched
reports; explicit additive index CLI; five-connection pool; four Gunicorn threads.
No schema reset, shared cache, dependency or paid service was added.

The isolated benchmark has 1,000 activities, 50,000 registrations, active Terms
and Privacy acceptances, 30 mapped goals, historical records and incomplete
attendance. New tools: `scripts/benchmark_workflows.py`,
`scripts/profile_performance_indexes.py`, `scripts/qa_performance_pagination.py`.
See `docs/operations/PERFORMANCE_ROLLOUT.md` for commands and rollout/rollback.

Final local policy-aware run passed all measured budgets: 12,568 requests /
1,250 writes in 1,035.37 seconds including a 15-minute 50-user hold. No HTTP errors,
duplicates or inconsistent writes; all 50 actors completed cancellation review;
20 contenders for one final place admitted exactly one. Registration p95 1.419s,
Director 1.400s, annual goals 1.362s; max five database connections; app RSS 242.08
MiB against an explicit local 950 MiB budget. This is local Werkzeug/MariaDB
evidence, not Railway/Gunicorn capacity acceptance. Raw final artifact:
`.qa-presentation-temp/performance-final-policies.json`.

Verification to date: focused groups of 134, 74, 44 and 18 tests passed at their
respective implementation stages. Forty desktop/mobile pagination checks passed
at 1440/900/768/390/320px, including keyboard focus, 44px targets, no page overflow
and unsaved-attendance protection. Five public-signup regressions reproduce in
the unchanged `c960159` baseline; do not report the entire suite as green.
The eight index candidates improved disposable MariaDB EXPLAIN plans; apply,
idempotence and rollback passed. Rollback restores missing foreign-key support
indexes before removing owned composite indexes. Startup never creates them.

Railway read-only checks: Demo app is in Singapore; Demo MySQL is in US East.
Both have Serverless enabled. A cold wake returned MySQL connection-refused;
later reads succeeded. Verified source `mysql-tgn.railway.internal/railway`:
92 accounts, 28 activities, 432 registrations, 296 attendance records.
No presentation reset was performed during this work.

A protected dump was created on Demo MySQL at
`/var/lib/mysql/performance-backup-20261102/database.sql` (183,537 bytes, mode 600).
It restored successfully into separate `psu_performance_restore_20261102`.
All 37 source/restored table checksums matched, including account data. This is
now also downloaded, with explicit user approval, to `C:\Users\arlro\Downloads\database.sql`.
Local SHA-256: `fdf717c8224ef5556b9b370c9fec7e5cd1a75d6d0682584bfa402591d8e6577f`.
Upload backup at `/data/operations-backup-20261102/uploads.tar.gz`
was extracted separately and verified: zero upload files, 214-byte archive, hashes
match; that archive was downloaded to Downloads too. App/volume colocation in US
East completed within two minutes; the database stayed stationary. Eight reviewed
indexes applied with writes paused for 2.11 seconds and resumed safely. Account
table checksums still match the pre-change restoration. Runtime gthread/pool/mail
and metrics flags verified. Read `docs/qa/PERFORMANCE_BENCHMARK.md` for live query
counts and the separate public HTTPS measurement.

The actual Gunicorn GET workload completed: 173 requests at 10 users, 435 at 25,
and 12,765 during the full 900-second 50-user hold, all HTTP 200. Live p95 ranged
from 25.64ms to 82.50ms; burst opportunities 323.95ms and concurrent PDF 430.41ms.
Service peak 506,118,144 bytes against limit 999,997,440 (49.4% headroom), including
load/verification helpers; 201.88 cgroup CPU seconds. More than 30 minutes observed.
MySQL server-wide connection peak 6 / allowed 151, including operators/probes;
application pool remains 5. Final primary counts still 92 / 28 / 432 / 296 and all
account details still match the restored checksum. Supplemental 37 checks passed.
Files are under `/data/operations-backup-20261102/demo-*`; `demo-load-status.log`
confirms all three exits 0 and LOAD_COMPLETE. No hold remains active. The test used
the existing presentation dataset and GETs; the 50k mixed-write case remains local,
and is not a proven Railway acceptance result. Follow-up publication must leave
Docker-copied application inputs identical to tested `e743b4f`.
No main rollout is currently authorized: user chose to keep it offline. Do not
load the large fixture into Railway or reset presentation records. Default role
session checks pass, but password-based login is unverified; the historical
bootstrap Director password was rejected. Do not reset passwords to test access.
The isolated local MariaDB helper on port 34071 was verified and shut down; its
fixture files and raw benchmark measurements remain in the ignored QA directory.

## Campus Goal Summary Scope: 1 November 2026

The Director dashboard now uses the existing campus comparison rows to summarize
campus achievement in its main card. The presentation fixture gives 14/27
(51.9%), AOP 9/18, ASP 5/9, with six goals awaiting evidence. This is a ratio of
goals, not an average of rounded campus percentages. Shared AOP/ASP obligations
remain deduplicated within each campus; different campuses' obligations remain
separate. Year selection and sample-preview state are retained. Activity-report
filters do not change this independent annual-goal scope.

The three university-wide goals remain separate and show their explicit status
and pending count in a smaller section below the campus summary. Links from the
campus summary/AOP/ASP land on the matching campus comparison table; the separate
university link opens university target evidence. This uses already-loaded rows
and adds no database queries. Coordinators retain their own campus summary.

UI direction: existing PSU staff dashboard, Inter typography, navy #001a41,
primary blue #00408b, gold #f6bf22 and pale surface #f9f9ff; ENERGY 1 / RHYTHM 2 /
MOTION 1. Retain the large campus achievement number as the focal point for
cross-campus decisions. A plain ruled section separates university targets;
wrapping flex items stack their content and action on small screens. No new
assets, dependencies, animations or client-side state.

User chose antislop during this fix. The frontend-design, ponytail/full,
antislop core/UI/human/mobile skills and current Web Interface Guidelines were
applied. Changed UI audit: semantic navigation, explicit scope/pending labels,
year-preserving links, native keyboard activation and visible focus pass.
Measured text/surface contrast: secondary text 8.88:1; primary/focus 9.51:1.
`scripts/qa_annual_goal_summary.py` checks the isolated seeded dashboard at
1440/900/768/390/320px, with no horizontal overflow, a 44px university target
link, keyboard navigation, and no page errors. It generates ignored QA PNGs.
No manual screen-reader or physical-device verification is claimed.

Verification: 40 focused ranking, Director-layout, seeded-summary and query-budget
checks passed. UI gate PASS: existing PSU tokens retained; no decorative assets
or motion added; all new links resolve; empty/pending states are explicit;
desktop/mobile reflow and keyboard/focus checks pass in isolated Chromium.

## Director Dashboard Timeout: 1 November 2026

The presentation reset was deployed as `81cd3c2` and the user successfully ran
it on the Demo service: 92 accounts, 28 activities, 432 registrations, 296
attendance records, 30 goals and 24 cancellation requests. The four default
accounts were preserved. Do not reset again to troubleshoot the dashboard.

Live Railway logs show repeated Gunicorn worker timeouts on `/director_dash`
inside annual-goal activity evidence calculations. The seeded dataset exposed
repeated per-target/per-activity reporting queries that the older performance
fixture (without annual goals) did not cover.

The fix batches approved targets, loads their indicator/plan, results and mapped
activities eagerly, and shares one filtered activity report and registration
read across campus comparisons. Evidence remains scoped to each target's mapped
activities, campus, year and attendance completeness. No persistent cache or
schema/data change is involved. Local cold-request measurements with the exact
presentation fixture: Director dashboard 868 -> 42 queries; campus comparisons
482 -> 9 queries; analytics 44 queries; annual-goal details 23 queries. Campus
results, including pending Binmaley/Infanta evidence, remain unchanged.

Regression coverage now includes populated-goal query budgets and intersecting
batch event filters. Publication/deployment verification for this fix is recorded
in the current chat; earlier sections below describe prior stages.

## Release Preparation: 1 November 2026, Presentation Dataset

The user explicitly approved committing and pushing the tested presentation-reset
files to `thesis/main` (`arlrom003/PSU-Volunteer-Hub`) and deploying the Demo app.
Only the presentation-reset implementation, tests, and accompanying documentation
are included. The connected Railway Demo service uses that repository's `main`
branch with automatic deployments enabled. Remote main was verified at the
local base `48160c1` before preparing this release.

The Demo service variables were saved through the Railway dashboard:
`MAIL_SUPPRESS_SEND=true` and
`PRESENTATION_DATABASE_HOST=mysql-tgn.railway.internal`. The hostname was read
independently from the separate Demo MySQL service. The variable-only deployment
was queued when checked; saved variables alone do not prove active workers have
reloaded them. Verify the eventual code deployment and run the guarded dry-run.

No database reset is included in this publication approval. The deployed app
previously reported that `reset-and-seed-presentation` was unavailable. Backup,
preview, live account checks, and confirmation remain required before replacing
data. Earlier local-only statements below describe the implementation stage.

## Current Handoff: 1 November 2026, Presentation Dataset Reset

Implemented locally: `reset-and-seed-presentation --database railway`, with
`--dry-run`, in `app/presentation_dataset.py`. Registered alongside the unchanged
large fixture command. No commit, push, deployment, or live application database
reset was performed. This section supersedes earlier dataset-reset procedures
for the new 28-activity presentation dataset; the existing UI handoffs below
remain applicable.

The new command preserves all four default accounts (Admin, student, Director,
coordinator), their IDs, password hashes, account fields, profiles, policy
acceptances and account links. Only obsolete profile participation history is
cleared. It adds 80 volunteers and eight coordinators for 92 accounts total,
28 activities, 432 registrations, 296 attendance records, 24 cancellation
requests (eight of each state), and 30 attendance-backed annual goals. Campus
outcomes include verified shortfalls in Asingan, mixed results elsewhere, and
pending evidence in Binmaley and Infanta. University evidence remains pending.
Generated institutional-style addresses are fictional and must not receive mail.

Guards require the existing approved presentation service ID, exact database
name, independently verified `PRESENTATION_DATABASE_HOST`, suppressed mail,
complete current schema, transactional InnoDB, foreign key checks, nine official
campuses, and four existing active accounts. Student/coordinator campus links
must already be valid; account details are never repaired. Execution dates are
25 October through 13 November 2026 because upcoming activities start on
14 November. Later presentations need a reviewed schedule update.

Operational and annual-goal dependants are deleted before parents; inserts,
account preservation checks and real annual-goal calculations precede one
commit. Dry-run and failures roll back. Catalogue/settings/policy records and
uploaded files are retained. The operator must back up the database and uploads,
pause concurrent writes, and type destination-specific confirmation. Mail must
also be suppressed in the running app workers, not merely the CLI shell.

Read `docs/operations/PRESENTATION_DATASET.md` for exact backup, dry-run, reset,
verification and recovery commands. Do not use `reset-and-seed-demo` for this
dataset: its older three-account preservation and performance-fixture volumes
remain unchanged.

Verification: 19 isolated SQLite presentation tests passed. The additional
MariaDB 10.4.32 integration test passed against a new disposable local server
on port 34071, including production service/host guards, read-only dry-run,
rollback after injected deletion/insertion/validation failures, repeat resets,
and enabled foreign keys. The final capacity/content checks and default-account
routes passed in a five-test follow-up. Existing dataset, performance, goals,
ranking, report-query and Railway configuration regression selection passed
57 tests initially; two Windows temporary-directory fixture errors passed when
rerun with normal access, giving 59 passed regression cases. The temporary
MariaDB server was stopped after verification. No Railway credentials or
database exports were added. `git diff --check` passed.

Skills used: existing antislop core and ponytail/full. No UI files, schema,
dependencies, new skills, or user-facing design were changed. Next step is
review and a separately authorized release; the target database host, backup,
deployed revision and live account state have not been verified here.

## Current Handoff: 1 November 2026, Fixed Campus Catalogue

The current Admin change enforces the nine PSU campuses in `app/campuses.py`.
The Add Campus and duplicate System Settings dashboard cards are removed;
Settings remains in the sidebar, including College Affiliation management.
The former campus-creation URL returns HTTP 410 and cannot create records.

Canonical names/codes preserve the existing seed order and codes, including
`SANCARLOS` and `STAMARIA`. Existing database IDs remain the selector values.
Initialization adds missing official rows, validates all existing names/codes,
and refuses unsupported rows before inserting anything. Production startup
validates existing rows read-only, preserving explicit production provisioning.
Use `flask --app wsgi:app sync-campus-catalogue` to add missing reference rows
to an existing production schema. Unsupported records require a reviewed data
migration; none are deleted or reassigned by this change.

Selectors and CSV imports use the canonical query helper. Shared request checks
reject invalid IDs; registration and multi-campus reports retain their existing
recoverable field/filter feedback. Coordinator activities still use the assigned
campus rather than accepting a different client-selected campus.

Verification: 79 focused catalogue, production initialization/startup, performance,
authentication, report-query, and activity-form tests passed.
The broader account/campus/report selection passed 132 tests, and the additional
invalid-ID check run passed five cases including oversized integers. Isolated Chromium
checks passed at 1440px, 720px (200% desktop reflow equivalent), and 390px:
seven remaining Admin control cards, sidebar Settings navigation, nine campus
options, visible selector focus, 44px targets, and no page overflow or JS errors.
See `docs/qa/FIXED_CAMPUS_QA.md` for decisions and audit evidence. Work remains local;
no commit, push, deployment, or application-data migration was performed.

This builds on the existing ponytail/full and PSU frontend/antislop workflow
(during-work preference; ENERGY 1 / RHYTHM 2 / MOTION 1). The current Web Interface
Guidelines were fetched and the changed controls reviewed. Preserve all unrelated
working-tree edits. The next step is review of the diff and any existing custom
campus records before release; do not automatically remap them.

## Current Handoff: 1 November 2026, Prescriptive Guidance

This section supersedes older next-step statements below. The current goal is
live, evidence-based guidance for Directors and Coordinators, without persistent
task records. Implementation is local in the original application workspace;
this release has not been committed, pushed, or deployed. Preserve the unrelated
documentation, security, account-recovery, demo-data, and reporting edits already
present in this working tree.

### Behavior and Decisions

- One primary recommendation and up to two additional campus recommendations,
  ordered by incomplete attendance, no approved targets, missed participant
  targets, attendance below 75%, no activities, then remaining annual goals.
- Reports supply the operational evidence; annual summaries supply goal evidence.
  Goal year, report period, and all-date Coordinator attendance backlog remain
  distinct and labelled. No extra report query is introduced for campus tips;
  coordinator assignment lookup is batched.
- Director ranking and coverage tiles show evidence, actions, and optional in-app
  reminders. Campuses without targets remain excluded from ranking and receive
  proposal guidance in coverage. Coordinator findings retain five-item pagination
  and the calendar; annual guidance stays in the hero and scheduling guidance in
  Performance Overview. Admin analytics does not display the new guidance.
- Reminders use the existing Director-only POST route, CSRF, active recipients,
  server-side evidence revalidation, unread-reminder deduplication, and a single
  commit. Resolved conditions produce no reminder. Existing shared form submission
  feedback provides the spinner/busy guard; no second submission handler is used.
- New notifications use `campus_guidance` and versioned JSON in the existing
  message field. The inbox validates that payload and constructs campus-authorized
  internal destinations. Old plain-text notifications continue to render normally.
  Demographic evidence is labelled; Coordinator notification links open their full
  campus records, because their existing report does not support Director-only
  demographic slicers.
- Filtered-empty results do not produce scheduling advice. Missing coordinator
  assignment is delivery context, not a performance signal. Incomplete outcomes
  are not judged against attendance rates or targets. Remaining goals are not
  called overdue without approved deadline evidence.
- Ruled out for this release: task tables, status/snooze workflows, new capacity
  thresholds, repeated-underperformance rules, automatic reminders, email,
  dependency/schema changes, and publishing.

### Relevant Files and Verification

- `app/dashboard.py`, `app/annual_goals.py`: shared presentation records, operational
  predicates, goal rules, role-specific action destinations, and priority limits.
- `app/routes/director.py`, `app/routes/coordinator.py`: context integration,
  batched campus assignment lookup, backlog labels, and reminder delivery.
- `app/routes/notifications.py`, `templates/notifications/list.html`: validated
  notification rendering and authorized destinations.
- `templates/partials/dashboard_ui.html`, `templates/director/Director_Dash.html`,
  `static/styles/role-shell.css`: existing surfaces, native forms/disclosures,
  guidance styling, wrapping, and mobile stacking.
- `tests/test_prescriptive_guidance.py`, `tests/test_campus_ranking.py`: rules,
  authorization, CSRF, duplicate sends, cleared conditions, delivery rollback,
  notification compatibility, and batched lookup checks.
- `scripts/qa_prescriptive_guidance.py`: repeatable Playwright verification using
  only an isolated in-memory database. Never points at or seeds the running app.
- Regression run: 125 tests passed; one annual-import fixture was blocked by
  Windows temporary-directory permissions and then passed when rerun with approved
  access. All 126 selected checks therefore passed across those runs. Chart tests:
  4 passed. `git diff --check` passed for changed tracked files.

Reproduce the regression selection with the workspace virtualenv:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_prescriptive_guidance.py tests/test_campus_ranking.py tests/test_annual_goals.py tests/test_dashboard_decisions.py tests/test_dashboard_followups.py tests/test_director_dashboard_layout.py tests/test_report_queries.py tests/test_dashboard_groups.py
node tests/charts.test.cjs
.\.venv\Scripts\python.exe scripts\qa_prescriptive_guidance.py
git diff --check
```

Windows may require approved access for pytest's temporary directory and
Playwright's subprocess pipes. Browser evidence and audit notes are recorded in
`docs/qa/PRESCRIPTIVE_GUIDANCE_QA.md`. Next step: review the local changes and start the
application from this workspace to inspect real campus data. A later publishing
request must isolate these changes from the unrelated dirty files.

### Skills and Working Rules

Used `ponytail` at full intensity, `frontend-design`, `antislop`, `antislop-ui`,
`antislop-human`, `antislop-layoutmobile`, `kpi-dashboard-design`,
`ui-ux-pro-max`, and `web-design-guidelines`. Antislop applies during work by the
user's session choice. The design read is PSU operational guidance for Directors
and Coordinators, retaining the existing typography, blue/gold palette, native
disclosures, and ENERGY 1 / RHYTHM 2 / MOTION 1. No assets or new visual system
were created. UI/UX Pro Max's relevant search result reinforces explicit submit
feedback; the existing shared form handler implements it.

Rules: preserve authored activity/campus names and unrelated edits; Title Case
interface labels with sentence-case helper text; derive all evidence from actual
records; keep 44px controls, visible focus, keyboard access, contained overflow,
and understandable empty/error states; recompute trusted notification content on
the server; no automatic notification sending; no schema/dependency changes;
no commit/push/deployment without a subsequent request.

## Current handoff: 31 October 2026

Read this section first. It supersedes older status and next-step statements
below, which remain dated evidence. The dashboard update is published; this
handoff correction changes no runtime code, database, credentials, or deployment.

### Goal and current working state

The current goal is a clear PSU reporting experience for Directors and Campus
Coordinators: annual goals, recognition, schedules, actionable follow-ups, and
consistent report evidence. The latest Director layout was implemented and tested
in an isolated worktree, then integrated into the original workspace after the
user could not see it in the running application. The local dashboard was
refreshed and visibly verified in the user's existing Brave session.

- **Active application workspace:** `C:\Users\arlro\Desktop\PSU VOLUNTEER\Psu_VolunteerHub`.
  The development server runs this workspace's `app.py` at
  `http://127.0.0.1:5000`. An isolated worktree alone does not update that server.
- **Local Git:** original `main` is at `e2e9e6e`, four commits behind the remote
  tip. Its working files include the later performance changes, the new Director
  layout, and separate uncommitted security/recovery/demo-reset work. Do not
  discard, blindly stash, reset, pull over, or commit that mixed working tree.
- **Isolated implementation:** branch `codex/director-dashboard-recognition`,
  based on `03d1fc1`, at
  `C:\Users\arlro\.codex\visualizations\2026\10\30\01a18bce-742f-71c0-99af-23e325817c86\director-dashboard`.
  The latest layout is committed as `bdb2006`.
- **Publication verified on 31 October:** both remote `main` branches were at
  `03d1fc15b8fea0833128d206d0c3958de72d15c8` before publication. Both were
  advanced to feature commit `bdb2006`; a documentation-only handoff correction
  follows it on both branches.
  `origin` is `https://github.com/Xed-stack/Psu_VolunteerHub.git`;
  `thesis` is `https://github.com/arlrom003/PSU-Volunteer-Hub.git`.
  Both include the earlier dashboard/calendar/Title Case work (`9407761`,
  `e2e9e6e`), report-timeout fix, and system-performance release.
- **Published:** the latest Worst Performing Campus/recognition/calendar/
  dashboard-filter relocation and its related handoff/README/QA updates are on
  both remote `main` branches in `bdb2006`. Other local edits remain unpublished.
  A successful Git push is not evidence that Railway deployed that revision.
  Hosted deployment and performance of the latest published revision remain
  unverified here.

### Final decisions and reasons

| Area | Current decision and reason |
| --- | --- |
| Director annual hero | Worst Performing Campus uses the **lowest exact annual goal-achievement ratio**. Include zero achievement and ties; exclude campuses without approved targets. This changes the ranking, not merely its label. Other views retain their highest-campus ranking. |
| Director briefing | Outstanding Recognition is left of the complete university Activity Calendar. Equal desktop columns/heights and aligned headings become stacked panels on narrow screens. Recognition moved out of Director Analytics. |
| Independent scopes | `goal_year`, `award_year`, `calendar_year`/`calendar_month`, and report filters remain independent. Navigation and form submissions retain the other settings. Recognition keeps its original calendar-year rules. |
| Cross-Campus Comparison | Permanently visible below Performance Overview. Holds Filters and Reports, CSV/PDF exports, coverage, and links to scoped analytics. **The campus registration/attendance chart and Campus Attendance Outcomes table stay in Director Analytics**, per the user's revised plan. |
| Analytics and roles | Director Analytics displays Selected Report Scope and Change Filters. Its details, follow-ups, trends, demographics, historical view, charts, and outcomes remain. Admin's shared analytics keeps its own filters/exports/comparisons. Coordinator changes in the latest pass are limited to preview removal and obsolete onboarding copy. |
| Campus coverage | Neutral activity-record coverage for included campuses in the report scope, not a performance grade. Unassigned activities remain in participation totals but do not count as campus coverage. Invalid campus selections fail closed. |
| Coordinator follow-ups | Five activities per `attention_page`; three 44px square controls: previous chevron, one filled current-page number, next chevron. Arrows disable at boundaries; omit pagination for a single page. |
| Coordinator hero/workspace | PSU gold `#f6bf22` at **2% background alpha**, fully opaque content; 56px desktop/40px mobile separation. Apply Year and Campus Goal Proposals retain primary blue styling. Full calendar, hidden-only Performance Period label, and permanently visible Manage Activities remain. |
| Preview buttons | Preview Sample Data is removed from both dashboards. Existing sample URLs and analytics previews remain compatible; the sample-data feature was not deleted. |
| Grouping and copy | Analytics details use native disclosures; deep links reveal their containers. Interface labels use standard Title Case while prose and authored data retain their casing. How These Numbers Are Counted was removed; concise attendance context and provisional labels remain. |
| Counts and performance | Shared report-scope parsing and batched evidence feed totals, coverage, analytics, and exports. Preserve the report/performance optimizations; no new dependencies, routes, schema, export formats, or counting rules. |

### Ruled out or superseded

- Three-item follow-up pages, adjacent-page dots, and 10% yellow tint were
  earlier iterations; do not restore them over five items, square arrows/current
  number, and 2% tint.
- Moving the campus chart or Campus Attendance Outcomes onto the dashboard was
  explicitly reversed by the user. Move only the Director controls/exports and
  coverage; preserve those analytics visualizations and Admin's layout.
- A label-only change to the highest-ranked campus, using attendance/activity
  volume as the worst-campus measure, and treating missing targets as zero
  achievement do not meet the approved annual-goal definition.
- Director dashboard Needs Attention, Upcoming Activities in place of the full
  Coordinator calendar, and a collapsed Manage Activities workspace are obsolete.
- Do not replace native controls with a UI framework, add decorative charts,
  capitalize authored names automatically, or change stored history to support UI.
- Do not solve visibility by changing credentials, reseeding data, deploying,
  force-pushing, or serving only an isolated worktree without checking the user's
  actual application path.

### Relevant implementation files

| Purpose | Sources |
| --- | --- |
| Director layout and scope | `app/routes/director.py`, `templates/director/Director_Dash.html` |
| Director/Admin analytics distinction | `templates/director/Director_impact_anlaytics_dash.html` |
| Exact ranking and report evidence | `app/annual_goals.py`, `app/dashboard.py`, `app/reports.py` |
| Shared hero, filters, calendar | `templates/partials/dashboard_ui.html`, `templates/partials/university_report_filters.html`, `templates/partials/campus_calendar.html` |
| Existing calendars and Coordinator workspace | `templates/director/activity_calendar.html`, `app/routes/coordinator.py`, `templates/coordinator/Coordinator_dash.html` |
| PSU presentation and navigation | `static/styles/base.css`, `static/styles/role-shell.css`, `static/styles/director.css`, `static/styles/coordinator.css` |
| Charts, anchors, onboarding | `static/scripts/charts.js`, `static/scripts/disclosure-links.js`, `static/scripts/first-use-tour.js` |
| Latest tests | `tests/test_director_dashboard_layout.py`, `tests/test_campus_ranking.py`, `tests/test_dashboard_groups.py`, `tests/test_app.py` |
| Scope/performance regression tests | `tests/test_dashboard_followups.py`, `tests/test_coordinator_dashboard_calendar.py`, `tests/test_dashboard_decisions.py`, `tests/test_system_performance.py`, `tests/test_report_queries.py` |

### Skills actually used and rules to carry forward

Resolve installed skill paths from the next session's catalog. Local design
skills currently live under `C:\Users\arlro\.codex\skills`; Computer Use is a
bundled plugin skill with a versioned path. Read the actual `SKILL.md` files
instead of treating this summary as a substitute. No new skill was installed.

| Skill | Applied rules and evidence |
| --- | --- |
| `kpi-dashboard-design` | Keep metric definitions, denominators, periods, and report scope consistent; separate annual strategy, daily operations, and detailed evidence. Exact count labels and semantic chart tables retain readable evidence. |
| `ui-ux-pro-max` | Prioritize semantic labels, visible focus, 44px targets, responsive reflow, meaningful chart legends, and explicit empty/error/selected states. Preserve PSU tokens and avoid additional dependencies. |
| `ponytail`, full | Reuse existing helpers, styles, and components; prefer native HTML and standard-library behavior. Fix the root cause once, keep changes small, and avoid speculative abstractions or schema work. |
| `frontend-design` | Complete a design read for PSU staff, hierarchy, typography, spacing, and primary actions before editing. Retain Inter, PSU blue/gold, and ENERGY 1 / RHYTHM 2 / MOTION 1 for this dashboard work. |
| `antislop`, during work | The user already chose during-work application. Apply purpose and identity checks as changes are made, then record Hard Gate, Purpose Gate, Liveliness, and Craftsmanship results with evidence. Do not ask the same mode question again in this conversation. |
| `antislop-ui` | Use visual treatments to explain hierarchy, scope, or interaction. Retain the PSU identity; avoid generic decoration, gratuitous motion, and duplicate chart/component systems. |
| `antislop-human` | Verify keyboard operation, focus, labels, states, and contrast. Measured pairs pass at 7.71:1, 8.88:1, and 9.97:1. Do not claim screen-reader verification from a DOM or keyboard check. |
| `antislop-layoutmobile` | Design the stacked layout intentionally; retain 44px controls, wrap long data, and contain calendar/table overflow with a labelled focusable region and hint. |
| `web-design-guidelines` | Fetch the current guidelines before the final UI audit; review semantics, heading hierarchy, focus, anchors beneath fixed headers, reflow, and state handling. Latest audit corrected nested heading levels, paired heading alignment, and anchor offsets. |
| `computer-use:computer-use` | Inspect the actual running app/window, use documented UI APIs and fresh observations, and verify the visible result. The user's Brave tab at the local URL confirmed integration; no account credentials or saved passwords were changed. |

Project `AGENTS.md` remains authoritative for the installed PSU workflow, subject
to the user's instructions. Preserve unrelated edits; use native reversible
operations; distinguish local verification from publication, deployment, and
live-data execution. The latest UI gates passed with evidence in the QA report.
The separate security report is preserved evidence, not a new security audit
performed by this dashboard/documentation task.

### How to verify and next step

1. Inspect `git status`, `git worktree list`, local HEAD, and both remote tips.
   Reconcile the lagging original branch before any later publication; use a
   reviewed isolated snapshot rather than committing all mixed local edits.
2. Open `http://127.0.0.1:5000/director_dash` in the running original workspace.
   Verify Worst Performing Campus, recognition/calendar pairing, no preview
   button, and visible Cross-Campus Comparison. Follow comparison/outcome links
   and Change Filters; the chart and outcomes must remain in Analytics.
3. Check award-year/month/report-filter independence, include/exclude campuses,
   zero/empty/error cases, CSV/PDF agreement, deep links, and report pagination.
   Check Coordinator's five-item square pagination, 2% hero, full calendar, hidden
   accessible period label, and always-visible workspace. Check Admin analytics.
4. Use the project virtual environment and isolated test fixtures:

   ```powershell
   .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_director_dashboard_layout.py tests/test_campus_ranking.py tests/test_dashboard_groups.py tests/test_dashboard_followups.py tests/test_coordinator_dashboard_calendar.py
   .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_system_performance.py tests/test_report_queries.py tests/test_dashboard_decisions.py tests/test_responsive_tables.py
   .\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/test_app.py -k "TestAnalytics or TestReportingSystem or director_dashboard_keeps_advanced_filters or director_analytics or TestActivityCalendarViews"
   node tests/charts.test.cjs
   git diff --check
   ```

   These tests use synthetic test databases, not the running MySQL dataset. For
   Windows temporary-directory permission errors, choose a new writable
   `--basetemp` and the necessary test-process permissions; do not change the live
   database configuration to make tests run.
5. Latest recorded evidence: **200 distinct affected Python cases, four chart
   tests, and 219 browser assertions** passed in the isolated implementation;
   **22 focused cases** passed again after original-workspace integration. Those
   are targeted results, not a new full-suite result. Older 458-pass/full-suite
   and performance timing/count reports remain dated evidence.
6. Browser coverage used 1686px, 1440px, 1024px, 390px, and 640 × 450 reflow
   equivalent to 200% zoom. All six Director tour steps completed. Native 200%
   browser zoom, screen-reader output, physical-phone checks, and latest hosted
   deployment/performance remain open. Screenshots and synthetic browser scripts
   are local artifacts under the visualization directory, not required source
   files or production auth helpers.
7. **Next action:** review the integrated local layout with the user and address
   any requested refinement. Commit/push only when requested, with the intended
   repository and exact scope clear. This handoff does not authorize deployment,
   database reset, account changes, migration, or paid infrastructure changes.
   Off-site encrypted database/upload backups and a private-file restore drill
   remain later operational work, not an action to execute just by reading this.

### Documentation map

- [docs/qa/DIRECTOR_DASHBOARD_QA.md](docs/qa/DIRECTOR_DASHBOARD_QA.md): latest layout, scope,
  ranking, verification, and UI gates.
- [docs/qa/COORDINATOR_CALENDAR_QA.md](docs/qa/COORDINATOR_CALENDAR_QA.md): retained calendar,
  spacing, tint, pagination, and Title Case history; latest preview removal wins.
- [docs/qa/SYSTEM_PERFORMANCE_QA.md](docs/qa/SYSTEM_PERFORMANCE_QA.md): published query/payload
  optimization evidence. [docs/qa/SECURITY_REMEDIATION.md](docs/qa/SECURITY_REMEDIATION.md),
  [docs/qa/PASSWORD_RECOVERY_QA.md](docs/qa/PASSWORD_RECOVERY_QA.md), and
  [docs/qa/DEMO_DATASET_QA.md](docs/qa/DEMO_DATASET_QA.md) describe separate local workstreams;
  do not silently bundle them with the Director changes.
- [README.md](README.md) for setup, [docs/planning/VOLUNTEER_HUB_ROADMAP.md](docs/planning/VOLUNTEER_HUB_ROADMAP.md)
  for priorities, [docs/operations/RAILWAY_DEMO_DEPLOYMENT.md](docs/operations/RAILWAY_DEMO_DEPLOYMENT.md) for
  deployment boundaries, and [docs/operations/BACKUP_RESTORE_RUNBOOK.md](docs/operations/BACKUP_RESTORE_RUNBOOK.md)
  for recovery procedures.

## Earlier dated records

The entries below preserve original measurements and decisions. Publication,
layout, or next-step statements there apply to their dates and are superseded
by the current handoff above where they differ.

## System loading performance (30 October 2026, pushed to both repositories)

The user asked to fix overall slow loading and chose antislop during the admin
pagination work. This pass batches annual participation, recommendation history,
candidate skills, recognition counts, forecasts and related template data. Admin
users/deactivated users/activity logs now paginate 25 rows. Public packaged assets
can revalidate normally; authenticated HTML, uploads and errors keep `no-store`.

On isolated 200-event/5,000-registration data, coordinator dashboard queries fell
418→28, coordinator analytics 460→24, the 2026 director recognition view 807→42,
volunteer dashboard 76→31 and profile 80→34. Admin HTML fell 1,547,541→67,755 bytes.
These are local query/payload measurements, not hosted timing guarantees.
179 broader tests passed; the final performance module passed all 25 tests.
Desktop/375px/320px browser pagination, keyboard focus, empty state, contrast,
template formatting and the Web Interface Guidelines audit passed for changed UI.
See `docs/qa/SYSTEM_PERFORMANCE_QA.md` for scope, measurements and limitations.

Push follow-up: both `origin/main` and `thesis/main` were updated to
`03d1fc15b8fea0833128d206d0c3958de72d15c8`; both remote SHAs were verified after push.
32 performance/timeout regressions passed on the isolated publishable snapshot,
and its Git tree matched the final common commit. The earlier report-timeout fix
is now included in both repositories. A concurrently published upstream merge
`3392da1` was preserved. No force push was used.

Unrelated security/recovery/demo-reset edits were excluded. The shipped
performance fixture uses the existing marker-only demo CLI confirmation; the
original workspace's test still matches its separate, unpublished broader reset.
Original local `main` and its uncommitted files remain intact; the pushes came
from isolated worktrees under this chat's visualization directory. Reconcile the
new remote revision before future pushes from this original workspace.
Railway deployment completion and hosted performance remain unverified. No
database, schema, dependency, Railway setting or paid plan was changed.

## Director dashboard worker timeout (30 October 2026)

Railway logs show `WORKER TIMEOUT` while `build_events_report` lazily loads
registration attendance for `/director_dash`. An isolated 200-event,
5,000-registration regression reproduced 5,802 report queries before the fix.
The local `app/reports.py` change batches registration/attendance counts and
eager-loads campus/SDG labels; the same regression now uses at most four queries.
Existing demographic filters, whole-event attendance completeness, cancellations,
and report totals are retained. No timeout increase or schema change is needed.

Verification: 148 focused report, dashboard, analytics, annual-goal, campus-ranking
and demo-dataset tests passed in 383.66 seconds with isolated SQLite databases.
The demo smoke test covers director/coordinator pages and university CSV export.
`git diff --check` and Python compilation passed. Push follow-up: commit
`6696e11` was pushed to `thesis/main` with only the timeout fix and
`tests/test_report_queries.py`. Another 67 focused tests passed against the exact
deployment-branch checkout before push; the remote SHA was verified afterward.
Railway build completion and hosted MySQL/dashboard behavior remain unverified.
No database reset or hosted data changes were performed. Earlier local changes
are preserved, including the separate CSV/PDF security changes in `app/reports.py`.

The push was prepared on `codex/fix-director-report-timeout` in the isolated
worktree under the current chat's visualization directory (`director-timeout-push`).
The original workspace stays on local `main` at `e2e9e6e`, with its existing
uncommitted changes. Its two unpublished UI commits were excluded from this push;
reconcile the new remote timeout commit before a future push from local `main`.

## Demonstration dataset command (30 October 2026)

`reset-and-seed-demo --database railway` provides a read-only
`--dry-run` preview and explicit typed target confirmation. A local follow-up now
clears all demo activity/participation data, historical records, notifications and
activity logs, and deletes every account except `student@psu.edu`,
`coordinator@psu.edu` and `director@psu.edu`. Those three retain IDs/passwords,
profile records, skills/interests and policy acceptances. Reference catalogues and
policy revisions remain; synthetic users are regenerated. Activity titles no
longer have the visible demo prefix. Confirmation is now `RESET ALL DEMO <target>`.
The new fixture
contains 200 events, 5,000 registrations, 4,000 attendance, 200 external volunteers,
150 cancellation requests and SDG mappings across the existing campuses.
Current isolated CLI/import/provisioning checks: 15 passed in 27.23 seconds.
See `docs/qa/DEMO_DATASET_QA.md` for exact scope, target checks, limitations and commands.
The earlier marker-only version is on `thesis/main` as `2872af3`. This broader
reset follow-up is local and not yet published, deployed or run against Railway.
Unrelated security/recovery changes remain local and outside this task.

## Historical status: 29 October 2026

- Password recovery is deployed on the main and demo Railway apps through
  Brevo's HTTPS API. The user confirmed real email receipt, temporary-password
  sign-in, permanent-password replacement and subsequent sign-in on both apps.
  This is user-confirmed verification, not agent inspection of their inbox or
  credentials. See `docs/qa/PASSWORD_RECOVERY_QA.md` for the evidence and limitations.
- Main: `https://psu-volunteer-hub-production.up.railway.app`.
  Demo: `https://psu-volunteer-hub-demo-production.up.railway.app`.
  Both existing MySQL services were restarted with separate user approval using
  their saved configurations and volumes; no import or schema change was made.
  Brevo accepted read-only API requests from both services. API IP blocking stays
  enabled for the two approved app addresses; no key permissions were expanded.
- The deployment repository is `https://github.com/arlrom003/PSU-Volunteer-Hub`,
  remote `thesis`, branch `main`. Recovery release `659500e` and follow-up
  `d940c32` were pushed. Remote `origin` points to the separate
  `Xed-stack/Psu_VolunteerHub` repository; do not assume it is the deployment
  destination. Deployment of `d940c32` was not independently rechecked after push.
- Before that push, 90 selected app tests passed (222 deselected), and the demo
  analytics seed passed an isolated repeat-run check. Seven vendor skill CLI
  tests fail on Windows because required OS file-protection flags are unavailable.
  The older 458-pass full-suite result below is historical, not a full-suite
  result for the latest revision.
- Next recommended work is encrypted off-site database/upload backups and a
  restore drill in a separate environment, including private milestone files.
  Actual 200% browser zoom, screen-reader and physical-phone checks remain open.
  No new backup configuration, restore, policy publication or paid upgrade has
  been performed as part of this documentation update.

Earlier dated entries below are historical snapshots. Their pending Railway,
email and publication statements are superseded by this status where applicable.

## Start here in a new chat

The user can say: **Read HANDOFF.md and continue from the current local files.**

1. Read the current handoff above, `docs/qa/DIRECTOR_DASHBOARD_QA.md`,
   `docs/qa/COORDINATOR_CALENDAR_QA.md`, `docs/qa/SYSTEM_PERFORMANCE_QA.md`,
   `docs/planning/VOLUNTEER_HUB_ROADMAP.md`, `docs/qa/DASHBOARD_REDESIGN_QA.md`, and
   `docs/qa/PROFILE_REPAIR_QA.md`. Inspect `git status` and the actual local changes
   before editing; do not assume GitHub contains the latest iteration.
2. Preserve the dashboard redesign, first-use walkthroughs, volunteer profile
   repair, and any uncommitted changes. Do not discard or overwrite unrelated work.
3. Read the applicable installed skills completely before using them:
   - **`kpi-dashboard-design` and `ui-ux-pro-max`:** preserve metric/scope
     consistency, readable chart evidence, hierarchy, and accessible controls.
   - **`ponytail` (full):** use existing helpers, native controls, and the smallest
     safe, maintainable implementation. Do not sacrifice validation or accessibility.
   - **`antislop` + `antislop-ui`:** apply during implementation, not only after it.
     Retain purposeful PSU styling and complete the delivery gate.
   - **`frontend-design`:** use for interface changes to improve hierarchy,
     typography, spacing, composition, and clear primary actions.
   - **`antislop-human`:** verify contrast, semantic labels, keyboard operation,
     visible focus, and understandable empty/error/selected states.
   - **`antislop-layoutmobile`:** verify intentional mobile reflow, 44px targets,
     long-content wrapping, and contained table scrolling.
   - **`web-design-guidelines`:** review the completed UI against the skill's
     current guidelines, address in-scope findings, and report remaining limits.
   These are installed skill names; resolve their paths from the current session's
   skill catalog rather than assuming a location on another laptop. If unavailable,
   report that limitation; do not silently claim the skill was used or install one
   without authorization.
4. Reuse Bare CSS, the single `static/styles/base.css`, shared role shell/sidebar,
   role stylesheets, and local PSU assets. No Bootstrap/Tailwind migration,
   dependency, new foundation stylesheet, or unrelated redesign without approval.
   Keep the institutional direction: ENERGY 1 / RHYTHM 2 / MOTION 1.
5. Preserve Flask routes, CSRF, authorization, MySQL schema, and cosine
   recommendations unless the next request explicitly changes them. Verify real
   controls and desktop/mobile layouts; distinguish isolated test data from live data.
6. If the user supplied a next task, proceed with it. Otherwise briefly summarize
   the current status and ask which improvement to work on next. Do not commit,
   push, seed, or alter the live database just because this handoff was read.

## Repository and local run

23 October publication follow-up: the user approved committing and pushing the
baseline test reconciliation and its documentation. Local/unpublished and
no-commit/push statements below describe the verification-time snapshot, not a
continuing restriction. Verify actual publication with HEAD and GitHub main.
No production behavior, live database or deployment change is included.

23 October baseline-test reconciliation (local, unpublished): the three failures
were reproduced before editing (3 failed in 9.86s). Only tests and documentation
changed: Director assertions now separate live navigation/export context from
historical forms and verify actual filtered rows; profile assertions identify
Certificate cells within their activity rows, including all ineligible attendance
cases. Production files remain unchanged from be44a31. Focused verification:
97 passed in 233.32s, plus 3 dashboard scope/count checks in 0.35s. Final full
suite: 458 passed in 1141.90s, zero failures/errors/skips. All three baseline
assertions are reconciled without production changes; the automated suite is
green. See docs/qa/REGRESSION_RECONCILIATION_QA.md for evidence.
Earlier counts below remain historical snapshots. Actual browser zoom,
screen-reader and physical-mobile checks remain separate release gates.
No live database access, schema changes, deployment, commits or pushes.

Publication follow-up, 22 October 2026: the user approved committing and pushing
the opportunity journey and registration/cancellation refinement together, before
addressing the three baseline test assertions. This revision includes both QA
reports and their tests. Earlier local/unpublished statements below describe the
verification-time snapshots; confirm actual publication with HEAD and origin/main.
No live database, deployment, policy activation or schema change is included.

22 October registration/cancellation refinement (local, unpublished): activity
links and deadlines now appear in My registrations; cancellation decisions are
separate, private native disclosures. Shared PSU cancellation checks prevent the
attendance/action mismatch and repeat requests after any existing decision under
the user-selected one-request rule. Inline form errors retain values; whitelisted
dashboard context returns to the affected record. No new routes/schema/dependencies.
See docs/qa/REGISTRATION_CANCELLATION_UI_QA.md for final tests, screenshots and manual limits.
Final focused selection: 66 passed in 165.81s, including shared UI structure.
Final uninterrupted full suite: 450 passed, 3 known baseline failures in 1130.79s.
The initial sandboxed attempt could not finish its summary; the final run used
working test-process/temp-folder permissions and had no environment errors.
No new registration/cancellation failures; the full suite is not yet green.
The prior uncommitted opportunity journey is retained. No live DB or Git publication.

22 October opportunity journey (local, not committed or pushed): the approved
listing/details/consent remake is implemented. Public read-only details live at
`GET /opportunities/<int:event_id>`; authenticated joining retains its existing
endpoint and redirects to database-backed confirmation on details. Listing query
keys are whitelisted through Back links and sign-in. Homepage featured details
now use this page; hero/carousel behavior is retained. See docs/qa/OPPORTUNITY_JOURNEY_QA.md
for current verification, screenshots and remaining physical-device/zoom limits.
Final isolated full suite: 413 passed, 3 failed in 1033.25s; all three failures
reproduce on untouched committed baseline 21a0545 (two Director-filter assertions
and profile responsive-cell markup). Focused journey/filter run: 43 passed;
shared UI structure: 6 passed. Do not describe the full suite as green.
No live database writes, migration, dependencies, deployment or publication.
Earlier release approval below does not authorize publishing this new work.

22 October release scope: the user approved committing all current application
changes and requested documentation updates before pushing to GitHub main.
See docs/planning/RELEASE_2026_10_22.md for scope, current verification and remaining gates.
The Coordinator workspace baseline is already in commit 8c22e5f. Earlier
local/uncommitted statements below are dated implementation snapshots, not a
claim that every listed change remains unpublished. Confirm actual publication
with git status/log and the remote rather than treating approval as push success.

Publication note, 18 October 2026: this follow-up revision includes the joining,
authentication/session, homepage timing, campus-filter, and activity-search
improvements plus their QA reports and the preserved roadmap refresh. Earlier
"local and uncommitted" statements below describe their delivery-time snapshots.
Publication revision, 20 October 2026: includes the verified cancellation and
early-check-in/final-attendance repairs, tests, and QA documents. The user approved
commit and push after release verification. Earlier local/uncommitted/pending
statements are delivery-time snapshots; see docs/qa/REPAIR_RELEASE_QA.md for final results.
Copied databases, uploads,
diagnostic scripts, screenshots, and downloaded reports are not included in Git.

- Deployment repository: `https://github.com/arlrom003/PSU-Volunteer-Hub`
- Separate `origin` repository: `https://github.com/Xed-stack/Psu_VolunteerHub`
- Branch: `main`
- Current local workspace: `C:\Users\arlro\Desktop\PSU VOLUNTEER\Psu_VolunteerHub`
- Start MySQL from XAMPP, then run the Flask application with:

  ```powershell
  .\.venv\Scripts\python.exe app.py
  ```

- The expected local URL is `http://127.0.0.1:5000`.

## Completed local work

### Consolidated release preparation (22 October 2026)

- Includes the login/signup remake, session-only login and inactivity timeout;
  retirement of public guest signup; signed-in Help navigation; Director
  live/historical view context; policy source documents; and local Docker and
  backup/restore preparation with QA reports.
- Public event joining now requires PSU sign-in. Authorized coordinator entry
  of external participants and existing signed external management links remain.
- Current focused publication checks: **106 passed in 260.39s**, zero failures;
  see docs/planning/RELEASE_2026_10_22.md for the command and coverage.
  The 393-test full run below belongs to the 21 October timeout snapshot, not
  an assertion that all later changes received a new full-suite/browser review.
- No live policy publication, migration, seed, cloud deployment or paid hosting
  change is part of this release operation. Local attachments, credentials,
  database exports, runtime uploads and private QA artifacts stay out of Git.
- Next unfinished gate: full regression on this combined revision, then remaining
  real-browser accessibility checks. Railway remains deferred pending approval.

### Coordinator workspace refinement (22 October 2026, local)

- Coordinator management now prioritizes attendance, groups edit, milestone-upload,
  and announcement work in a native More actions disclosure, and keeps permanent
  activity removal visibly separate with its existing confirmation.
- Attendance presents today's activities and the next scheduled activities first,
  then the full campus picker, plain-language timing guidance, roster totals, and
  native-confirmed bulk present/absent controls. Save remains the only persistence
  action; server timing, campus scope, CSRF, and attendance validation are unchanged.
- Create Activity is staged into Activity details, Volunteer requirements, and a
  native Additional settings disclosure. Optional values reopen the disclosure
  after validation errors. The mobile action bar keeps Cancel and Publish Activity
  reachable with safe-area spacing.
- Authenticated operational tables reflow to labelled records on mobile. Dense
  reports keep readable columns in a labelled internal scroll region; desktop
  tables remain unchanged.
- Verification: `tests/test_responsive_tables.py` passed 4 focused checks and
  `tests/test_create_activity_form.py` plus three existing create/scope checks
  passed 5 focused checks. Compilation and whitespace checks passed. Temporary
  local previews checked the form at desktop, 390px mobile, and a 200%-equivalent
  narrow viewport; no live database data was created or changed.

### Inactivity timeout (21 October 2026, local)

- User chose 30-minute inactivity expiry with a 1-minute warning for all roles.
  Shared server guard, non-renewing GET /auth/session, CSRF-protected renewal,
  native warning in all three layouts and explicit inactivity sign-in message.
- Keeps signed-cookie/session-only authentication, auth_version invalidation,
  policy gates and existing role authorization. No DB migration or live writes.
  Legacy sessions get first-request grace; no central revocation store added.
- See docs/qa/SESSION_IDLE_QA.md and tests/test_session_idle.py. Final 20 focused checks
  and 7 Node checks passed. Browser role/workflow/mobile/keyboard/multi-tab checks
  completed on isolated SQLite; preview stopped. Final uninterrupted full suite:
  **393 passed in 986.10s**, zero failures. Syntax and diff checks passed.
  Preserve the uncommitted login/signup remake and docs/policy files.
- Railway, live policy publication, commits and pushes remain outside this task.

### Railway thesis-demo preparation (latest local work)

21 October follow-up: Docker image successfully built and tested locally.
Network-isolated Gunicorn startup, upload symlink and public/private probe plus
synthetic SQLite data persistence across two containers passed. 18 focused tests
passed in built Linux environment. Both smoke containers stopped; synthetic
volume retained. See docs/operations/DOCKER_DEMO_QA.md. Supersedes engine-stopped/build-pending
notes below. No cloud writes, original DB access, commit/push or paid upgrade.
Next: inspect actual Railway trial allowance before creating demo services.

- User has Railway account; aim is separate synthetic thesis demonstration, no
  paid upgrade authorized. Dockerfile/.dockerignore prepared with explicit code
  allowlist, Python 3.11, existing dependencies, Gunicorn wsgi:app and PORT.
- App volume design: /data/public via static/uploads symlink, /data/private for
  milestones. Requires actual mounted /data volume plus separate MySQL volume;
  trial vs ongoing Free limits must be checked before cloud creation.
- See docs/operations/RAILWAY_DEMO_DEPLOYMENT.md. 20 focused deployment/startup/provisioning checks
  passed. Docker CLI installed but Linux engine stopped; no image build or cloud
  deployment verified. No legacy railway.json (deprecated per current docs).
- Pending backup documents preserved. No source DB changes, cloud writes, image
  upload, commit/push or paid upgrade. Next: start Docker Desktop to build/test
  the image, inspect Railway trial allowance, then approve scoped demo deployment.

### Backup/restore drill (latest local work)

- Added docs/operations/BACKUP_RESTORE_RUNBOOK.md and docs/operations/BACKUP_RESTORE_QA.md. Native MariaDB dump
  restored into new psu_volunteer_restoreqa_20261020_0bbf28ad: all 31 schemas and
  1,167 row fingerprints matched; 2 public uploads matched after file restore.
  Original DB and upload fingerprints unchanged. Private upload root had 0 files.
- Restored ORM queries and production login-page HTTP test-client smoke passed.
  No actual user authentication, browser or hosted TLS claim. No app-code change.
- Restricted plaintext artifacts outside Git retained under visualization folder
  backup-restore-drill-0bbf28ad; credentials temporary/removed. No commit/push or
  deletion. Not encrypted off-site recovery; private files, independent-host
  restore, scheduling/retention/alerts, encryption/key recovery remain gates.

### Explicit production initialization (latest local work)

Publication follow-up: user approved commit/push after the 352-test full run and
actual disposable MariaDB verification. Local/pending-publication notes below
are prior snapshots. No deployment or original database changes authorized.

Final regression follow-up: **352 passed in 885.51s**, one uninterrupted full
run with approved execution permission and fresh private QA temp directory.
No code/assertion edits required; scoped diff reviewed and diff check passed.
Ready for user commit/push approval. No publication or database changes in this
regression turn. See docs/operations/PRODUCTION_INIT_QA.md; earlier full-suite-pending notes below
are superseded. Hosting/recovery and historical exposure gates remain open.

MariaDB follow-up: verified on new disposable
`psu_volunteer_initqa_20261020_bfdd5f4c`: 31 tables, one working Admin, reference
catalogues only, no events/participation. Wrong target/decline/repeat refused.
HTTPS-scheme CSRF test-client login and Admin dashboard passed (not hosted TLS).
All original 31 table fingerprints unchanged, 1,167 rows. Test database retained;
no credentials saved. See docs/operations/PRODUCTION_INIT_QA.md. This supersedes the earlier
MariaDB-pending note below; full suite and deployment still pending.

- Added `flask --app wsgi:app init-production --database EXACT_EMPTY_NAME`.
  Production-only, exact configured database match, empty table/view guard,
  interactive confirmation and private password/confirmation (minimum 12 chars).
- Creates current model schema, existing institutional reference catalogues and
  exactly one Admin, no demo users/events. Existing reference helpers optionally
  defer commit so provisioning data commits together. Normal dev/test behavior
  retained. Production startup itself still performs no automatic writes.
- Failure rolls back data but may leave MySQL/MariaDB DDL; no automatic drop,
  retry or existing-schema resume. Requires one offline operator on a new target.
- Tested only isolated SQLite, including first-Admin login and fail-closed cases.
  Final provisioning/startup/app-init/historical-import selection: **24 passed**.
  Full suite not rerun. `git diff --check` passed (line-ending notices only).
  No actual database initialized, migration applied, commit/push or deploy.
  See tests/test_production_init.py and README. Actual MariaDB fresh-target
  verification remains required before deployment; historical dump issue deferred.

Publication revision, 20 October 2026: the user approved commit/push of production
startup safety, its regression tests, documentation and the SQL tracking removals.
Local/staged/uncommitted statements below describe the implementation snapshots.
The SQL files remain locally ignored; no history rewrite or database changes.
Fresh production provisioning, historical dump exposure and hosting/recovery
verification remain unfinished. Startup/app-init checks rerun: 12 passed.

### SQL dump tracking cleanup (latest local work, 20 October 2026)

- Removed Database/psu_volunteer_hub.sql and Database/psu_volunteer_hub_latest.sql
  from the Git index only. Both local files preserved; existing Database/*.sql
  ignore rule retained. Removal is staged, not committed/pushed.
- Verified both files still exist with identical before/after SHA-256 hashes,
  neither remains in git ls-files, and git check-ignore covers both.
- No history rewrite, live database changes, or account/password changes. Prior
  commits and current GitHub main still expose the dumps until separately handled.
- README and Database/README.md explain synthetic development setup, incremental
  migrations, and the remaining fresh-production schema/provisioning requirement.
  Preserve the pending production-startup work alongside this staged removal.

### Production startup safety (latest local work, 20 October 2026)

- `wsgi.py` explicitly selects production; default factory respects `APP_ENV`
  (development when unset) and rejects unknown names. Direct `app.py` refuses
  production development-server use and no longer forces debug on.
- Production factory skips `create_all` and all automatic seeds, including demo
  privileged accounts. Existing accounts are not changed. Development/testing
  initialization retained. No database migration or actual provisioning performed.
- Initial schema/reference-data/Admin provisioning is now a mandatory explicit
  deployment step, not a silently seeded production account. See README startup
  section and tests/test_production_startup.py. No deploy/commit/push authorized.
- Verification: production-startup tests plus existing app-init tests: **12 passed**
  in isolated SQLite. Production tests trap all initialization/seed calls and
  confirm no tables created. Development still creates 6 demo users / 9 events.
  Full suite and actual Linux/WSL Gunicorn/HTTPS deployment not rerun for this change.
- Remaining audit gates: tracked SQL dumps/history exposure, actual host/HTTPS/
  proxy/SMTP/uploads configuration, and full backup/restore verification.

### Release verification follow-up (20 October 2026)

Both local repairs now passed browser retesting on the existing disposable
MariaDB copy, with CSRF enabled and current repository static files. Early
check-in stayed Confirmed/Present; final attendance changed that same record to
Completed/Present without duplication. Desktop cancellation approval and mobile
keyboard rejection persisted correct decisions, notes, reviewers, audit entries
and notifications. Original database access was read-only; before/after counts
matched (31 tables / 1,167 rows), with no QA fixtures in the original.
See docs/qa/REPAIR_RELEASE_QA.md for automated results and isolation limits.
Automated: 334 collected; full run 328 passed plus six environment-blocked
outcomes, then Node/profile rerun 20 passed (14 overlapping), resolving all six.
All 334 have passing outcomes across runs, not one uninterrupted green run.
This supersedes earlier copied-MariaDB-pending notes below. No commit or push.

### Attendance timing repair (20 October 2026)

Latest approved refinement: check-in now opens exactly 30 minutes before start.
Before effective end, Present records attendance but leaves registration Confirmed
and certificate-ineligible. Coordinator must save final attendance at/after end;
legacy no-end activities retain the start fallback. This supersedes the original
end-only locking policy below. See the early-check-in follow-up in
docs/qa/ATTENDANCE_TIMING_QA.md. No automatic background finalization or migration.

- Attendance writes now require the scheduled end to have arrived, falling back
  to the start for legacy activities without an end. Exact-boundary saves are
  allowed. The server rechecks every POST before any attendance mutation.
- Upcoming/ongoing activities show the opening time and disabled native controls.
  Existing records are preserved; no retrospective data correction was performed.
- Verification: 56 broader attendance/external-participant/UI checks passed,
  one added external timing case passed, then the final timing/cancellation/UI
  run passed 22 checks. Browser confirmed future/ongoing locks and ended/legacy
  saves in isolated CSRF-enabled SQLite, plus contained 390px mobile layout.
- No migration, new dependency, commit, push, or source database writes.
  MariaDB was stopped; copied-MariaDB rerun and full suite remain pending.
  See docs/qa/ATTENDANCE_TIMING_QA.md. Next: verify both repairs on the disposable
  MariaDB copy and run the full regression suite before publication.

### Cancellation decision submission repair (20 October 2026)

- Fixed the shared form loading-state script, not the cancellation route.
  The clicked submit button retains its native name/value; `aria-disabled`
  marks the loading button while a form-level busy guard blocks repeat submits,
  including the other decision and implicit Enter. Existing spinner/busy feedback
  and pageshow restoration remain. Already-cancelled submits and opt-outs are left alone.
- Approval/rejection retain CSRF, campus/role checks, review notes, reviewer/time,
  registration state, audit entries, notifications, and final-decision safeguards.
- Verification: **18 backend/coordinator/UI checks passed**, plus **6 JavaScript
  behavior checks**, also passing through their pytest wrapper (**1 passed**).
  The JavaScript checks reproduced the bug before the fix. No new runtime dependency.
- Actual browser: desktop Approve and 390px keyboard Reject succeeded; both notes
  persisted and pending queue became empty. No console errors or mobile overflow.
- MariaDB was stopped (connection refused), including outside the sandbox.
  Browser verification therefore used an isolated CSRF-enabled in-memory SQLite
  preview, not the existing MariaDB copy. MariaDB-copy retest and full suite remain
  pending; no source database was started or changed. Preview was stopped/closed.
- Local/uncommitted, no push or migration. See docs/qa/CANCELLATION_REPAIR_QA.md.
  The future-attendance/certificate-eligibility issue is not part of this fix.

### Four-role browser QA on an actual-data copy (18 October 2026)

- User approved a disposable local MariaDB copy and dedicated role test accounts.
  `psu_volunteer_browserqa_20261018_a14c` matched all 31 source tables / 1,156 rows
  before fixtures. Server used localhost, CSRF, suppressed email, and copied uploads.
- Volunteer, Coordinator, Director, and Admin core browser workflows were exercised.
  **Two confirmed issues remain unfixed:** cancellation approval loses its named
  submit-button decision through the shared submit-state script; future activity
  attendance can immediately produce Completed/certificate-eligible participation.
- See docs/qa/ROLE_BROWSER_QA.md for reproduction steps, code evidence, role-by-role
  coverage, sampled authorization checks, evidence, and untested workflows.
- Original database connections were read-only. Post-review original counts and
  all 18 read-only report checks still passed; no QA accounts/activities existed
  there. No source migration, seed, password reset, or application-code fix.
- Test server stopped and browser closed. The disposable database and copied
  files remain locally for reproduction; do not publish copied personal data.
  No commit or push. Fixes require the user's next approval.

### Director live multi-campus filtering (18 October 2026)

- Director/Admin live analytics uses alphabetized native campus checkboxes with
  include/exclude modes. No choices means all campuses; exclusion retains
  unassigned activities. New live choices use repeated `campus` parameters.
- Live totals, comparisons, trends, SDG mapping, report pagination, downloads,
  and sex-disaggregated attendance use the selected live activity scope.
  CSV/PDF metadata names the selection and mode. Historical/award forms retain
  every repeated live choice when submitted.
- Historical reports and all-time home-campus affiliation evidence keep their
  separate single `campus_id` selection. Existing URLs using only `campus_id`
  still scope the live report; new `campus_mode`/`campus` parameters take
  precedence. Clear restores the unrestricted page.
- Invalid new campus choices/modes return an inline recoverable HTTP 400 with
  no live rows. Invalid CSV/PDF requests return HTTP 400, never a broader report.
- Coordinator routes remain account-campus scoped and ignore the new inputs.
  No new campus records, migration, dependency, foundation stylesheet, or JS.
- Isolated SQLite browser checks covered native keyboard inclusion/exclusion,
  invalid-choice recovery, desktop and 390px mobile. All campus targets were
  44px high; page widths matched the viewport. See docs/qa/ANALYTICS_CAMPUS_QA.md.
- Everything remains local and uncommitted; no live database change or push.
  Reporting/analytics/UI regression rerun: **68 passed**; final-code follow-up:
  **3 passed**, including an additional all-excluded/legacy-link case.

### Live activity-name search (18 October 2026)

- Director/Admin and Coordinator analytics now have a native GET search field.
  It matches a literal, case-insensitive title substring; surrounding whitespace
  is ignored. Blank search retains the existing report scope.
- The shared report builder applies search before totals, chart summaries,
  ten-row Director pagination, and CSV/PDF exports. Downloads record the search
  in metadata. Date ties use record ID for stable paging.
- Coordinator scope still comes from the authenticated account, never the URL.
  Director sex-disaggregated attendance also honors the title search. Historical
  source reports, annual recognition, and independently scoped profile/readiness
  evidence retain their existing scopes. No new View all interaction was added.
- Browser verification used isolated in-memory SQLite with CSRF enabled:
  desktop and 390px mobile, Enter submission, empty result, and Clear recovery.
  Mobile input height was 44px; page client/scroll widths both 375px.
- See docs/qa/ACTIVITY_SEARCH_QA.md for automated evidence and verification limits.
  Reporting/analytics/UI regression run: **57 passed**; final-code follow-up
  after attendance-table alignment: **3 passed** (including one additional case).
  All previous work is preserved. No migration, dependency, live database write,
  commit, or push.

### Opportunities campus filtering (18 October 2026)

- Public and signed-in Opportunities support alphabetized native campus
  checkboxes with include/exclude modes. No selection means all campuses.
- Repeated `campus` query parameters preserve selected campuses with search,
  category, mode, and pagination. Existing single-campus URLs remain supported.
  Exclusion keeps unassigned activities visible. Invalid/stale choices show a
  recoverable error and do not silently broaden results.
- Native disclosure, 44px controls, blue keyboard focus, mobile reflow, and a
  guest skip link reuse the existing role shell and base.css. No filter JavaScript,
  dependency, migration, or new stylesheet was added.
- Final focused verification: **49 passed**. Guest/volunteer desktop, tablet,
  mobile, long-name, and script-blocked browser checks passed. See
  `docs/qa/CAMPUS_FILTER_QA.md` for evidence and limits. The last full suite (277 passed)
  predates this enhancement; it was not rerun for this scoped change.
- All work remains local and uncommitted. No live database change or push.

### Admin password-reset repair (18 October 2026)

- Self-reset commits the password and audit entry, clears the active session,
  expires the remember cookie, and redirects to sign-in with an explicit success
  message explaining that the new password is required.
- Resetting another account preserves the acting admin's session and increments
  only the target's authentication version. Old target sessions expire on their
  next request, including remembered sessions in other browsers.
- Session clearing now precedes Flask-Login logout so its remember-cookie
  deletion flag survives. Existing authentication-version enforcement remains.
- The former failing assertion is replaced by separate self/other reset tests.
  **Six focused cases passed**, covering volunteer/admin targets, old/new
  passwords, remembered sessions, audit actors, short passwords, and CSRF.
- Final full suite: **277 passed, zero failures** in 728.56 seconds. This includes
  all recent joining, redirect, homepage timing, dashboard, analytics, and profile
  regression checks. Run with `python -m pytest tests -q -p no:cacheprovider` and
  a dedicated temporary test directory; Windows sandbox temp-folder permissions
  required running outside the sandbox. Test databases remained isolated SQLite.
- `git diff --check` passed. No migration, runtime dependency, live database
  change, commit, or push. Previous QA documents retain their historical results;
  the former Admin reset failure is resolved by this follow-up.

### Homepage completed-activity timing (18 October 2026)

- Completed story cards use the scheduled end time when recorded, falling back
  to the start time for legacy activities without an end. This is schedule-based
  classification and does not change verified participation or recognition.
- An activity qualifies at its effective end time. The three cards are ordered
  by latest effective end, with a stable record-ID tie-break. Featured activities
  must start strictly in the future, avoiding overlap at the exact start boundary.
- The ongoing-activity regression failed before the fix. Final verification:
  **32 public-experience, homepage joining, and UI-structure checks passed** in
  isolated SQLite, including eight new schedule/order cases. Existing layouts,
  assets, empty states, and historical/live data separation are unchanged.
- No migration, dependency, live database change, commit, or push. Full suite and
  browser visual checks were not rerun for this query-only change.

### Authentication return destinations (18 October 2026)

- Login and every Terms/Privacy continuation validate return destinations through
  one `_safe_next_url` helper. Only root-relative paths are accepted; external
  URLs, protocol-relative URLs, backslashes, and control characters (including
  encoded variants) fall back to the authenticated account's role dashboard.
- The login form retains `next` when submitting. A required Privacy Notice
  preserves the requested activity path/query after Terms acceptance.
- Verification: **41 authentication/return-flow tests and 16 compatibility tests
  passed** in isolated SQLite. The final URL guard also passed a separate attack
  vector rerun. Coverage includes all four role fallbacks, real rendered form
  submission, CSRF, policy acceptance branches, and return to agreement review.
- `git diff --check` passed. No visible UI redesign, migration, dependency, live
  database change, commit, or push. Full suite was not rerun; the existing Admin
  self-password-reset assertion remains outside this change.

### Joining flow repair (18 October 2026)

- Homepage featured-card and activity-dialog `Join Now` links open the existing
  agreement/NDA review screen before registration is submitted.
- The PSU registration route rejects both GET and POST requests at or after the
  activity start, including a submission from a previously opened review screen.
  A rejected request cannot restore a cancelled registration or replace its
  recorded agreement/NDA acceptance.
- Changed homepage action controls use PSU blue keyboard focus outlines.
- Verification: **19 volunteer-flow tests and 55 compatibility checks passed**
  using isolated SQLite. Desktop/mobile browser review and a successful preview
  registration were checked with CSRF enabled. See `docs/qa/JOINING_FLOW_QA.md`.
- No migration or live database change. Changes remain local and uncommitted;
  the pre-existing roadmap refresh is preserved.

### Volunteer profile repair (18 October 2026)

- `/profile` now uses the shared PSU header, bounded 96px photo, actual account
  details, separate interests/skills checkbox grids, accessible info tips,
  navigable recommendations, and five-row recent registration history.
- Name/email and other personal account details remain read-only. The unsupported
  `Verified volunteer` badge and duplicate read-only skills panel were removed.
- Registrations, verified present attendance, and completed participation are
  distinct counts. Completed participation requires completed registration status
  and present attendance, matching certificate eligibility. Count-based profile
  milestones use that count and are explicitly separate from Director recognition.
- Invalid submissions preserve submitted checkbox selections and show inline
  errors without changing stored preferences. Missing catalogs disable saving.
- JPEG/PNG/WebP uploads remain limited to 3 MB. A successful database commit
  precedes old-photo deletion; failed saves roll back and clean newly created
  files. Cleanup cannot remove shared assets or files outside the profile folder.
- Profile-specific CSS lives in `static/styles/volunteer.css`; no migration,
  dependency, framework, or profile JavaScript was added. Cosine matching remains.
- Latest verification: **19 focused profile tests passed**. Full suite:
  **227 passed, 1 known failure** in `TestAdminUserManagement.test_admin_reset_password`.
  That assertion expects a self-reset success message after redirects, but resetting
  the password invalidates the active session and reaches sign-in. It was not
  changed as part of the profile repair.
- Browser checks used isolated SQLite previews, not live MySQL. Desktop, tablet,
  390px mobile, keyboard controls, long names, and contained history scrolling
  were checked. Temporary preview servers were stopped afterward. See
  `docs/qa/PROFILE_REPAIR_QA.md` for evidence and explicit verification limitations.

### Director / Coordinator reporting redesign (18 October 2026)

- The two management dashboards and analytics screens share the PSU role shell, reusable heading/KPI/chart macros, and native information disclosures. Shared styles live in `static/styles/role-shell.css`; `base.css` remains the only global foundation.
- Live analytics has one filtered KPI strip. Campus/category comparisons, engagement trends, SDG mapping, composition, report pagination, and exports derive from the same `build_events_report` rows through `app/dashboard.py`. Historical aggregates retain a separate labelled source section and their own exports.
- Supplemental evidence states its scope: recognition is university-wide for the selected calendar year; profile demographics/affiliation and campus readiness/snapshot panels retain their independently labelled scopes.
- `/analytics` retains the ten-row live report and preserves every selected query parameter in pagination and CSV/PDF links. Coordinator reports remain restricted to the signed-in coordinator's campus.
- All four roles now use `static/scripts/first-use-tour.js`: native modal dialog, spotlight, keyboard controls, mobile coach sheet, and visible target selection. The former static Volunteer guide is removed. Help offers a plain `Show dashboard guide` replay link.
- `POST /guide/dismiss` is authenticated and CSRF protected and updates only `current_user.first_use_guide_dismissed_at`. The old volunteer dismissal URL remains compatible. Skip, Finish, and Escape share persistence; `?tour=1` replays without changing the stored timestamp.
- No new migration is required. Existing databases must already have `migrations/20260916_first_use_guide.sql` applied. This work adds no framework, runtime dependency, or database seed.
- Browser verification uses an isolated in-memory SQLite preview on port 5055, with CSRF enabled. This preview does not modify the deployment's MySQL data.
- Verification: 212 tests passed with the existing Admin self-password-reset message assertion still failing; final focused report/workspace/UI checks passed (10 tests). See `docs/qa/DASHBOARD_REDESIGN_QA.md` for browser evidence, the design gate, and native zoom/reduced-motion verification limits.

- Volunteer dashboard lists personal registrations, lets volunteers cancel eligible future registrations, and supports re-registration after a cancellation when capacity remains.
- Coordinators can permanently remove activities in their campus. PSU volunteers with registrations receive in-app cancellation notifications.
- Responsive sidebar behavior is mobile-only at 767px and below; mobile logout is a visible red outlined action.
- Historical participation remains visible in explicitly labelled source panels. The Director home campus comparison uses historical aggregates when live registrations are absent; filtered analytics comparisons use live report rows and do not silently substitute a different scope.
- Admin category management supports create/delete; deleted categories move affected events to `General` and notify the event creator or campus coordinators.
- Admin analytics is hidden from the admin interface while the route/template implementation remains available.
- The public `/opportunities` page now uses shared shell styling, responsive opportunity cards, CSRF-protected registration forms, and a clear `Registered` state for existing volunteer sign-ups.
- Analytics no longer displays or exports service-hour values; registration and attendance counts are the participation measures used throughout the UI and reports.
- The `seed-demo-analytics` Flask command creates idempotent presentation data across campuses, categories, registrations, and attendance without overwriting existing records.
- Phase 4 now includes an append-only Admin Activity Log, validated CSV user import/export (without password hashes), and versioned Terms of Use. An admin publishes the active terms revision; new registrations accept it during sign-up, while existing users are redirected to accept it before continuing.
- Accounts can be deactivated, request reactivation through the login flow, be reviewed in a Deactivated Users tab, and be permanently deleted manually after 30 days. Safeguards protect the last active admin and the current admin account.
- The roadmap in `docs/planning/VOLUNTEER_HUB_ROADMAP.md` records proposed future work. It is not implemented.
- Director demographics, SDG, and recognition are now implemented locally: volunteer sex is required at registration (existing volunteers complete it once after sign-in), coordinators tag activities with the official 17 SDGs, and Director Analytics shows sex-disaggregated verified participation plus calendar-year Top 5 recognition.
- Recognition is informational only: volunteers rank by verified present attendance then completed activities; campuses rank by verified attendance rate then verified present attendance. External, cancelled, absent, unverified, and historical aggregate records are excluded.

## Database requirement

Apply `migrations/20260903_admin_categories_and_deactivation.sql` to the configured MySQL database before testing the administration features on a fresh database. It adds activity categories, event creator ownership, and deactivation/reactivation fields.

Also apply `migrations/20260912_add_audit_logs.sql` and `migrations/20260912_add_terms_revisions.sql` for the Phase 4 audit and policy features on an existing database.

Apply `migrations/20261016_director_demographics_sdgs.sql` before using the Director demographics and SDG features against an existing MySQL database. Then restart Flask so the built-in SDG catalogue seed can verify the 17 official goals.

Apply `migrations/20261016_security_hardening.sql` before deploying the security update to an existing MySQL database that lacks those changes. It adds session-version invalidation, database-backed authentication throttling, and password-reset tokens. Production also requires `SECRET_KEY`, `DATABASE_URL`, HTTPS behind a trusted proxy, a writable `PRIVATE_UPLOAD_FOLDER` outside the web root, and configured email delivery. The Railway apps use Brevo's HTTPS API; see `docs/qa/PASSWORD_RECOVERY_QA.md`. Do not rerun migrations on an existing hosted schema without comparing it first.

Historical CSV data can be imported with:

```powershell
flask import-historical-activities data/historical_activities_2020_2025.csv
```

For a local panel/demo dashboard with live registration and attendance charts:

```powershell
.\.venv\Scripts\flask.exe seed-demo-analytics
```

The command is safe to rerun. It creates records titled `[Demo Analytics] ...` only when they do not already exist. Run it only on a deliberately isolated development/demo database. Git transfers source, migrations and synthetic fixture code, not private SQL exports or a running database. If authorized data transfer is required, use an access-controlled encrypted backup outside Git and verify restoration separately; do not publish local full dumps.

## Recommended first checks

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
git status -sb
```

Then manually check:

1. A volunteer can register, cancel before the event start, and see the registration history.
2. A campus coordinator can only delete activities from their own campus.
3. A coordinator can create an activity using the staged form, expand Additional settings, and retain optional values after an invalid submission.
4. A coordinator can open More actions, use the activity controls, and see removal separated from routine actions.
5. A coordinator can open attendance on mobile, review the roster, and reach the final Save action without page-level horizontal scrolling.
6. A deactivated user sees the reactivation-request modal after valid credentials.
7. An admin can review Deactivated Users and categories without an Analytics navigation item.
8. The sidebar hamburger and red logout action render correctly at a mobile width and remain hidden/compact on desktop.

## Next recommended work

### Director demographics, SDG, and recognition phase

Implemented locally; apply the migration noted above before using it with an existing MySQL database. The policy lifecycle, cancellation review, Coordinator/Director calendars, accomplishment reporting, and first-use guide are already implemented. Apply `migrations/20260912_policy_lifecycle.sql` and `migrations/20260916_first_use_guide.sql` to an existing MySQL database before using those features there.

1. **Sex-disaggregated data**
   - Registration supports `Male`, `Female`, and `Prefer Not to Say`; legacy missing values remain `Not recorded`.
   - Redirect existing volunteers with no recorded value to complete it before accessing their dashboard.
   - Add a Director-only sex filter plus clearly labeled sex-disaggregated participation chart/table. Legacy records remain `Not recorded` until completed.

2. **Sustainable Development Goals (SDGs)**
   - [x] Seed the official 17 UN SDGs as a catalog.
   - [x] Let coordinators assign all applicable SDGs to an activity through a many-to-many relationship.
   - [x] Show assigned SDGs in the live report and PDF/CSV exports, with a Director SDG filter.
   - [ ] Show assigned SDGs in activity details/calendars and add a dedicated participation-by-SDG comparison when that reporting view is needed.
   - Keep historical aggregate records separate; never infer SDGs for them.

3. **Automatic annual recognition**
   - Add a Director-only calendar-year selector and Top 5 recognition lists.
   - Rank Outstanding Volunteers by verified present attendance, then completed activities; equal values share a rank.
   - Rank Outstanding Campuses by verified attendance rate, then total verified present attendance.
   - Exclude registrations without verified attendance, absences, cancellations, external participants, and historical aggregate data. The labels are informational; PSU retains final award approval.

4. **Verification**
   - Add a versioned MySQL migration for sex, SDG catalog, and the event–SDG relationship.
   - Test registration/profile completion, Director-only authorization, multi-SDG event editing/filtering, reporting, ranking order/ties/year scope, and zero-data states.
   - Run the full pytest suite and check Director analytics at desktop and mobile widths.

QR attendance, SMS/email, SIS integration, financial features, and automatic account purging remain out of scope.

## Working-tree note

This repository has accumulated related user-requested changes in one working tree. Preserve existing modifications and avoid reset/checkout commands that discard changes. Use migrations for schema changes and add regression tests with each feature.
