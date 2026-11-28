# Security and operational boundaries
Use a dedicated training host. Run the web service without a Docker socket or hypervisor credentials. The worker holds provider access. Both processes trust the database directory and its operating-system owner. A database writer is a trusted operator. Keep this directory off shared drives and network filesystems.

Application passwords use scrypt with individual random salts. Browser sessions expire after eight hours. The cookie is HttpOnly and SameSite Strict. Changes require a session-specific CSRF token. The terminal checks the Origin, assigned analyst, active session and run state. Its worker grant expires in eight seconds and is consumed once. Closing a session revokes terminal access. Guest command output is streamed and is not automatically recorded. Review evidence manually before saving it. Redaction cannot identify every secret.

Docker guests have no network, no bind mounts, a read-only image, bounded tmpfs mounts, CPU and memory limits, a PID limit and a restricted capability set. A guest root account can change exercise fixtures. Assessment measures lab state and is suitable for practice, not high-stakes certification. Private handlers, grading fixtures and root causes live outside static routes. An operator with source access can inspect them.

When a worker stops during an operation, recovery holds the reservation. Inspect the worker and its owned guest. Clear the emergency stop, then select Recover lab as administrator. Recovery of a ticket rebuilds its guest. Stop the worker before external host maintenance. Never reuse an unrelated VM as a template.

Webhook destinations are operator-pinned by URL and IP. The sender connects to the approved IP and verifies TLS identity for HTTPS. It refuses redirects. The worker logs status rather than headers or bodies. Keep shared secrets in a protected service environment. For LAN deployment, terminate TLS at a trusted local reverse proxy, configure the approved hostname, secure cookies and correct external origin handling, and test sign-in and WebSocket origin validation before enabling access. The supported quick start uses loopback.

The frontend lockfile and bundled library license inventory are included. The previous audit found low-severity advisories in the asset build/math dependency tree. Review current advisories before distributing a release.
