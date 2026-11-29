# Acceptance evidence
The previous checkout had no acceptance ledger. Run the opt-in Docker and browser suites from the repository root. VirtualBox tests require an enrolled offline guest on a separate host.

```bash
ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_LIVE_DOCKER=1 ALLSAFE_OPS_LIVE_CATALOG=docker .venv/bin/python -m unittest discover -s tests -v
```

## Release workflow evidence
The regression suite uses isolated temporary databases and private test accounts. The Docker and browser cases run against the built lab image on Linux. `tests/test_shift_live.py` starts the native web and worker processes separately. It also starts Chromium and an authenticated local HTTP receiver.

| V3 steps | Verified outcome | Evidence |
|---|---|---|
| 1–4 | Native services start, learner signs in, Operations Center appears and a beginner scenario can be selected | LiveShift and deployment smoke check |
| 5–8 | The worker provisions an owned container, verifies the symptom, creates an incident and admits the assigned browser terminal | LiveShift, LiveDocker |
| 9–12 | The browser sends the file-permission repair through the guest PTY. The original broken state fails validation, repaired state passes and an assessment is stored | LiveShift, LiveDocker |
| 13–17 | The analyst opens the generated draft, publishes it and closes the ticket. The run finishes and its unique active reservation is released. The full score is retained | LiveShift, ControlPlane |
| 18–20 | The provider checks cleanup. The test receiver acknowledges ticket creation and closure. All core processes run independently of n8n and AI | LiveShift, LiveCatalog |

The separate Chromium editor tests exercise Markdown and visual editing, recovery, safe rendering, local diagrams and terminal assets. Control-plane tests cover concurrency, quota, recovery, RBAC, CSRF, revisions, search, backlinks, course prerequisites, signing, retries and authenticated backup/restore. Provider failure paths use a test double. The full catalog run uses real Docker and nine distinct disposable scenarios, including one ungraded free shell.

Compose config validation passed. Both image tags built with an approved CA supplied to pip through a temporary BuildKit secret. A Compose smoke run returned a successful HTTP health response. Inside the worker, the provider reported Docker Ready and VirtualBox Not enrolled. Concurrent empty-database startup exposed a migration race. The fix serializes migrations before reading the schema version. A six-thread regression test checks startup against the same new database.

For the complete browser shift, also set ALLSAFE_OPS_SHIFT_TEST=1. Install requirements-test.txt and a Chromium binary on the test host. Set ALLSAFE_OPS_CHROMIUM to select the executable for the editor suite. Live tests allocate temporary records, a local receiver and new UUID-labelled guests. The normal test run skips host-dependent checks.

The dependency review found five low-severity npm entries and advisories against Pillow 12.3.0. The updated lock uses esbuild 0.28.2, KaTeX 0.18.2 and Pillow 13.0.0. Both npm audit and pip-audit reported zero known vulnerabilities for the reviewed locks after the changes. The Python audit checked pinned runtime requirements applicable to this Linux host. Guest OS packages, the Windows-only transport and external services need separate release review.

## Recorded run
The Linux suite discovered **30 tests**. In 77.636 seconds, **29 passed and one was skipped**. The run used `ALLSAFE_OPS_LIVE_CATALOG=docker` and `ALLSAFE_OPS_LIVE_DOCKER=1`. It also used `ALLSAFE_OPS_BROWSER_TESTS=1` and `ALLSAFE_OPS_SHIFT_TEST=1`. The single skip is the VirtualBox catalog test, which requires an enrolled template. Docker catalog acceptance covers nine guest lifecycles within one test method. The end-to-end browser test edits the generated Markdown report. It saves a revision before publication. It then changes the theme through the mobile navigation at 390 pixels.

For the final Compose smoke check, the web service returned application Allsafe Ops and status ok. The worker reported Docker Ready and VirtualBox Not enrolled. The web container had no Docker socket. The test services were stopped after verification. No n8n instance, Telegram bot or Discord webhook was created.

An intermittent browser navigation failure occurred during an earlier run when an article request finished after navigation to Service Desk. The final interface discards stale route results. A fresh full browser shift passed after this change in 14.304 seconds.

## 29 November 2026 continuation

The clean baseline at 45723f4 reproduced the previous result with 29 passes and one VirtualBox skip. The checkout had no VBoxManage executable, VirtualBox driver, KVM device or enrolled VM. The Windows and full-VM gates remain open.

The catalog acceptance command now opens a real terminal on the first guest of the selected provider. It resizes the PTY to 91 columns by 28 rows. It sends a command and waits for the shell output. It checks the unique marker, the guest hostname, and the reported size. The Docker probe passed. Four host-independent VirtualBox metadata tests exercise LF and CRLF output, the exact registration UUID, clone location, extra network adapters and shared folders. These tests use recorded-format inputs and do not boot a virtual machine.

The Chromium navigation regression opens each of the 12 modules as an administrator at 1280 and 320 CSS pixels. It checks screen titles, current-page semantics, and focus after navigation. It tests menu state, Escape, and the skip link. It checks horizontal document overflow and keyboard access to overflowing content. A separate axe-core 4.11.0 review on the 12 narrow-screen module landing pages found keyboard-inaccessible scroll regions on Workboard and Administration. After the fixes, axe-core reported zero violations on those views. The scan used the WCAG 2 A, 2 AA, and 2.1 AA rule sets. Human screen-reader usability and populated detail/edit screens need further review.

The refreshed Compose web service returned a successful /health response, and the worker reported Docker Ready and VirtualBox Not enrolled. The application was stopped after the smoke check. Dependency and image findings are recorded in [Security](SECURITY.md).

**Final Linux run:** 35 discovered, 34 passed, one VirtualBox catalog skip, 110.450 seconds. All nine Docker scenarios and the Chromium incident-to-closure workflow passed on the rebuilt guest. Both the separate live terminal probe and the final suite completed after the Docker stream cleanup fix.
