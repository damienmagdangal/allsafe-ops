# Allsafe Ops identity

**Allsafe Ops** is a fictional infrastructure operations training platform. **Allsafe Cybersecurity** is its fictional organization. The learner works in **Infrastructure Operations** as an L1 Infrastructure Support Analyst. The project is unofficial and has no affiliation with a television production or real organization. Use original artwork, original scenarios and synthetic records.

## Names in the product

The sidebar wordmark reads **ALLSAFE OPS**. The text beneath it reads **Infrastructure Operations**. Use **Allsafe Ops** in ordinary prose and **Infrastructure Operations Platform** for the product description.

| Workspace | Purpose |
|---|---|
| Operations Center | Shift status, current work and measured activity |
| Service Desk | Incidents, service requests and changes |
| Infrastructure Lab | Scenario catalog and disposable Linux guests |
| Allsafe Knowledge Base | Knowledge articles and reviewable documentation |
| Analyst Development Program | Learning activities and prerequisites |
| Analyst Workboard | Personal Kanban tasks |
| Allsafe L2 Support | Progressive hints and escalation context |
| Competency Assessment | State checks and assessment evidence |
| Allsafe Automations | Generation, scheduling and operational controls |
| Integrations | Optional outbound notifications |
| Administration | Restricted operator actions |
| Settings | Personal preferences |

Use the department's full name in navigation and training records. Fictional departments can include Infrastructure Operations, Network Operations, Security Operations, Service Desk, Engineering, Application Support, Finance and Human Resources. Only assign a department to a record when the application has that data.

## Record and deployment identity

| Item | Convention or example |
|---|---|
| Repository | `allsafe-ops` |
| Suggested checkout directory | `Allsafe-Ops` |
| Python package | `allsafe_ops` |
| Database file | `allsafe_ops.db` |
| Compose project and webhook source | `allsafe-ops` |
| Environment settings | `ALLSAFE_OPS_` prefix |
| Managed guest names | `allsafe-` prefix and the run identity |
| Guest hostname | `allsafe-files-01` |
| Synthetic DNS | `allsafe.test` or another configured reserved `.test` name |
| Local reporting time | `Asia/Manila` |
| Event timestamp | UTC with offset |
| Ticket identifiers | Prefix, Manila calendar year and sequence, such as `INC-2026-0001`, `SR-2026-0001`, `CHG-2026-0001` |

A guest account such as `analyst01` can belong to the Linux group `allsafe-infra`. An Allsafe Ops account has a separate application login, role, session and work history. A Telegram bot username also has its own identity. The learner chooses an available one through BotFather.

Use **Allsafe NOC Bot** on Telegram. Name the Discord server **Allsafe Operations**. Name the Discord webhook **Allsafe Operations Bot**. Include the existing ticket reference, status and Manila time when the event carries them. Use a fixed severity label and a readable status. Document routes and credential handling in the [n8n course](N8N_INTEGRATION.md).

## Wordmark, type and color

The original geometric A in the application shell uses a rising chevron and a triangular counterform. It appears beside the product name. Users can identify it without color. The sidebar link has the accessible name “Allsafe Ops home.” Use the shape from the application shell when resizing it. Preserve its proportions and surrounding space.

The interface uses Inter where available with system sans-serif fallbacks. Monospaced text uses IBM Plex Mono where available with platform monospace fallbacks. Apply monospace to Linux commands, terminal output, paths, machine names and identifiers. Keep article paragraphs in the interface text face.

Use the design tokens in `allsafe_ops/static/theme.css`. Dark is the initial theme. The light theme overrides page and semantic colors. The terminal preserves its dark surface in both themes. The following measured ratios use WCAG relative luminance and the opaque source colors. These values cover the listed pairs.

| Foreground and background | Dark contrast | Light contrast |
|---|---:|---:|
| Primary text on panel | 16.43:1 | 17.20:1 |
| Secondary text on panel | 10.95:1 | 10.01:1 |
| Muted text on panel | 7.22:1 | 5.96:1 |
| Selected navigation text on active row | 13.34:1 | 14.21:1 |
| Primary button text on button | 17.58:1 | 16.35:1 |
| Information text on information surface | 6.92:1 | 6.14:1 |
| Warning text on warning surface | 8.24:1 | 6.06:1 |
| Critical text on critical surface | 7.53:1 | 5.65:1 |
| Focus outline on page | 8.90:1 | 6.59:1 |
| Control boundary against input fill | 4.17:1 | 3.49:1 |
| Control boundary against raised panel | 3.49:1 | 3.28:1 |
| Terminal text on terminal surface | 14.42:1 | 14.42:1 |

## Interface checks

1. Tab from the address bar. Use **Skip to content** to reach the workspace. Check a visible focus outline on links, fields and controls.
2. Open the small-screen menu. Ensure its expanded state matches the visible navigation. Keep long labels readable at increased text size.
3. Inspect each status indicator. Its text must explain the state by itself.
4. Switch between dark and light. Check text, focus and control boundaries on the surface where they appear. Recalculate contrast after token changes.
5. Enable reduced motion in the operating system. Verify that the main workflow remains usable with motion reduced.
6. Inspect the About text, README and scenario data for synthetic identity, correct module names and upstream notices. Keep original upstream project names in licensing records.
