# Implementation status

## Verified baseline
Resumed the existing repository at 647605c. The original status file only said development was in progress and the acceptance ledger was absent. The checkout contained uncommitted providers, catalog content, web/worker modules and editor assets. Those files were retained, connected, tested and committed. Nothing was recovered by resetting the checkout.

| Milestone | Current state |
|---|---|
| 0 — discovery | Nine repositories evaluated at pinned commits. Five reference-only decisions, two rejected runtimes and two deferred integrations. |
| 1 — foundation | Local accounts, migrations, branding, navigation, settings, health and startup paths are implemented. Concurrent migrations tested. |
| 2–3 — providers and catalog | Nine real Docker exercises pass. Nine VirtualBox exercises have reviewed manifests, private handlers and fixtures. VM execution, Windows host compatibility and the optional Rocky variant still need live verification. |
| 4–5 — automation and assessment | Ticket creation, reservation, quota, escalation, recovery, scoring, notes, drafts and safe closure implemented. A real browser shift passes on Docker. Recovery failure and concurrent quotas have separate control-plane tests. |
| 6 — knowledge base | Source and rich editors, search, templates, revisions, attachments, publication, local draft recovery and access controls implemented. Browser and API checks cover representative flows. |
| 7–8 — learning and operations | Assessment prerequisites, self-reported activities, kanban, dashboard, recent knowledge, quota history and structured portfolio export implemented. All 12 module landing pages pass keyboard and reflow checks at 320 and 1280 pixels. Human screen-reader review remains open. |
| 9–10 — notifications and mentoring | Durable outbox, bounded retry, optional signature, local receiver and manual course implemented. Progressive hints use the reviewed registry. No external AI is required. Telegram and Discord delivery are learner-run exercises. |
| 11–12 — acceptance and release | Linux acceptance and encrypted backup tests run. The initial release gate remains open pending full-VM, Windows, accessibility and final dependency review. |

## Resume
From the repository root, install the test requirements, build the lab image, and run the suite below. See docs/ACCEPTANCE_TESTS.md for executed runs, docs/DEPLOYMENT.md to start services, and docs/RELEASE_CHECKLIST.md for outstanding checks.

```bash
.venv/bin/python -m pip install -r requirements-test.txt
docker build -t allsafe-ops-lab:1 lab
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker ALLSAFE_OPS_SHIFT_TEST=1 .venv/bin/python -m unittest discover -s tests -v
```

The next infrastructure task requires an enrolled VirtualBox host. Follow docs/VIRTUALBOX.md. First verify isolation and terminal input on a fresh clone, then run the complete catalog. From an activated Windows PowerShell environment:

```powershell
$env:ALLSAFE_OPS_LIVE_CATALOG = 'virtualbox'
python -m unittest discover -s tests -p test_catalog_live.py -v
```

Record guest versions, image integrity, scenario results, restore state and clone cleanup. Record failures by scenario ID. Keep the n8n exercise manual.

The prior Linux baseline at 45723f4 was reproduced with 29 passes and one hardware-dependent skip. The source checkout includes built browser assets, so normal startup requires no JavaScript build.

## 29 November continuation
VirtualBox is the next incomplete provider milestone. This Linux environment lacks VBoxManage, a virtualization device and an enrolled template. The adapter now parses LF and CRLF output and checks the registration UUID, clone folder and network adapters as separate fields. The catalog verifier exercises PTY input, resize and hostname before scenario preparation on its first guest. The command passed against real Docker. Execute the enrolled-host commands above to verify VirtualBox.

Milestone 11 also advanced on this host. The 12 authenticated module landing pages passed automated keyboard, focus, navigation and reflow checks at both tested widths. A narrow-screen axe-core pass found zero violations for the selected WCAG rule sets after fixes to scrolling controls. Native Windows Docker transport, real VM scenarios, human screen-reader testing and release risk review remain open.

Published OS package fixes were applied to the guest and application images. Scans of the rebuilt images report 23 Ubuntu findings and 226 Debian findings, with zero remaining listed fixes. The Debian results include 53 high-severity package findings. npm audit and the Windows x64 Python dependency audit reported zero known findings. All 25 Windows runtime wheels were downloadable. See docs/SECURITY.md for the scanning scope and docs/ACCEPTANCE_TESTS.md for evidence. The optional n8n integration remains a manual course.

Final regression result for this continuation: 34 passed, one VirtualBox skip (35 discovered in 110.450 seconds). The rebuilt Compose pair passed the health smoke check. No test guests were left running.
