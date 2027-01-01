# Career readiness and portfolio projects

Open **Career readiness** from the sidebar. Choose a role or select **All skills**.
The same verified evidence supports each profile. A change of role does not create credit.

## Read the profile

The [role requirements](../../allsafe_ops/skills.py) use the existing 56 skills.
These are recommended training targets based on the [market analysis](job-market-gap-analysis.md) and the [competency framework](competency-framework.md).
They do not predict employment, client acceptance or certification.

| Role | Targets | Level 4 tasks | Example interview topic |
|---|---:|---|---|
| Linux Systems Administrator | 17 | Services, storage capacity, incident response | Diagnose a service that fails after reboot |
| Linux Application Support Engineer | 14 | Logs, database diagnosis, incident response | Trace a transaction timeout |
| Infrastructure Support Engineer | 12 | Restore, network diagnosis, incident response | Isolate connectivity after guest recovery |
| Web Hosting Support Engineer | 12 | Proxy and TLS, DNS | Diagnose a certificate mismatch after migration |
| Cloud Operations Engineer | 13 | Cloud, network diagnosis, monitoring | Separate an access denial from a timeout |
| Junior DevOps Engineer | 12 | Containers, application deployment | Compare a tested build with the deployed image |
| Freelance Linux Administrator | 11 | Restore, incident response | Handle a request outside the approved scope |
| Infrastructure Security Engineer | 13 | Effective access, hardening, logs, incident response | Change access policy with console recovery |

