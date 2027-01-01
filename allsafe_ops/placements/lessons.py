"""Companion briefs for the existing courses. No private placement solutions."""

from dataclasses import dataclass

VERSION = "1"


@dataclass(frozen=True)
class Module:
    title: str
    skill: str
    lessons: tuple[str, ...]
    minutes: int
    difficulty: str
    prerequisite: str
    objective: str
    use: str
    mechanism: str
    flow: str
    example: str
    interpretation: str
    guided: str
    mistake: str
    reference: str
    deliverable: str


MODULES = {
    "permissions": Module(
        "Restore team access",
        "linux.access.effective",
        ("linux/10", "linux/9", "linux/31"),
        25,
        "Beginner",
        "Read an account and group listing. Recognize the three permission classes.",
        "Repair a file policy. Prove the intended reader can read and an unrelated user cannot.",
        "A support engineer must restore access to a shift report without granting write access to readers.",
        "For a regular file without ACLs, the owner class wins first, then the matching group, then other. Linux does not combine these classes. Each octal digit sums read (4), write (2) and execute (1).",
        "Identity → file group → applicable mode bits → allowed operation",
        "id mila\nstat -c '%U %G %a' summary.txt\n# reporter sales 600\nchmod g+r summary.txt",
        "Use id to check supplementary groups. The stat output shows the owner, group and mode. If Mila belongs to sales, adding group read changes 600 to 640. Check both an allowed and a denied reader.",
        "A sales reader still gets permission denied at 640. Compare the file group with the reader’s groups. Check traversal on parent directories before changing a live policy.",
        "Avoid recursive changes. Record the original group and mode. Restore both if the negative access check fails.",
        "https://www.gnu.org/software/coreutils/manual/html_node/File-permissions.html",
        "A permission matrix with a positive and negative access test.",
    ),
    "services": Module(
        "Diagnose an active service",
        "linux.services",
        ("linux/14", "linux/15", "linux/30"),
        30,
        "Intermediate",
        "Read a unit status, an environment file and a local endpoint.",
        "Identify a configuration mismatch. Recover the correct report and verify a cold reload.",
        "Application support must explain why a running service cannot satisfy the agreed request.",
        "A unit can be active while its listener or route differs from the caller’s contract. An HTTP response establishes that a request reached a responder. Content and authorization need separate checks.",
        "Unit → environment → listener → route → authorized result",
        "systemctl status summary.service\njournalctl -u summary.service -b -n 20\nss -ltn\n# LISTEN 127.0.0.1:8091",
        "The journal filter limits the sample to this unit and boot. Compare the actual listener with the expected local port. If both match, check the route and response body. In the exercise, preview uses in-memory requests.",
        "For a healthy process that returns 404, compare /sales with the path in the deployed configuration. Check that a visitor still gets a denial after repair.",
        "Do not expose a private listener on all interfaces. Save the last working revision before a change. A unit file edit needs daemon-reload. An environment file change needs a process restart to take effect.",
        "https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html",
        "A deployment check with the expected route, access test and rollback revision.",
    ),
    "capacity": Module(
        "Recover filesystem headroom",
        "storage.capacity",
        ("linux/23", "linux/17", "linux/20"),
        30,
        "Intermediate",
        "Distinguish files, file sizes and filesystem usage.",
        "Identify the exhausted resource. Reduce usage and verify that the archive can restore every original.",
        "An on-call administrator must protect pending work while clearing a spool alert.",
        "Free bytes and free inodes are separate limits. Many small files may exhaust the inode budget before storage fills. This fixture counts one slot per file and uses logical byte sizes.",
        "Usage → limiting resource → closed records → archive → restore test",
        "df -h /srv/queue\ndf -i /srv/queue\ndu -sh /srv/queue/closed\n# 54% blocks used, 99% inodes used",
        "df checks the containing filesystem. Its -i option reports inode use. du estimates usage under a directory. At 99% inode use, combine closed files into fewer entries. Count the new archive too.",
        "Combine six closed files into a single archive. Predict the net change of five file slots. Compare the measured usage and test extraction before retiring originals.",
        "Never remove pending work to clear an alert. On a real volume, reserve temporary space or stage elsewhere. Keep a verified copy for reversal.",
        "https://www.gnu.org/software/coreutils/manual/html_node/df-invocation.html",
        "Before and after capacity measurements with a retention and rollback procedure.",
    ),
    "restore": Module(
        "Prove a backup restore",
        "storage.restore",
        ("linux/24", "linux/23", "linux/48"),
        35,
        "Intermediate",
        "Read a backup inventory and identify a recovery point.",
        "Reconstruct a complete ledger in staging and verify journal continuity, totals and service identity.",
        "A client needs evidence that a backup supports recovery to a specific transaction.",
        "A complete image gives a base. An incremental journal assumes the preceding sequence has already been applied. A successful archive operation alone says nothing about application consistency.",
        "Full image → matching journal → empty staging target → checks → handover",
        "unzip -t orders-full.zip\nunzip -l orders-full.zip\n# Manifest ends at 70. Journal 71 requires 70.",
        "The test checks archive integrity. The listing checks expected names and sizes. In an isolated restore, verify the base sequence, apply 71, and compare the recovered total with the source control total.",
        "A base ends at sequence 68 and the requested journal requires 70. Identify the gap before starting recovery. Select the matching full image and test the replay in staging.",
        "Do not restore over the active release. Stop on a missing sequence. Keep the prior release available and defer promotion until the owner signs off.",
        "https://www.postgresql.org/docs/current/continuous-archiving.html",
        "A client recovery receipt with scope, verified total, retained release and a decision on cutover.",
    ),
    "reconciliation": Module(
        "Reconcile duplicate payments",
        "db.query",
        ("sql/24", "sql/14", "sql/12"),
        30,
        "Intermediate",
        "Read a table and write SELECT and WHERE clauses.",
        "Group at the requested business grain. Calculate repeat counts and reconcile the total on changed data.",
        "A billing support engineer must distinguish repeated keys from a duplicate charge before escalating.",
        "WHERE filters individual rows. GROUP BY defines one result per key. HAVING filters aggregates. COUNT(column) skips nulls. COUNT(*) counts all rows. Keep money in integer cents.",
        "Rows → scope → group → threshold → ordered totals",
        "SELECT account, COUNT(*) AS copies, SUM(cents) AS total\nFROM invoices WHERE state = 'open'\nGROUP BY account HAVING COUNT(*) > 1 ORDER BY account",
        "If A has two open items worth 40 and 60 cents, its output is A, 2, 100. One closed item is excluded. A single open item for B does not reach the threshold.",
        "Change the threshold to at least three. Test groups of two, three and four. Compare the sum of qualifying groups against their underlying rows.",
        "A repeated merchant does not prove a duplicate charge. Keep the previous report definition. Escalate discrepancies before proposing any data change.",
        "https://www.postgresql.org/docs/current/tutorial-agg.html",
        "A read-only reconciliation report with the grain, filters, qualifying total and limitations.",
    ),
    "pipeline": Module(
        "Reconcile a shift log",
        "linux.shell",
        ("linux/6", "linux/3", "linux/5"),
        25,
        "Beginner",
        "Read a pipeline and distinguish standard output from diagnostics.",
        "Produce service counts from rotated logs. Keep diagnostics separate and disclose missing coverage.",
        "A support lead needs an accurate subtotal before deciding whether a failure affects one service.",
        "The shell connects standard output to the next process. Standard error remains separate. Default awk fields split on whitespace. Sort identical keys together before counting adjacent runs.",
        "Readable logs → select severity → group services → count → reconcile",
        """awk '$2 == "INFO" {print $3}' a.log b.log 2> sample.err | sort | uniq -c
printf '%s\\n' "${PIPESTATUS[@]}" """,
        "With two INFO rows for api and one for web, expect 2 api and 1 web. Bash records each stage status in PIPESTATUS. Inspect it immediately. A successful last stage can mask a failed reader.",
        "Replace the separator before api with a tab. Add a WARN message that mentions INFO. Confirm the INFO counts stay unchanged.",
        "Redirection can truncate a file. Use a fresh error destination. Retain the input logs and prior rule. Never report complete coverage after a read failure.",
        "https://www.gnu.org/software/gawk/manual/html_node/Default-Field-Splitting.html",
        "A partial count with an explicit coverage gap and escalation owner.",
    ),
    "accounts": Module(
        "Reconcile a group change",
        "linux.identity",
        ("linux/9", "linux/8", "linux/10"),
        20,
        "Beginner",
        "Recognize the owner and group on a regular file.",
        "Restore a report reader without replacing existing memberships or granting administration.",
        "A new team member still receives a denial after a membership request was processed.",
        "A login initializes supplementary groups from the account database. Changing a directory record does not update existing process credentials.",
        "Approved roster → directory → fresh login → file check",
        "id -nG mila\nid -nG\n# directory · staff print audit\n# session · staff print",
        "Run the second command as Mila. The named lookup includes audit but the current process lacks it. A fresh login may suffice.",
        "Compare the named lookup and current credentials. Identify an unrelated membership to preserve. Repeat the file test after a fresh login.",
        "A replacement list can remove unrelated groups. Preserve the roster. Plan session renewal with the user. The relogin exercise instruction is a model action.",
        "https://www.gnu.org/software/coreutils/manual/html_node/id-invocation.html",
        "A before and after roster with one permitted and one denied operation.",
    ),
    "timers": Module(
        "Recover a missed report",
        "linux.schedule",
        ("linux/16", "linux/14", "linux/15"),
        25,
        "Intermediate",
        "Read a service journal and distinguish activation from successful output.",
        "Repair a calendar timer for Manila time and recover one missed run after shutdown.",
        "The reporting guest runs on demand. The client requires one catch-up run after downtime.",
        "OnCalendar selects a wall clock event. Persistent stores the last trigger for calendar timers. The timer can catch up once after missed events. The service must handle retries safely.",
        "Local deadline → calendar → timer activation → service → saved report",
        "systemd-analyze calendar '*-*-* 16:00:00 UTC'\nsystemctl list-timers --all\njournalctl -u sales.service -b",
        "16:00 UTC is midnight the next day in Manila. Inspect the next event, actual service exit and resulting report separately.",
        "Model three missed daily events and one restart. Compare Persistent=yes with no. Verify a single catch-up and a normal next run.",
        "Do not run cron and the timer together. Preserve the earlier unit. In a disposable guest reload the manager and restart the timer after review.",
        "https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html",
        "A local time conversion and a downtime test with output counts.",
    ),
    "boot": Module(
        "Recover a required data mount",
        "linux.boot",
        ("linux/37", "linux/20", "linux/14"),
        35,
        "Advanced",
        "Distinguish the boot disk from a data volume. Read a six-field fstab record.",
        "Identify the failed boot stage. Restore a required mount across device renumbering.",
        "A reporting guest reaches emergency mode after its data disk moves.",
        "After root becomes available, systemd generates mount units from fstab. A missing required data mount can block normal startup. Kernel device names can change. Check for duplicate identifiers before relying on UUID or LABEL.",
        "Firmware → loader → kernel and initramfs → root → local mounts → service data",
        "journalctl -b -u srv-sales.mount\nlsblk -f\nfindmnt --verify\nfindmnt --mountpoint /srv/sales",
        "A timeout after root mounted points to the data dependency. Compare the recorded identifier and type with the inventory. Static validation cannot prove a successful mount.",
        "Trace a required volume that moves from vdc1 to vdb1. Verify the stable identity, options and service data on both boots.",
        "Never edit a host mount table. Keep console access and an offline recovery point. Do not make a required mount optional to hide a failure.",
        "https://man7.org/linux/man-pages/man5/fstab.5.html",
        "A console diagnosis with both boot checks and a rollback decision.",
    ),
}
