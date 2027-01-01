# Career release acceptance record

This assessment covers the offline training application through schema 14.
It uses temporary databases, fictional clients and local HTTP test services.
The [career guide](../learning/career-portfolio.md) describes the user workflow and scoring limits.

## Phase 20 offline result

**198 distinct checks passed across runs. Four live checks remain open.**

The final discovery run passed 167 tests. It skipped 31 browser tests and four live exercises.
The browser-enabled run began before the last catalog changes. It discovered 200 tests and skipped the four live exercises.
Two browser assertions still expected 26 samples and an uncovered freelance skill.
The catalog now contains 40 samples. Each freelance target has an assessment.
The revised checks verify the filter results, empty state and remaining learner gaps.
Both checks passed on rerun with the pathway, role and new 320-pixel incident tests.
Together the runs cover all 31 browser checks. No automated offline failures remain.

All 18 JavaScript tests passed in each of three time zones. The curriculum audit matched the generated report.
The [placement tests](../../tests/test_placements.py) check target coverage and delayed retests for all eight profiles.
The [rotation tests](../../tests/test_rotation.py) exercise the synthetic incident plans.
The offline results exclude human accessibility review, real guest isolation and live model evaluation.
See [release boundaries](#release-boundaries) for the remaining acceptance work.

## Phase 8 result (historical)

The full run discovered 177 tests in 413.689 seconds. Of these, 173 passed and four live tests were skipped.
Three additional checks passed separately for the phone interviews, dashboard fallback with conflicting edits and policy changes.
The combined result was 176 distinct passes, four skips and no unresolved failures.
All 17 JavaScript tests passed in each of three time zones.
Python lint and formatting, JavaScript syntax and 45 changed documentation links passed.

## Automated checks

| Area | Exercise | Evidence |
|---|---|---|
| Integration | Complete the three simulation difficulties using alternative repairs. Compare scores, dashboard counts and exports. Confirm zero live credit. | [Incident assessment](../../tests/test_incident_assessment.py) |
| Project workflow | Save and reopen a workbook. Check the 15 briefs, rubric thresholds, review gates, version conflicts and preview scope. | [Career tests](../../tests/test_career.py) |
| Identity and privacy | Check anonymous access, CSRF, a second administrator and untrusted report markers. Withhold case studies until review and cleanup. | [Career tests](../../tests/test_career.py) |
| Migration | Upgrade versions 0 through 13. Repeat startup. Introduce a table collision on a copy of version 13. Check the previous ledger and restore into a fresh directory. | [Upgrade tests](../../tests/test_progress_upgrade.py) |
| Recovery | Interrupt the transaction at audit time. Verify the last draft survives. Restore a paused rehearsal with a private report. Check the recovery hold and the original lease. | [Release drills](../../tests/test_release.py) |
| Browser | Use interview practice, apply filters, save and reload a draft, review two Markdown downloads and compare them with their previews. | [Navigation tests](../../tests/test_navigation_browser.py) |
| Accessibility | Check keyboard operation, fallback messages, light and dark themes and widths down to 320 pixels. Exercise every role interview. | [Navigation tests](../../tests/test_navigation_browser.py) and local visual review |
| Failure handling | Interrupt the dashboard request. Confirm the matrix remains available. Submit conflicting saves and check the second editor retains unsaved text. | [Navigation tests](../../tests/test_navigation_browser.py) |
| Time zones | Run the JavaScript tests in UTC, Asia/Manila and America/New_York. | [Test sources](../../tests/) |

## Phase 8 local performance sample

The [performance test](../../tests/test_release.py) copies one assessed synthetic fixture into two accounts.
It creates 2,001 incidents in total, including the source. Each account sees only its own statistics.
The check uses authenticated FastAPI test clients with SQLite on the local filesystem.

| GET /api/career | Measured time |
|---|---:|
| Median of five serial requests | 49.3 ms |
| Slowest serial request | 57.7 ms |
| Slower request in a concurrent pair | 112.9 ms |

The response stayed below 16 KiB. A five-second test ceiling detects large regressions on slower runners.
These are local observations. They exclude browser rendering, transport to a remote host, and guest or model operations.
They provide no latency guarantee for another machine. History aggregation still reads accepted incidents for the owner.

## Reproduce the checks

Use a separate checkout and test environment. Install the pinned Python, browser and JavaScript dependencies first.
Use Chromium, Node.js 24 and the project Python environment. Do not start a guest worker or enable live provider tests.
Run from the repository root. The recorded environment used Python 3.12.14, Chromium 156 and Node.js 24.22.3.

```bash
export ALLSAFE_OPS_LIVE_CATALOG=off ALLSAFE_OPS_LIVE_DOCKER=0 ALLSAFE_OPS_SHIFT_TEST=0
export ALLSAFE_OPS_BROWSER_TESTS=1 ALLSAFE_OPS_INCIDENT_AI=off ALLSAFE_OPS_PVE_MOCK=0
python -m scripts.curriculum_audit --check
ALLSAFE_OPS_BROWSER_TESTS=0 TZ=UTC python -m unittest discover -s tests -v
TZ=UTC python -m unittest discover -s tests -v
ALLSAFE_OPS_QA_TIMINGS=1 python -m unittest discover -s tests -p 'test_release.py' -v
for zone in UTC Asia/Manila America/New_York
do
  TZ="$zone" node --test --test-isolation=none tests/*.mjs || exit 1
done
```

The rehearsal and inference tests enable local doubles for specific cases. They need no credentials.
A test fixture initially attempted to open a second tab in a single-page Playwright context.
The revised test starts a second page with the same authenticated session and checks the conflict.
The role test initially matched the desktop navigation and the phone selector. It now locates the visible combo box.
The tests also verify that a higher assessment threshold applies only to new workbooks.
The test environment issued a Starlette test client deprecation warning and a Node.js module detection warning.
Neither warning changes a score or enables a live provider.

## Learner acceptance walkthrough

Use a synthetic test account. Keep all real data outside the workbook and browser. Record the build and observations with the review.

1. Choose a target role. Pick an unmet requirement. Explain what a sample can prove and what needs live verification.
2. Enter an interview response without assistance. Compare the reasoning. Check that navigating away clears the response.
3. Find Isla Books. Estimate the work, save a draft, sign out and resume. Describe the recovery trigger to another reader.
4. Try to complete the workbook with an unchecked test. Resolve the missing item. Inspect the Markdown for private details.
5. Accept a mock ticket. Make a prediction before using a probe. Pause the exercise and return to the saved draft.
6. Complete the investigation, review the score and compare the case study with the validated outcome.
7. Check incident performance and the relevant skill history. Verify the role score did not increase from self-review or simulation.
8. Record any unclear instructions, keyboard barriers, inaccurate claims or unexpected disclosures. Keep exports private while reviewing.

## Release boundaries

The automated checks cover the software workflows. Learner sign-off and assistive-technology review remain open.
The Docker catalog, Docker recovery, VirtualBox catalog and live shift require separately approved infrastructure.
Real Ollama latency, live Proxmox isolation and the physical M70q were outside this run.
The [30 synthetic cases](../incident-simulator/scenario-specification.md) use models. They do not exercise a real guest.
For an installation update, use the previous release to [back up before starting any new command](../DEPLOYMENT.md#upgrade-an-existing-installation).