All remaining targets require level 3. The two original profiles retain their thresholds.
Every skill carries equal weight. **Coverage** counts current assessments, including failures.
**Role readiness** counts current results at or above the target. Each percentage uses all requirements.
See the [evidence rules](readiness-pilot.md#grading-and-history) for expiry, retries and history.

Select **Unmet targets** to identify gaps. **Beyond catalog** shows targets above the highest supported assessment level.
The 40 placements cover all 38 distinct role targets. Two additional samples cover scheduling and shared file services.
Beyond catalog can be empty. An empty list there says nothing about which skills you have demonstrated.
Use Unmet targets for your actual gaps. A full score describes performance on the supported training samples only.
The measures omit skills outside the registry, such as contract negotiation and specific cloud identity products.
Use a project to rehearse those tasks. Ask a qualified reviewer to evaluate real work separately.

## Plan a session

1. Use **Needs review** to check expired evidence and retries. Expand a skill to compare its peak and current levels.
2. Start the suggested lesson or an available placement. Existing lesson prerequisites still apply.
3. Use **Next client assignment** for a related draft or a new brief.
   The ranking favors relevant drafts, then missing access, hardening, firewall and recovery skills, then other role gaps.
   An estimate uses the upper effort bound divided by your weekly hours, rounded up.
4. Open **Interview practice**. Write an answer before you compare the reasoning. Explain a false lead and a rollback trigger.
   Answer the follow-up without notes. The role rehearsal sends no answer to the server. Leaving the page clears it.
   The separate SQL interview course retains its existing progress.
5. Check **Recent evidence and portfolio** for current skills, the last five closed placements and completed workbooks.

For eight hours this week, try two hours of lessons, one independent assessment and three hours on a project.
Reserve one hour for an incident and one for handover review and interview practice. Continue a long project next week.

## Interpret incident performance

Open **Incident performance**. These counts span all simulated difficulties, roles and dates for your account.
Rehearsal data describes a model. It does not validate a real VM or raise a verified skill level.

| Metric | Rule |
|---|---|
| Attempted | Count each accepted ticket once. A ticket waiting for acceptance contributes nothing. |
| Pending | Accepted tickets without completed cleanup, including retries and recovery holds. |
| Excluded | Cancellations after acceptance, errors, ungraded legacy verdicts and expired rehearsal sessions. The lease may expire offline. |
| Concluded | Released assessed outcomes plus surrenders and standard mock expirations. |
| Independent | Resolved tickets meeting all independent assessment gates divided by concluded cases. |
| First submission restored | First verdict resolved divided by concluded cases. Hints do not change the service result. |
| Supported diagnosis | Latest released score with verified cause evidence divided by cases with a released score. |
| Hint use | Accepted tickets with help divided by all accepted tickets. The distribution counts the highest hint on each ticket. |
| Time | Active seconds on resolution. Show the median overall and mean per difficulty. Separate tickets with and without hints. |
| Repeated gaps | Up to five skill and assessment dimension pairs with missing checks in at least two released assessments. |

A dash means no observations. Time without hints does not prove independent performance.
The suggested exercise repeats the level with the most concluded cases below the independent standard.
With no such gaps, independent results advance the suggestion from beginner to intermediate to advanced.
Select **Open incident queue** and choose that difficulty and category.

## Prepare a client deliverable

Choose **Portfolio projects**. The [15 fictional clients](pathway-catalog.md#portfolio-backlog) have separate workbooks.
Search by skill or client and filter by status.

1. Read the client need, constraints and suggested architecture. Select the environment that you actually used.
   Proxmox practice permits only the offline model. Use synthetic records and no production connections.
2. Specify scope, exclusions, cost, approval and the change window. Use **Save draft** before leaving.
   Return to the same account to resume. If another tab saved first, copy your unsaved notes and reload.
3. Complete the implementation and failure drill. Record the expected and observed result for each acceptance test.
   Mark only checks you performed. State whether you used a design model, local fixture or disposable guest.
4. Document the decision, safe reversal and cleanup. Give a client walkthrough. Assign support ownership and list open risks.
5. Score each dimension from 0 to 100. Give full marks only for repeatable evidence.
   The default weights are 35% execution, 30% troubleshooting, 15% knowledge, 10% documentation and 10% safety.
   Each workbook keeps its assessment policy. All five marks must be positive.
6. Complete all three tests. Record actual hours and separate evidence for each dimension.
   The default overall threshold is 80. Full safety credit, handover review and a privacy check are mandatory.
7. Select **Complete project** and **Preview Markdown**. Saving a draft later reopens the project and disables its preview.

These are self-reviews. The server checks required fields, weights and gates. It cannot inspect external results or certify the writing.
Use the **GitHub README template** for your repository and **Zchown Labs episode outline** to prepare a demonstration.

## Export safely

For an incident, open a released debrief with a validated submission. Select **Preview case study**.
A surrender without a submission has no report. Earlier restoration-only cases cannot claim independent credit.
The summary describes observed actions, validated results and assistance. A supported diagnosis can appear only after review.

For both formats, review the exact Markdown and confirm that the claims and privacy are correct. Select **Download Markdown**.
The browser saves that preview locally. There is no publication step.
The server uses reviewed descriptions, fixed choices and numbers. It omits raw notes, identities, actual addresses, commands and attachments.
Add separately reviewed work samples before sharing. Keep private working files out of public repositories.
The original **Competency Assessment → Export portfolio** JSON contains guest assessment records. It remains a separate private export.

## Data contract

[Migration 014](../../allsafe_ops/migrations/014_portfolio.sql) stores a private workbook per account, project and brief version.
The [career service](../../allsafe_ops/career.py) reads existing results. The [portfolio service](../../allsafe_ops/portfolio.py) never writes skill evidence.

| Route | Contract |
|---|---|
| GET /api/readiness/{role} | Existing skill projection with eight role keys and assessment limits |
| GET /api/career | Simulation metrics, recent placements, weekly budget and project status |
| GET /api/portfolio/projects | Client summaries and the owner's status |
| GET /api/portfolio/projects/{key} | Brief, current workbook, revision, weights, score and missing requirements |
| PUT /api/portfolio/projects/{key} | Send version, workbook and complete flag with CSRF and the quoted revision in If-Match. A new workbook uses "0". |
| GET /api/portfolio/projects/{key}/preview | Completed private project summary |
| GET /api/portfolio/incidents/{id}/preview | Released private incident summary |

Stale edits return 412. Incomplete submissions return 422. Unreleased previews return 409.
A ticket owned by someone else returns 404. Administrators have the same restrictions.
See [deployment](../DEPLOYMENT.md#upgrade-an-existing-installation) before starting any new command.

## Rehearse a proposal

Open any project and expand **Rehearse a freelance proposal**.
Ask who can approve downtime and who owns the last tested backup.
Enter a fictional PHP or USD hourly rate. The default eight hours per week fits a part-time study plan.
Use a separate client estimate when the delivery schedule differs from your learning time.
The calculator uses the brief's estimate. It applies contingency to the upper bound and rounds up to a full hour.
It excludes taxes, platform fees and third-party costs. No market rate is assumed.

For a six-to-eight-hour brief at PHP 350 per hour, the base range is PHP 2,100–2,800.
A 25 percent contingency gives ten hours and PHP 3,500. At eight hours weekly, reserve two weeks.
Treat this as arithmetic practice. Agree on billing, response time and maintenance boundaries separately.
Use the change request exercise before accepting additional work.

**Append to private scope** copies the text without overwriting existing notes. Review the scope and save the draft.
The controls reset on reload. Only appended text is saved. The sanitized export excludes scope and pricing.
No messages or proposals are sent. Self-review does not prove independent technical ability.
