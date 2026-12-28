# Learning design for Night Shift

## What informed the design

I reviewed three first-party sources before designing the new learning experience.

| Source | Observed behavior | Allsafe Ops decision |
| --- | --- | --- |
| [GitHub Skills exercise](https://github.com/skills/introduction-to-github/blob/main/.github/steps/1-create-a-branch.md) | A specific action leads to a check. The learner can open troubleshooting advice. | Give each case one clear next action. Show feedback and let the learner inspect the evidence again. |
| [H5P Branching Scenario](https://github.com/h5p/h5p-branching-scenario/blob/master/semantics.json) | A choice can lead to another scene with its own feedback. | Each investigation offers two leads. The first choice changes the evidence, available actions and simulated time. |
| [Moodle Lesson](https://github.com/moodle/moodle/blob/main/public/mod/lesson/lang/en/lesson.php) | Lessons support progress indicators, review and retries. | Keep a lesson section selector, a separate assessment result and a review link. Preserve correct answers during retries. |

The research environment returned HTTP 403 for the TryHackMe and Hack The Box Academy pages. I could not verify their current interfaces. Allsafe Ops uses original cases, artwork and code. It imports no external training runtime.

## One report across five teams

Mara Santos and Isaac Reyes help the learner investigate a delayed Finance report in Manila.

| Case | Assignment | Decision to practice | Badge |
| --- | --- | --- | --- |
| The silent worker | Linux | Compare file creation errors with free space and inode counts. | First responder |
| Across the river | Network | Check VLAN membership and the approved trunk configuration. | Path tracer |
| Two receipts | SQL | Reconcile a payment retry against the ledger. | Data investigator |
| A borrowed identity | Proxmox VE | Verify the backup identity and isolate the restored VM. | Recovery planner |
| Before the opening bell | Homelab | Check the private proxy and confirm the result from a client. | Shift lead |

The assignment uses the next available unit in that pathway. The case has its own evidence and decision. The learner can finish the lesson before or after the investigation. The handover requires a correct decision and a passed assessment. The learner reviews the written note.

## Keep progress meaningful

- The section indicator follows the current reading position. A bookmark records where to resume.
- The skill map counts passed assessments. Suggestions use first-attempt errors and retries.
- A badge records completion of a fictional case. It makes no claim about production access or independent competence.
- Simulated time shows the consequence of a choice. A break costs no time. No deadline or streak controls access.
- The inventory drill follows recorded requirements. A cable alone gives no evidence that one service needs another.
- Learners can hide Night Shift and continue through the existing lesson cards. They can return to the same case later.

See the [learner guide](USER_GUIDE.md#start-night-shift) for the controls and the [acceptance checks](ACCEPTANCE_TESTS.md#homelab-inventory-and-night-shift) for the test results.
