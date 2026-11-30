# Open questions

Decisions still owed by the Requester. Each entry says what the prototype does in the
meantime, so none of them blocks starting the build. When one is answered, record it in
[06-decisions](06-decisions.md), update the affected spec, and remove it from here.

| ID | Question | Blocks the build? | Interim behaviour |
|---|---|---|---|
| OQ-1 | Group aggregation | No | Groups are manual rows (candidate A) |
| OQ-2 | Name of the section label | No | `Frequency map` |
| OQ-3 | DAW integration target | No (phase 2–3) | Seam only |
| OQ-4 | Nesting depth | No | Three levels |
| OQ-5 | Sample project content | No | The flat v7 fixture |
| OQ-6 | Measurement provenance for levels | No | Not recorded |

---

## OQ-1 — Group aggregation

**Background.** Nesting is in the prototype. The Requester asked for aggregation to be in
the design and reserved its behaviour for a later decision. The fixed parts of the design
and the three candidates are in
[tracks-and-groups](02-features/tracks-and-groups.md) §7; mockup board 5 draws them.

**Questions, in the order they need answering:**

1. **Which candidate?**
   - **A — Manual.** The group row shows only what was typed for it.
   - **B — Derived.** The group row shows only the aggregate of its descendants and is
     read-only while it has children.
   - **C — Manual with derived underlay.** Typed values as normal, aggregate outlined
     behind them.
   - Or a per-group switch between two of these.
2. **Frequency lanes:** envelope (lowest low to highest high) or true union with gaps? A
   union needs several derived segments in one lane, which the one-band-per-lane rule
   currently forbids for typed bands.
3. **Pan:** show the left-to-right range of the descendants, their mean, or nothing?
4. **RMS:** power sum of descendants, the largest descendant, or nothing? If a power sum:
   is a descendant with unset RMS skipped (making the sum a lower bound, and should the
   readout mark that), or does it make the aggregate unset?
5. **Peak:** the largest descendant peak, or nothing?
6. **When shown:** always, or only when the group is collapsed (when the children are not
   visible to compare)?
7. **PNG export:** are derived values drawn in the export?
8. Under B, what happens to values already typed on a group when it gains its first child:
   kept hidden and restored if it becomes empty again, or discarded?

**Recommendation, for what it is worth:** C, with envelope bands, a pan range, power-sum
RMS marked as an estimate, and maximum Peak, shown always. It keeps the engineer's own
bus-level numbers (which is what a real bus meter would give and what no sum of children
can reproduce) while making disagreement between the plan for the group and the plan for
its parts visible. B is simpler to explain but throws away the ability to record a measured
bus level.

**Interim:** candidate A. No aggregation code or derived rendering is built until this is
answered.

---

## OQ-2 — Name of the section label

The v7 app bar has a tab reading `Arrangement`, which describes a time-based view the app
does not have. The prototype shows a single non-interactive label there.

**Question:** what should it say? Options: `Frequency map`, `Mix map`, `Map`, or remove the
label entirely until a second view (Snapshot) exists.

**Interim:** `Frequency map`.

---

## OQ-3 — DAW integration target (phase 2–3)

**Questions:**

1. Which DAW or DAWs first?
2. Direction: read from the DAW only, or also write back?
3. Mode: a one-off import of a session's track list, a re-runnable sync, or a live link
   while the DAW is open?
4. Which fields: track names and folder structure only, or also pan and levels? Frequency
   bands have no DAW equivalent and would stay manual.
5. When an imported value and a typed value disagree, which wins?

**Interim:** nothing is built. The schema reserves `link` and `provenance`
([01-data-model](01-data-model.md) §2.5) and the server owns the seam
([00-overview](00-overview.md) §8). The answers to 3 and 5 are the ones most likely to
change phase-1 code, so they are worth answering before phase 2 is planned rather than
during it.

---

## OQ-4 — Nesting depth

The spec allows three levels (group → group → track). DAW folder tracks can nest deeper,
but each level costs 10 px of a 155 px name column, and at depth 2 a name already has
about 60 px.

**Question:** is three levels enough? If deeper nesting is wanted, the track column needs
to become wider or resizable, which is a change to the v7 layout.

**Interim:** `MAX_DEPTH = 2` (three levels), one constant.

---

## OQ-5 — Sample project content

The sample is the v7 fixture: eight flat rows, no groups. It therefore does not demonstrate
nesting, and two of its rows are classified `DRUM GROUP` while being plain sounds.

**Question:** keep the v7 fixture exactly (it is the visual-regression baseline), or ship a
second, nested sample alongside it?

**Interim:** the v7 fixture only.

---

## OQ-6 — Measurement provenance for levels

RMS and Peak are typed numbers with no record of how they were measured (which meter, what
RMS window, sample peak or true peak, what section of the song). The v7 spec flags this as
unspecified. Two engineers' numbers, or one engineer's numbers from two meters, are not
comparable.

**Question:** should a project (or a track) carry a free-text or structured note of the
measurement method? This also bears on OQ-1: a power-sum RMS is only meaningful if the
children were measured the same way.

**Interim:** not recorded.
