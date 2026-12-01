# Open questions

Decisions still owed by the Requester. Each entry says what the prototype does in the
meantime, so none of them blocks starting the build. When one is answered, record it in
[06-decisions](06-decisions.md), update the affected spec, and remove it from here.

| ID | Question | Blocks the build? | Interim behaviour |
|---|---|---|---|
| OQ-3 | DAW integration target | No (phase 2–3) | Nothing built; two constraints fixed |

Closed on 2026-11-29, after the design review, and recorded in the decision log:

| Was | Outcome | Decision |
|---|---|---|
| OQ-1 Group aggregation | Group rows are derived and read-only | D-024 |
| OQ-2 Section label | `Frequency map` | D-031 |
| OQ-4 Nesting depth | Three levels; a future import reports deeper folders | D-030 |
| OQ-5 Sample content | v7 sample unchanged, plus a test-only nested fixture | D-029 |
| OQ-6 Measurement provenance | Not recorded in the prototype | D-028 |

---

## OQ-3 — DAW integration target (phase 2–3)

**Already fixed** (D-033, D-030, D-011): the first integration is user-initiated, never a
background writer; folders deeper than three levels are reported, not flattened; and the
project file reserves no integration fields until this question is answered.

**Still open:**

1. Which DAW or DAWs first?
2. Direction: read from the DAW only, or also write back?
3. A one-off import of a session's track list, or a sync the user can re-run against an
   existing project?
4. Which fields: track names and folder structure only, or also pan and levels? Frequency
   bands have no DAW equivalent and would stay manual. A DAW folder becomes a group, and a
   group holds no values (D-024), so a folder's own pan and fader have nowhere to go.
5. For a re-runnable sync: when an imported value and a typed value disagree, which wins?

**Interim:** nothing is built. The answers to 3 and 5 decide what fields the file needs, so
they are worth answering before phase 2 is planned rather than during it.
