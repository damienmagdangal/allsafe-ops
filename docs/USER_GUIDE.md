# Allsafe Ops — L1 Infrastructure Support Analyst Handbook

You are an L1 Infrastructure Support Analyst in the fictional Infrastructure Operations department at Allsafe Cybersecurity. Your shift starts with a ticket and ends with evidence that another analyst can use. The first walkthrough takes place inside an isolated Ubuntu guest. Use your own observations in the ticket.

## Practice an unfamiliar incident

Open **Incident Simulator**. Select **Category → Full rotation** after selecting the difficulty.
Accept the ticket. Record a hypothesis and planned test. Check a client request and preserve the timeline number.
Inspect the process, storage, internal delivery and job evidence. Compare running state and startup state.
Test a persistent repair. Verify a new transaction, visitor denial and a fresh start. Cite the timeline in the report.
Full rotation uses synthetic system states only. The course and placement scores remain separate.

## Choose a work goal

1. Open **Explore pathways** from **Operations Center** or **Career readiness**.
2. Choose a pathway. Start with **Linux fundamentals** if you are new to Linux.
3. Search by unit code, title or skill. Select **Available** for unlocked units you have yet to pass.
4. Expand a unit. A locked unit links to the first missing prerequisite, even outside this pathway.
5. Open the original lesson to study and save progress. Use its extra practice task with synthetic data only.
6. Return to the pathway for a related placement or client project. Check **Career readiness** for assessed skills.

A shared unit counts once in the original course. Its pass appears in every pathway that uses it.
Times include completed units and shared lessons. They exclude earlier requirements outside the pathway.
Extra practice has no automatic grade. Use sample records or an isolated disposable environment.
Never use a family service or a production account. See the [weekly plan](roadmap/curriculum-review.md#study-plan-for-an-on-demand-lab).

## Choose a learning track

Open **Operations Center**. Each card shows your current activity, progress and estimated remaining time.

- **Artificial Intelligence** starts with ticket triage. Train a classifier or follow the four specialization branches.
- **Linux System Administration** opens the Linux dashboard. Select **Analyst Development Program** to open the existing guest lab roadmap.
- **Network Administration** opens the network dashboard. Select **Continue Learning** to open the next available unit. Select **View Roadmap** on the home card to see the complete path.
- **SQL and Database Support** opens the AdOps dashboard. Select **Learning Path** to see the nine modules.
- **Proxmox VE Administration** covers the node, guests, storage, networking and recovery. You can start with one host.
- **Homelab Engineering** opens a separate pathway. Its browser simulations work without access to your equipment.

## Investigate a mock incident

1. Select **Incident Simulator**. Choose a difficulty and optional timer. Select **Start incident**.
2. Read the ticket. Select **Accept ticket**. Record a hypothesis before testing a change.
3. Use the probes. Select **Attach** on a timeline entry to copy it into your report.
4. Save your draft. Select **Pause** before leaving. Unpaused timers continue while the server is off.
5. Test the repair. Submit the report and review the checks. Select **Incident queue** to return to history.

For a new ticket, record a hypothesis and select a planned test before running the probe.
Attach original probes to **Evidence collected**. Select a primary mechanism, HTTP effect and any contributor.
Cite the change in **Resolution steps**. Cite the successful client test in **Verification performed**.
After review, expand the [assessment rows](incident-simulator/assessment-rubric.md) to see earned points and missing evidence.
Find your recent simulations under **Career readiness → Incident investigation and handover**.

Open [Practice feedback](incident-simulator/local-coaching.md) after a scored review. Expand **Report checks** and try the next exercise.
If available, select **Prioritize** to use one local request. Your score stays final.

Read the [mock guide](incident-simulator/mock-pilot.md) for scoring, retries and disclosure rules.
The simulator works without a VM. The Service Desk keeps your existing guest workflows.

### Practice a lab outage

If **Environment** appears, select **Proxmox rehearsal** to use the simulated guest.
The lease includes pauses. Check its deadline in the ticket. Save your draft before leaving.
If the model goes offline, refresh the ticket. You can still save an active investigation draft.
After reconnection, refresh and select **Resume investigation**.
If you see **Recovery required**, contact the training administrator. See the [rehearsal guide](incident-simulator/proxmox-rehearsal.md).

## Check career readiness

1. Open **Career readiness**. Select a role or **All skills**.
2. Check **Coverage** for assessed skills. A failed attempt counts toward coverage.
3. Select a skill to see its history, prerequisites and next activity. Use **Needs review** to find retries and review dates.
4. Use the suggested lesson or guest brief. A guest brief opens without starting a lab.

Your original passes stay in the learning tracks. Opening a lesson and checking a box cannot raise your level.
A new server-graded quiz can earn level 1. A full verified guest pass can earn level 2.
All eight roles require independent evidence at levels 3 and 4. These measures do not predict employment.
Use **Beyond catalog** to find targets with no matching independent assessment.
Open **Incident performance** for simulation statistics. Try **Interview practice** before you read the reasoning.

## Build a portfolio

1. Select **Career readiness → Portfolio projects**. Choose a client and record a scope, estimate and change window.
2. Use synthetic fixtures in isolation. Save a draft before leaving. Complete the tests and rehearse recovery and handover.
3. Review your evidence and safety. Select **Complete project** and **Preview Markdown**.
4. To prepare a case study, open a released incident with a validated report. Select **Preview case study**.
5. Review the exact file and confirm privacy before downloading. Nothing is published automatically.

The [career guide](learning/career-portfolio.md) explains self-review, redaction and incident calculations.

## Take a practical placement

1. Open **Career readiness → Practical placements**. Choose a work sample. You can start before finishing its course.
2. Select **Start independently** or **Start guided exercise**. Guided attempts can earn up to level 2.
3. Use the evidence to identify the fault. Select **Test change** to measure the result. Select **Save draft** before leaving.
4. Complete the verification, rollback and handover fields. Select **Submit for assessment** to close this variant.
5. Review each check. After a pass, select **Download handover** to get a private Markdown receipt.

A verified independent pass earns level 3. A new fault after a seven-day delay can earn level 4.
These checks use synthetic records. Live operations require separate verification.
See [practical placements](learning/practical-placements.md) for the client assignment, supported inputs, scores and retest rules.

## Set up the workspace

- Select the sidebar button to collapse or expand the sidebar. On phones, use the menu button.
- Select the sun or moon to switch themes. Your account keeps this setting.
- Select **Customize** to choose the dashboard panels. This browser stores the panel and sidebar preferences for your account.
- Press **Ctrl+K** or **Command+K** to search. Enter a lesson title, ticket ID or article title. Use the arrow keys and Enter. Escape closes the search window. A search result cannot unlock a lesson.
- Choose 7, 14 or 28 days in **Learning activity**. Focus or select a day to inspect your checked answers. A retry counts as another check. Repeating a correct answer adds no checks.
- Your streak counts consecutive Manila dates with at least one pathway answer check. You have until midnight to continue yesterday's streak. The four achievements track your first pass, a three-day streak, a challenge pass and a pass in any four pathways.

## Map your homelab

Open **Homelab Inventory** in the sidebar or go to `/#inventory`. Your account owns the inventory. The app never probes an address. Keep passwords, tokens and sensitive records out of the inventory.

1. Select **Load M70q example** to try 12 editable assets. You can also select **Add asset** or **Import**.
2. Review the example before saving it. Verify each name, NIC, bridge and guest against your own records. The example leaves the role and bridge assignments of pfSense VM 100 unconfirmed.
3. Select an asset on the map. **Inspect asset** finds a device or service by name and ID. Use **List view** on a small screen.
4. Select **Edit**. Under **Requires**, select each asset that must work for this asset to work. Add a verification step in **Notes and recovery check**.
5. Use **Physical connections** for cables. The app shows a dashed line in both directions. A solid arrow points from a required asset to its dependent.
6. Select **Save asset**. To delete a required asset, first edit its dependents and remove the requirement.

### Try a recovery drill

In the example, select **M70q Gen 4 → Simulate outage**. The host goes offline. Ten other assets depend on it. The Huawei router stays available.

Try **Restore Immich** first. The app names the missing Ubuntu VM. Restore the host, guest pool, Ethernet NIC and LAN bridge. Then restore Ubuntu and Immich. Follow the other dependencies until you see **Recovery complete**.

Select **Save recovery draft** to keep the recovery order and blocked checks in the Knowledge Management System (KMS). Open **Review recovery draft** to edit it. The draft includes IDs and types. It excludes addresses and notes.

**End simulation** returns to editing. Leaving the page ends the drill. The app keeps saved inventory records and KMS drafts. The simulation assumes every requirement is mandatory. It cannot verify real recovery or model automatic failover between alternative providers.

### Import and export assets

Select **JSON** to download a copy before importing or loading the example. The export is a plain-text file. Store it securely. A confirmed import replaces the complete inventory.

Use a UTF-8 CSV file or a JSON array. The browser accepts up to 120 assets and 1.5 MB. This example uses fictional labels.

```csv
id,name,kind,address,notes,needs,links
host,M70q,Host,lab.test,Check console access,,
port,Lab Ethernet,NIC,eno1,Check the link,host,router
router,Lab router,Router,example.test,Verify gateway,,
vm,Ubuntu,VM,VM 210,Check guest health,host;port,
app,Reports,Service,HTTPS,Verify report age,vm,
```

- Include `id`, `name` and `kind`. The other headers are optional. Keep all headers unique.
- Start each ID with a letter or digit. Use up to 40 ASCII letters, digits, dots, underscores or hyphens.
- Use one of these types with the same capitalization. `Host`, `Router`, `Switch`, `NIC`, `Bridge`, `VLAN`, `Storage`, `VM`, `Container`, `Service`, `Client` or `Other`.
- In CSV, separate IDs in `needs` and `links` with semicolons. In JSON, use arrays of ID strings.
- Include each referenced ID in the same file. Use up to 20 requirements per asset. Remove duplicate IDs, self references and circular requirements.
- Select **Import → Review import**. Check the asset list. Select **Save inventory** or **Replace inventory** to confirm.
- If another tab changed the inventory, reload before editing. This protects the latest saved version.

## Start Night Shift

Open **Operations Center → Open briefing** or go to `/#shift`. You can also open the current case from **Service Desk**.

1. Select **Take case**. Read the report and select a lead. The lead determines the next evidence.
2. Recommend an action. Read the feedback and retry if necessary. The clock counts simulated minutes. Take breaks whenever you need them.
3. Open **Continue assignment**. Each case uses the next available unit in one pathway. The case and lesson have separate evidence.
4. Pass the lesson assessment. Select **Prepare handover**. You can review the evidence and your decisions before you write.
5. Record the result, your verification and the next owner. Use fictional details. Select **Submit handover**.
6. Review your badge, decision log and KMS draft. The app saves a private draft. You review the quality of the handover yourself.
7. Continue to the next case. After five cases, replay them with your next available lessons. A finished pathway uses its final challenge for review.

Your account keeps the active case and submitted decisions. Submit the handover before leaving to save the text. **Shift history** retains up to ten rounds. Each case keeps the latest 12 decisions. KMS drafts remain available until you remove them.

Select **Hide Night Shift** to remove the case from Operations Center and Service Desk. Select **Night Shift → Enable Night Shift** to resume. You can always open unlocked lessons directly. Simulations use no guest or daily ticket quota.

### Use the lesson controls and skill map

- Use the section selector or arrows to move between the briefing, evidence, exercises and assessment.
- Select **Focus** to show one section. **Show all** restores the other sections. You can continue the same exercise.
- Select the book icon to bookmark one section per lesson in this browser. Select **Saved** to return. Select the book icon again on that section to remove the bookmark.
- Select **Quiz** to go to the assessment. The counter tracks attempted questions. The section indicator only shows your reading position.
- Open **Skill map** at `/#skills`. Expand a pathway to inspect module progress and stage challenges. Select an unlocked module to continue. **Suggested review** lists up to three units with missed answers or retries.
- Use **Service Desk → Find practice tickets** to search by title, status or ticket ID. Limit results to one pathway if needed.

## Start Artificial Intelligence

Open **Operations Center → Artificial Intelligence → Start Lesson**. You can also open `/#ai/1` on your server. Use your existing account. The other pathways keep their progress.

1. Read the mission. Decide which tickets need human review.
2. Inspect the scores in **Worked example**. The Python function counts scores at or above the selected threshold.
3. In **Guided experiment**, set the threshold to 2. Predict the number of tickets and select **Check prediction**.
4. Select another input or move the slider. Use **Show output** to compare results. **Reset experiment** clears the chart.
5. Complete the independent task. Use **Show next hint** if you need help. Mark your own lab checks.
6. Choose **Attempt Assessment** to skip directly to the questions on any unlocked unit. Submit each answer with **Check Answer**.
7. Pass with three correct answers per topic or at least seven of eight per project. Retry missed questions. Correct answers keep their credit.
8. Review your private Knowledge Base draft. Add your findings and select **Next Topic**. After a project, choose the next assignment from the learning path.

Use **Practice tickets** to save findings, escalate an issue or add a task to the Workboard. In **Knowledge Base**, search your articles by title or ticket ID. **Progress and Statistics** shows study time, results, hints and recommended review.

### Train a model in the browser

Open **Model training** at `/#ai/train`. This optional lab uses synthetic tickets. You can use it immediately.

1. Keep 60 epochs and a learning rate of 0.5. Select **Train model**. Compare the first and last training losses.
2. At the 40% threshold, check the validation table. The classifier should catch 27 of 28 urgent tickets.
3. Change the threshold to 95%. Select **Test canary**. Low recall blocks the simulated release.
4. Return to 40%. Select **Test canary**, then **Inject latency**. The simulated 95th percentile rises to 132 ms.
5. Select **Roll back**. Check that the previous rule returns. Record the result in your lesson notes before leaving the lab.

The browser trains a small logistic regression model. The release and latency events are simulations. Leaving this page clears the model. It never changes your assessment results.

### Check the evidence for a reply

Open **Lab setup**. In **Evidence lab**, search for `backup queue`. Inspect the status record and procedure in the draft. Change the context limit to one source. The assistant should abstain. Restore two sources and mark all status records as expired. Check that the assistant abstains again. Try `database report` with current records. This simulation ranks shared words and builds a reply from a fixed template.

### Run a Python experiment

The lesson chart uses precomputed outputs for inputs 1–5. To test other inputs, select **Download Python**. Review the file. In Ubuntu or WSL2, open the download directory and run `python3 allsafe-ai-1.py` for Topic 1. The first run prints `4`. Change the argument in the last line and run the file again. Use Python 3.10 or later. You need only the standard library.

For optional cloud practice, select **Download notebook**. In Google Colab, choose **File → Upload notebook**. Use the CPU runtime. Run the cells in order. Free capacity varies. Keep all data synthetic and disconnect the runtime afterward. **Lab setup** also covers local hardware checks and optional paid comparisons.

### Choose a specialization

Pass Topics 1–20 and **INC-AI-001**. Choose machine learning and research, deep learning and perception, language model applications and agents, or AI infrastructure and MLOps. Each branch contains ten ordered topics and a project. You can switch branches. Complete all four projects to unlock **PRJ-AI-006**. This capstone asks you to evaluate an incident assistant and rehearse rollback.

See the [AI course inventory](AI_INVENTORY.md) for references, estimates, assessment counts and project deliverables.

## Start Proxmox VE Administration

Open **Operations Center → Proxmox VE Administration → Start Lesson**. You can also [open Topic 1](http://127.0.0.1:8000/#proxmox/1). Replace the host and port with your server address for remote access. Use your existing learner account.

1. Select **pveversion -v** and **uname -r** in the diagnostic console. Compare the installed manager with the running kernel.
2. Change the version in **Compare simulated outcomes**. The running kernel can stay the same after a package update.
3. Select **Append evidence to lesson notes**. Save your notes before leaving the lesson. **Reset console** clears the simulation only.
4. Complete the guided exercise. Try the independent task before opening a hint.
5. Open the practice ticket to record the result. Use **Attempt Assessment** to go straight to the questions.
6. Select **Check Answer** after each response. Answer every question. Pass with 3 of 3 per topic or 7 of 8 per challenge.
7. Retry missed questions. Select **Next Topic** after passing. Open **Runbooks** to review the draft in the Knowledge Base.

Use **Learning Path** to find the challenges after Topics 18, 36 and 54. Try each failed configuration first. Change one setting and select **Run checks**. **Reset drill** restores the example. The assessment controls progression. The hands-on checklist records your own checks.

Use **Progress and Statistics** for scores, study time and revision suggestions. **Continue Learning** opens the first unfinished unit. Use **Ctrl+K** to find a ticket such as `LAB-PVE-001`.

The [course inventory](PROXMOX_INVENTORY.md) explains VE 9.2 and 9.3 differences. The simulation never connects to your host. Keep VM 100, management access and household services unchanged. Use a verified disposable copy for optional changes.

## Start Homelab Engineering

Open **Operations Center → Homelab Engineering → Start Lesson**. The first lesson is [Map the M70q management path](http://127.0.0.1:8000/#homelab/1). For remote access, replace the host and port with your server address.

Allow about 18 hours and 45 minutes for the pathway. Each stage has six topics and one practical challenge.

| Stage | Topics | Challenge |
|---|---|---|
| Easy | M70q discovery, Proxmox restore, disk health, NAS and ZFS, VLANs, pfSense | INC-HL-001 · Recover an isolated clone without exposing management. |
| Medium | Pi-hole, private HTTPS, Docker Compose, Kubernetes, Nextcloud recovery, Prometheus alerts | INC-HL-002 · Diagnose a failed API rollout and verify a report. |
| Hard | WireGuard, SSH access, Active Directory, LDAP roles, Ansible, Terraform | PRJ-HL-001 · Restore a segmented service and verify the access policy before cutover. |

1. Open the practice ticket. Read the example service path and evidence. Compare the three simulation options.
2. For a challenge, select a configuration in **Recovery drill**. Select **Run checks**. Change one setting and compare the results.
3. Use the guided steps and independent task. For optional hardware practice, verify the guest IDs and interfaces first. Keep a backup and console access. Use disposable copies. Leave VM 100 and household services unchanged.
4. Record the checks, rollback and handover in the ticket. Select **Save ticket** or **Add to Workboard**. Reopen unlocked tickets from **Service Desk**.
5. Answer every question. Pass with three correct answers per topic or four of five per challenge. Retry missed answers. Use **Next Topic** to continue.
6. Review the draft runbook in the KMS. Remove sensitive details before publication. The hands-on checklist records your own checks. The app does not verify live equipment.

Each existing track also has six **Homelab practice** exercises on its overview and in the related lessons. These optional exercises do not change your grades or unlock requirements.

## Start SQL and Database Support

Sign in and open **Operations Center → SQL and Database Support → Start Lesson**. The first lesson is [Introduction to Databases](http://127.0.0.1:8000/#sql/1). Choose **Attempt Assessment** to go directly to the questions.

1. In **Database Explorer**, select `advertisers`. Follow the link to `campaigns` to see its foreign key.
2. Under **Guided exercise**, select **Run Query**. You can also press Ctrl+Enter or Command+Enter.
3. Check the three customer names. Change `LIMIT 3` to `LIMIT 4`. Confirm that Brand 4 appears.
4. Try the independent exercise. Reveal one hint at a time.
5. Record your decision in the practice ticket. Select **Check Answer** for each question.
6. Review your score and the KMS draft. Select **Next Topic** after passing.

Attempt every question. You need at least 80%. Repeat missed questions without losing correct answers. You can review any completed unit. Your other tracks keep their own progress.

| Stage | Topics | Required assessment | Pass |
|---|---|---|---|
| Easy | 1–18 | INC-DB-001 · Investigate Incorrect Advertising Reports | 8 of 10 |
| Medium | 19–36 | INC-DB-002 · Advertising Platform Experiences Intermittent Failures | 8 of 9 |
| Hard | 37–54 | PRJ-DB-001 · Enterprise Advertising Platform Reliability | 8 of 10 |

The final pass completes the pathway. **Progress and Statistics** shows results, study time and recommended revision. Self-checks and incident notes record your practice. The application does not verify work on an external database.

### Practice SQL

Use **SQL Playground** for free practice. The browser runs PostgreSQL with synthetic AdOps records. The example clock reads 12:00 UTC on 20 May 2026. Amounts use Philippine pesos.

```sql
SELECT id, name
FROM campaigns
WHERE status = 'active'
ORDER BY id;
```

- Use one SELECT or WITH statement. Limit output to 600 rows. Queries have a five-second limit after startup.
- Choose **Guided Exercises** for hints. Choose **Interview Challenges** to try the same problems without initial guidance.
- Match the requested column names and order. Use aliases when needed. Row order matters only when the task specifies sorting.
- **Check Answer** compares results on two clean datasets. Your free practice edits do not affect the checks. Opening a drill solution before passing records assistance.
- Use **Save query** to keep a query. Use **Export CSV** for the displayed result. Use synthetic values only. Allsafe Ops saves practice queries under your account.
- Enable edits only in **Free Practice**. The worker replays up to 15 saved INSERT, UPDATE or DELETE statements. Use explicit IDs and repeatable values. Each edit can affect up to 600 rows.
- **Reset database** discards practice edits. It preserves queries and progress. Changing seed size also clears edits. The mobile seed contains fewer impressions, clicks and conversions.
- For multi-statement transactions, use the simulator in Topic 26 or the separate PostgreSQL lab. Select **Download PostgreSQL lab** for local installation instructions.

### Investigate a ticket

Open **Troubleshooting Tickets**. Choose an incident and compare the timeline with the monitoring evidence. Each incident uses a separate example. Select **Monitoring and logs** to inspect recorded commands. MySQL and Oracle output is simulated. The **SQL Reference** includes an error library and dialect comparison.

Save the customer impact, evidence, action, next owner and update time. Escalate privileged changes to the authorized owner. **Add to Workboard** creates a task. **Draft incident report** opens an editable KMS article. Review each draft before publication.

### Optional CSlash interview practice

Open [Interview Preparation](http://127.0.0.1:8000/#sql/prep) at any time. The seven sessions total six hours. Bookmark a session or use **Resume session**. Pass each five-question check with four correct answers. Complete ten queries in each SQL session. Submit the incident update, escalation and handover for INC-CS-001. Finish one complete mock interview.

The mock interview offers separate SQL, Linux and database sessions. Submit your response before reading the model answer. Rate open responses separately. The practice score describes recorded work. It cannot predict hiring success.

## Start Linux System Administration

Sign in and open **Operations Center → Linux System Administration**. On the default local installation, open [Introduction to Linux Administration](http://127.0.0.1:8000/#linux/1).

The pathway has 54 topics and three required challenges. The estimate is 78 hours. At 7–10 hours each week, allow about 8–12 weeks. Change your weekly hours in **Settings**. The date is a forecast. No deadline applies.

| Stage | Topics | Required simulation | Passing score |
|---|---|---|---|
| Easy | 1–18 | INC-LNX-001 · Restore a Department Server | 7 of 8 |
| Medium | 19–36 | CHG-LNX-001 · Deploy and Recover an Application Server | 8 of 9 |
| Hard | 37–54 | PRJ-LNX-001 · Enterprise Linux Operations Platform | 8 of 10 |

1. Select **Learning Path**. Expand a stage and module. On a small screen open **Linux menu** to switch sections.
2. Select **Start Lesson** for guided work. Select **Attempt Assessment** for the direct route. You can use either route for any unlocked unit.
3. Read the mission and evidence. Select components in **Visual explanation**. Compare the state before and after a change. Use **Next step** or play, pause and restart the flow.
4. Review command privileges and risk before a lab change. Use **Copy** for one command. Check every path and example value before use.
5. Run the guided exercise. Attempt the independent task before opening its two hints. Save actual lab observations separately.
6. Use the assessment shortcut or **Ready for assessment**. Each question has a **Check Answer** action. Open the hint after a missed answer.
7. Attempt every question. A pass needs 3 of 3, 4 of 4 or 4 of 5 correct for topics. Retry any missed answer. Correct answers stay saved.
8. Review first-attempt errors and the KMS draft. Select **Next Topic** or **Practical challenge**. The last challenge awards pathway completion.

The completion method reflects the route used for the passing submission. Challenges always record **Practical challenge**. Use **Return to lesson** for guided help. Keep only one study tab open. Time tracking uses visible page time and assessment focus. It excludes external labs and may miss brief intervals.

### Terminal and exercise tools

The **Terminal Playground** and each embedded terminal have separate saved machines. Use only synthetic data. The app saves commands and output in your account. Reset affects only that machine. It leaves assessment scores and tickets unchanged.

| Tool | First exercise |
|---|---|
| Terminal Playground | Run `help`, `help ls`, `pwd`, `ls -li` and `cat /etc/os-release`. Use Up and Down for history. Drag the output panel to resize it. |
| Filesystem Explorer | Expand the tree under a terminal. Follow the app.log link and compare file ownership. |
| Permission calculator | Enter 2770. Change the object type and umask. Compare creation permissions with existing permissions. |
| Process and service simulator | Start ledger before PostgreSQL. Start PostgreSQL and retry ledger. Fork a worker and stop its parent. |
| Cron expression trainer | Preview `15 2 * * 1-5` in Asia/Manila. Compare three future execution times. |
| Storage and LVM simulator | Compare disk, partition and logical volume sizes. Change inode use and the mount UUID independently. |
| Log analysis | Filter the timed storage incident or choose **Lesson evidence** for the current case. |
| Performance dashboard | Compare CPU, memory and I/O symptoms for three workloads. Check your diagnosis. |
| Bash playground | Edit the supplied script. The interpreter supports the displayed syntax. Run complete scripts only in a separate test VM. |
| Configuration workbench | Select a fragment and change only its faulty value. The check compares the exact approved exercise text. |

Use `evidence` in a lesson terminal for the original recording. It remains unchanged when you edit the simulated machine. The terminal implements a command subset. It cannot run arbitrary programs, contact your network or change the host. `repair config`, `repair cron` and `check` are simulation controls. Use the configuration workbench and the recorded evidence for commands outside the terminal subset.

### Service Desk and documentation

Each Linux lesson and challenge has a practice ticket. Open an unlocked ticket from **Troubleshooting Tickets** or **Service Desk**. Section J gives the impact, evidence, acceptance criteria and escalation conditions. Record the changes, test results, remaining risks and handoff owner. Select **Save ticket**. **Add to Workboard** creates a separate task. Simulated work does not reserve an operational guest.

The first pass creates an editable KMS draft. Select **Review your KMS draft** to edit it. **Save to KMS** creates another draft with the selected sections. You can include the diagram or simulated terminal output. **Bookmark commands** creates a separate command reference. Search by command, service, error or ticket ID in **Knowledge Base**. Review the draft in Markdown or the visual editor before publishing. Never save real keys or secrets.

### Competency evidence

Open **Progress and Statistics** to compare stage results, module progress, attempts, time, hints and 19 competency domains.

- **Unassessed** means you have no pass in that domain.
- **Foundational** means one related topic passed. **Developing** means multiple related topics passed.
- **Demonstrated in simulation** means you passed a related challenge using supplied evidence.
- **Independently practiced** means you passed a related unit and marked all its hands-on checks yourself.

Self-checks do not certify live server work. Guest lab assessments in **Analyst Development Program** retain their original validation and results.

**Related Topics** displays read-only concepts from the other track. Opening a reference gives no assessment credit. After both final challenges, open the optional **Combined infrastructure capstone** on the Linux dashboard.

See the [Linux curriculum, ticket and assessment inventory](LINUX_INVENTORY.md) for the full sequence.

## Start Network Administration

Sign in and open [Topic 1 · Introduction to Computer Networks](http://127.0.0.1:8000/#network/1) on the default local installation. On a different server, select **Network Administration → Learning Path → Stage 1 → Introduction to Computer Networks**.

The pathway has 54 topics and three practical challenges. The estimate totals 73 hours and 20 minutes. At 7–10 hours per week, allow about 8–11 weeks. Change your weekly hours in **Settings**. The finish date is an estimate. No deadline applies.

| Stage | Topics | Practical challenge |
|---|---|---|
| Easy | 1–18 | INC-NET-001 · Restore Network Connectivity |
| Medium | 19–36 | CHG-NET-001 · Implement Network Segmentation |
| Hard | 37–54 | PRJ-NET-001 · Enterprise Network Deployment |

1. Read the mission, objectives and prerequisites. Use the diagrams, worked example and command notes before the guided exercise.
2. Select a device for interface details. Switch between physical and logical views. Compare the configuration before and after a change.
3. Select **Play flow** or **Next packet**. Use **Fit** after zooming. Drag the canvas or use touch scrolling to pan.
4. Run the lab with the supplied evidence. The browser tools use simulated data. They have no connection to your equipment.
5. Record the hands-on checks separately. Try the independent exercise. Select **Show next hint** for guidance.
6. Select **Check Answer** for each question. Select **Show hint** after an error. Correct answers stay saved.
7. Attempt every question. You need 3 of 3, 4 of 4 or 4 of 5 correct. Retry any missed question.
8. Open **Next Topic** or **Practical challenge** after you pass. Each challenge unlocks the next stage. The last challenge completes the pathway.

**Progress and Statistics** shows initial accuracy, current scores, retries, distinct hints and suggested revision topics. The first score uses the first answer to each question. Time estimates use visible lesson time. They exclude offline lab work. Close duplicate lesson tabs to avoid counting time twice. Earlier nine-topic results appear under **Previous nine-topic track** when available.

A passing assessment measures decisions based on the supplied examples. It does not certify independently verified hands-on work.

### Safe practice

Use a local browser for all required exercises. No managed switch, paid cloud service or n8n installation is necessary. Keep n8n as a manual learning exercise. The exercises use examples until you verify your configuration.

- Map physical ports, bridges and VM 100 in Topic 18. Leave active interfaces, household Wi-Fi and management access unchanged.
- Before a lab change, save the current settings and check local console access. Use disposable guests. Keep backups and keys private.
- Treat the proposed 10.10 networks as examples. Check for conflicts with existing, VPN and cloud routes.
- Extended labs use a separate 10.77 address plan. Start with the isolated bridge in Topic 18. Add the guest VLAN tags in Topic 22. Test routing and policy in Topic 26. The second lab in Topic 26 adds the optional switch. Topics 29 and 36 extend this lab to Wi-Fi and fault diagnosis.
- The switch simulator uses **PVID**, **untagged VLAN** and **tagged VLANs** in that order. A dash means none. Clear the incoming tag for an untagged frame.
- The firewall simulator checks a fresh connection against the first matching rule. It does not emulate existing states or automatic pfSense rules.
- **Run** in the incident terminal accepts listed training commands. Never paste simulation shortcuts into a real shell.

### Practice records

Open a practice ticket in **Service Desk** or the mission briefing. Use the topology and evidence on the same page. Enter resolution notes and select **Save ticket**. Select **Add to Workboard** if you want a separate Kanban task. Practice records do not consume the daily Linux ticket quota.

Enter lesson notes under **Knowledge consolidation**. Select a draft type and **Save to KMS**. The draft includes the lesson link, commands, example evidence, diagram and rollback. Use the existing Markdown or visual editor. Review sensitive information before you publish.

For PRJ-NET-001, save separate **Root cause analysis** and **Change record** drafts. Record both article IDs in the practice ticket. Search for the project ID under **Network Administration → Knowledge Base**. Use **Glossary** to collect definitions.

See the [curriculum and assessment inventory](NETWORK_INVENTORY.md) for every topic and question.

## Start a shift

1. Ask the operator for the local application address and your application account. On a new installation, the operator runs `python -m allsafe_ops init` from the installed project to create the first administrator. The operator runs `python -m allsafe_ops add-user analyst01 --role Learner` to create a training account. The operator enters the password at the prompt. See the [deployment manual](DEPLOYMENT.md).
2. Open Allsafe Ops in a browser. Enter your application username and password. Select the sign-in control. The **Operations Center** opens. Check your identity in the sidebar. The account shown there owns your progress. Linux guest users, such as the scenario's `analyst01`, are separate accounts.
3. Read the active ticket, daily quota, provider health and automation status. Quota uses the Asia/Manila calendar date. The limit is four successfully prepared operational tickets per day for the installation. Only one operational ticket can hold the slot at a time. A failed preparation consumes zero tickets.
4. Open **Settings** to select your preferred theme and weekly study target. Start with eight hours per week. Use the sidebar to return to the **Operations Center**. On a narrow screen, open the navigation menu. Use Tab and the **Skip to content** link for keyboard navigation.
5. If a provider is unavailable, report its name to the operator. The worker must be running and able to reach the configured engine. For Docker, build the project lab image and check provider health. For VirtualBox, the operator enrolls a dedicated training template while it is powered off. The operator configures the worker on a host with VBoxManage and Guest Additions access. Select Docker for the first walkthrough. Use the [deployment manual](DEPLOYMENT.md) and [VirtualBox enrollment procedure](VIRTUALBOX.md) for the exact setup. A failed health check cannot be fixed by giving the browser a host shell.

## Find work that fits your learning stage

1. Open **Analyst Development Program**. Start with a foundational activity such as the log inventory or the shift handoff. Review required prior work in the activity or scenario. A recorded passing practical assessment unlocks dependent scenarios. Record work on an external course separately.
2. Open **Infrastructure Lab**. Choose a mode, provider and supported distribution. Use the catalog to inspect a scenario's learning objectives, prerequisites, time estimate and expected evidence. A change to a disk, kernel-managed service or independent network may require a full VM. Use the provider assigned to that scenario.
3. Select an eligible exercise and choose **Start lab**. The application reserves a slot and prepares the guest. Wait for its active state. A ticket is created after the worker verifies the expected initial condition. A retry while another reservation exists cannot create a second operational ticket.
4. Open **Service Desk** for operational work. Record the actual ID, hostname and service. The ID stays with the ticket through assignment, validation, documentation and closure. An incident uses `INC`, a service request uses `SR`, and a change uses `CHG`. Guided and assessment tickets use the service-request prefix.
5. For an unscheduled training session without a ticket, choose **Open a clean practice shell** in **Free practice**. Use its disposable guest. End the session through its lab action. It has a separate slot and consumes no operational ticket quota.

| Mode | First action | Evidence to collect |
|---|---|---|
| Guided practice | Read the objective, instructions and prerequisite checks. | The artifact you created and the state check result |
| Service request | Confirm who needs the change and the expected access or service. | Before/after state and verification as the intended user |
| Incident troubleshooting | Reproduce the symptom and identify the affected service. | Observation, corrective action and a fresh service check |
| Change request | Save prechecks, implementation plan and rollback instructions. | Prechecks, actual change, postchecks and rollback plan |
| Practical assessment | Read the outcome and any selected time limit before starting. | Independent result for each measured competency |
| Free practice | Open the isolated session and choose a practice objective. | Personal notes you choose to keep |

## First incident — Restore the shift handoff

**Scenario.** `handoff-permissions`, beginner, Ubuntu 24.04, Docker. The overnight reader cannot open a shift summary on `allsafe-files-01`. Preserve the contents of the file. Its owner needs read/write, its team needs read, and all other users must have no access. Allow about ten minutes in the lab plus time to document it.

### Accept and reproduce the symptom

1. Select **Restore the shift handoff** in **Infrastructure Lab**. Choose **Start lab**. Open the resulting incident in **Service Desk**. Check the affected service, **Shift handoff**, and the hostname.
2. Choose **Assign**, then **Start investigation**. The ticket progresses from **New** to **Assigned** to **In Progress**. Open the assigned lab's terminal and choose **Connect terminal**.
3. Identify the guest before entering a maintenance command. The following commands are for the Bash prompt **inside the assigned Linux guest**. The example uses absolute paths and works from any guest directory.

   ```bash
   hostname
   cat /etc/os-release
   id
   id analyst01
   ```

4. Confirm that the hostname and distribution match the ticket. `id` describes the account running this shell. `id analyst01` describes the affected reader. A successful read by the maintenance account does not establish that the reader can open the file.
5. Inspect ownership and permissions along the path. Then perform a read as the affected identity. Capture the error or success exactly as you observe it. The identity change below applies only to the child command.

   ```bash
   stat -c '%A %a %U:%G %n' /srv /srv/allsafe /srv/allsafe/handoff /srv/allsafe/handoff/shift.txt
   setpriv --reuid=analyst01 --regid=allsafe-infra --clear-groups cat /srv/allsafe/handoff/shift.txt
   ```

6. In **Investigation notes**, record the observation and your hypothesis. In **Commands executed**, record the commands you ran. In **Approved evidence**, record the output lines that support your diagnosis. Keep credentials, unrelated output and private host details out of the ticket. Save your entries.

### Repair, assess and document

1. Compare the file and directory permissions with the access policy. Decide which permission actually needs to change. Preserve the file's owner, group, other permissions and contents. Use **Allsafe L2 Support** for a progressive hint if you need one. Hint use is recorded. Hints are unavailable in practical assessment mode.
2. Apply the smallest change that meets the policy. Re-run the access and metadata checks. Record the outcome in your own words. The following reference step is for use after you try diagnosing the incident.

   <details>
   <summary>Reference repair for this disposable guest</summary>

   Check that the file still has the correct owner and group. If the team read permission is missing, restore it on this file.

   ```bash
   chmod g+r /srv/allsafe/handoff/shift.txt
   stat -c '%a %U:%G %n' /srv/allsafe/handoff/shift.txt
   setpriv --reuid=analyst01 --regid=allsafe-infra --clear-groups cat /srv/allsafe/handoff/shift.txt
   ```

   Check that permissions match the policy and that the intended reader can read the original summary. Do not apply the change recursively.

   </details>

3. Add a **Resolution summary** with the symptom, action and verified outcome. Save the ticket. Select **Validate**. The worker reads the guest state. It accepts any procedure that produces the required result. Validation records the checks, score, time spent and hint count.
4. Review the result under **Competency Assessment**. A failed or partial result returns the ticket to **In Progress**. Read the unsuccessful check, inspect the guest again and revalidate after correcting it. Each attempt remains part of the history. A passing check moves the ticket to **Resolved**.
5. Select **Review report**. Read the generated draft in **Allsafe Knowledge Base**. Compare the evidence and result with the ticket. Replace unknown details only when you have evidence. Correct the title or wording if needed. Save the draft. Choose **Publish** when it is ready for other readers.
6. Return to the ticket and choose **Close ticket**. This action requires a published linked report and saved investigation notes, approved evidence and resolution. The worker removes the owned guest and verifies cleanup. Wait until the ticket is **Closed**. The operational slot then becomes available.
7. Open **Analyst Development Program** and **Competency Assessment**. Check the passing result against **File permissions**. Check the ticket history in **Operations Center**. Your daily total still includes this successfully created ticket.

## Run the Service Desk

**Accept a service request.** Open an eligible request such as **Onboard a backup operator** after passing the log inventory prerequisite. Read the requested user, groups and service scope. Verify existing state before changing it. Check the result using the target account. Save evidence, validate, review the generated document and close through the same lifecycle.

**Implement a change.** Use an eligible change such as **Change the dispatch window**. Record the prechecks, the postchecks and a specific rollback procedure in the change ticket. Run the prechecks inside the assigned guest. Make the planned change. Run the postchecks and record the observed results. Validation requires the change fields. A rollback plan should name the original state and a check that confirms its restoration.

**Pause an investigation.** Move an active ticket to **On Hold** when it depends on more information. Record what you need and how to resume. Return to **In Progress** when you can continue.

**Escalate.** Save the symptom, scope, commands already tried, supporting output and a specific question. Choose **Escalated** and enter the reason. Escalation keeps the global reservation. A simulated L2 support role has its own application permissions. An escalation gives it no host administration privileges.

**Use the terminal.** The terminal connects to the guest assigned to this run. Resize the terminal pane as needed. Paste commands you have reviewed. Keep investigation notes in the ticket. A new connection can start a new shell, so restore your working directory and recheck the hostname. Guest-level command history is disposable. Session recording is off. Add evidence to the ticket explicitly. Sign out of the application at the end of a shared-workstation session.

**Use assessment evidence.** Review passed and failed checks individually. Most checks measure end state, so equivalent valid command sequences can succeed. The displayed score is the percentage of passed checks. For an exercise with a time limit, elapsed time starts at reservation. An over-limit attempt receives a zero score. A completed Kanban card records a learning activity. A passing practical attempt establishes the corresponding assessed competency.

## Create and review knowledge articles

1. Open **Allsafe Knowledge Base**. Search for an existing article before creating one. Search accepts words from the title, body, tags or category. Search for two specific terms to narrow the list.
2. Create a draft. Select the article type and give it a specific title, such as “Verify a handoff file as the shift reader.” Choose a category such as `Linux / Permissions`. Add topic tags. Use an incident, RCA, runbook, SOP, change, lesson, assessment or command-reference template where it fits. Replace the template's prompts with evidence and the relevant ticket, scenario or competency.
3. Use **Markdown** for source text and the **visual editor** for formatted writing. Use headings for stages, lists for actions, checklists for completion, tables for decisions and fenced code blocks for commands. Use **Insert callout** for an annotated block quote and **Insert diagram** for a fenced Mermaid diagram. Inspect **Preview**. If Visual reformats the source, open **Review converted Markdown**. Choose **Accept conversion and edit** only when the conversion preserves the content you need. You can return to Markdown with the original source intact.
4. Link an article with its actual ID between double brackets, for example `[[KB-2026-0001]]`. Open that article's backlinks to find articles that refer to it. Related articles share a category. Favorites and recent items help you return to material you use often.
5. Save the article first. Choose **Attach file** to add sanitized text or an image. The file types are PNG, JPEG, UTF-8 TXT, LOG, MD and CSV. Each incoming file has a 2 MB limit. An article can have 24 attachments. The server checks images and stores their re-encoded PNG content. Keep the filename short and omit path components. Check the attachment after saving.
6. The editor autosaves changes to the article body in this browser when browser storage is available. After an interruption, reopen the article in the same browser under the same account. Choose **Restore draft** to inspect the unsaved body, or **Discard saved draft** to keep the server version. Save your edited draft to the server and check its revision. Clear recovered local notes from shared workstations after saving. If another tab changed it, copy your unsaved text into a private temporary note, load the current revision, and reconcile the changes. In revision history, compare an older body with the current one. Restoring a revision creates a new editable draft. Review it and publish it explicitly.
7. Review generated documentation before publishing. The incident draft carries the ticket reference, notes, recorded commands, approved evidence and successful checks. “Awaiting analyst input” and “Awaiting analyst confirmation” mark missing information. Keep the prompt until the evidence supports a statement. Publishing a linked report makes it available to its owner and to learners who have passed that scenario. Editing a published article returns it to draft.
8. Use Markdown import for a portable source document and Markdown export for an individual article. Review any imported content as a draft. A body export does not contain attachment files, revisions or the full knowledge database. For a full restore use the [backup procedure](BACKUP_RECOVERY.md). A linked assessment report is retained as evidence.

## Plan learning and keep a workboard

1. Set a realistic weekly target in **Settings**. Use **Analyst Development Program** to decide which learning stage to study next. Inspect a scenario's prerequisites. For example, complete **Build a log inventory** before **Install the receipt package**. Then use both as prerequisites for **Recover the finance handoff**.
2. Use **Analyst Workboard** for a course, lab, documentation task or review. Add a title, estimate, due date, priority, topic and platform when relevant. Link the scenario or knowledge article. Add a prerequisite task when work has a dependency.
3. Move tasks through **Backlog**, **Ready**, **In Progress**, **Practice**, **Review** and **Completed**. Use a card's stage control for keyboard operation or drag it into its new column. Reload to confirm the stage persists. Enter actual completed external course work as a learning activity. It contributes to study progress separately from a measured guest-state result.
4. Return to **Competency Assessment** to inspect an individual attempt. Use a failed check to create a follow-up practice task. Review the Operations Center for recent activity, pending documentation reviews and your progress over time.
5. Use the portfolio export available from the reporting workspace. Review the downloaded records before sharing them. Keep ticket evidence, terminal transcripts, local infrastructure addresses and credentials in their appropriate private stores. A portfolio is a summary. Use the separate backup procedure to preserve the database.

## Administrator procedures

**Configure eligible labs and imports**

1. Verify Docker or VirtualBox health on the worker host. The worker provisions only its approved disposable guests. A Docker scenario uses its pinned lab image. A VM scenario needs the named, enrolled template and required software in the guest. The catalog lists the supported distribution and preconditions for each scenario.
2. For a new scenario description, import structured JSON through **Administration**. Choose a unique scenario ID. Supply the required manifest fields and provenance. A compatible import references a fixed reviewed handler and matches that handler's mode, competencies, provider, prerequisites, resources, distributions and environment.
3. Inspect the objectives, learner-visible text and licensing attribution before enabling the import. Imported text must exclude hidden solutions. A manifest cannot install, fetch or supply executable preparation code. Enabling an item makes it eligible for the catalog according to its prerequisites.

**Schedule or stop generation**

1. Open **Allsafe Automations**. Set the learner and interval to schedule work. The generator selects an eligible incident, request or change for a ready provider when capacity permits. Manual generation uses the same reservation and quota checks.
2. Pause automation when you need to prevent new work. Inspect active work separately. For an emergency, activate the kill switch. This blocks new or unsafe actions. Give the worker time to handle the stopped run and verify the owned guest state.
3. A run marked for recovery retains its reservation. Confirm the worker is healthy, the instance belongs to that run and storage is available. Clear the emergency stop only when safe and select the affected run's recovery action. The worker checks, removes or rebuilds its own guest. An interrupted operation can require this same review after restart.
4. A reset discards changes inside the current guest. Save evidence first. A ticketed run can be rebuilt, return to **In Progress** and require validation and report review again. Ending free practice disposes of the guest. If recovery still fails, preserve the run ID, provider and audit record for the operator. Keep the database reservation intact.

**Configure and test notifications**

1. Open **Integrations** as an administrator. The operator must first set the approved full destination URL, pinned IP and header secret in the sender environment. The secret needs at least 24 characters. Confirm the scheme, port and exact path before enabling delivery.
2. Enable the approved integration, choose subscriptions and include `integration.test`. Send a test. Inspect delivery history. A 2xx response confirms the receiver acknowledged the webhook. Verify any actual Telegram or Discord message independently.
3. When a delivery fails, check receiver authentication and reachability. Repair the defect, then use the failed record's retry action. Retrying can redeliver the same event ID. Use the receiver's persistent deduplication steps. The optional [n8n course](N8N_INTEGRATION.md) covers the full manual setup.

**Back up and restore training records**

1. Schedule a maintenance window and finish or pause active training work as described in the [backup and recovery guide](BACKUP_RECOVERY.md). Keep the application state, provider template, secrets and optional n8n data in their designated backup processes.
2. Follow the documented consistent application backup and integrity checks. Record the backup ID or checksum in a protected operations note.
3. Rehearse restoration in a fresh data location with the matching application version. Check a known ticket, published article, attachment, learning record and delivery receipt. Keep automatic delivery disabled on the rehearsal copy.
4. Save a record of the restore result. Restore into the active deployment only as an intentional recovery operation after a successful rehearsal.

## Diagnose common problems

| What you observe | What to check |
|---|---|
| You cannot sign in | Check the application username and operator-created password. Repeated failed attempts can temporarily rate-limit login. |
| No ticket appears after Start lab | Look at the reservation state, worker health, prerequisite results, quota and verified initial condition. A preparation failure produces no successful ticket. |
| A new ticket is blocked after escalation or validation | The current ticket still owns the global slot. Finish review, closure and verified cleanup, or ask the operator to recover the run. |
| The terminal disconnects | Check the assigned run, login session, connection timeout and worker availability. Reconnect to the same active guest and recheck its identity. |
| Root can read the handoff but the problem persists | Reproduce the symptom as the ticket's assigned Linux reader. Inspect permissions on each part of the path. |
| Validation fails after you entered the expected command | Inspect actual guest state. Verify the target user, file, mode and contents. Validation reads state rather than matching your transcript. |
| A ticket cannot close | Check the resolved state, saved investigation notes, approved evidence, resolution summary, published linked report and worker health. |
| An article is missing from search | Check its author, publication state, scenario access and search terms. A learner can read another learner's linked report only after passing the same scenario. |
| A notification is acknowledged but no chat message appears | Check the receiver execution, routing decision, deduplication ledger and channel credentials. Look up the same event ID at each step. |

See the [acceptance evidence](ACCEPTANCE_TESTS.md) for tested paths and the [implementation status](../IMPLEMENTATION_STATUS.md) for scope and manual verification. Windows, VirtualBox templates, optional notification destinations and restored environments have installation-specific checks.
