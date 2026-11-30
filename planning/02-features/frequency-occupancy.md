# Frequency occupancy

**Baseline:** v7 spec §5 (rendering, axis maths, interaction contract, band editor) is
normative and is not repeated here. This file lists the hardening and the changes.

## 1. Unchanged from v7

Layout and geometry of the cell, the six lanes and their labels and colours, the axis
functions `pos` / `inv` / `oct`, the create algorithm, the drag and resize algorithms, the
snap grid (C1–C10), the 3 px movement threshold, the drag chip, the editor's layout, the Hz
parser's accepted inputs, the preview text, and the exact invalid message.

## 2. Changes and hardening

### 2.1 Stable identity

Every lane is addressed by `(trackId, dimension)`, never by row or lane index. The v7
`flane{i}_{j}` IDs do not survive.

### 2.2 Editor placement

The editor is rendered in a layer above the grid (a portal), not inside the frequency cell,
so it is never clipped by a row.

1. Preferred position: below the band, left edge aligned with the band's left edge.
2. If it would overflow the visible viewport bottom, flip above the band.
3. Clamp horizontally to the visible part of the frequency column, with a 5 px inset.
4. Recompute on scroll and resize while open. If the band's row scrolls fully out of view,
   the editor closes and the draft is discarded.

### 2.3 Mode toggle must not destroy precision

The editor keeps **two drafts**: the Hz draft (text of both fields) and the octave draft
(two indices). Switching modes shows the other draft; it does not convert one into the
other, except the first time octave mode is shown, when it is seeded with the nearest valid
C boundaries.

- Apply commits whichever mode is showing.
- Switching Hz → Octave → Hz without applying shows the original Hz text again.
- In octave mode, when the committed band is off-grid, the preview line appends
  ` · snaps from 38 – 220 Hz` (using the committed values) so the approximation is visible
  before Apply.

### 2.4 Narrow bands

When a band renders narrower than 14 px, the two 6 px edge zones would overlap. In that
case the band has **no edge zones**: the whole band is a body-drag target, and resizing is
done in the editor. The hover outline still shows.

### 2.5 Double-click safety

- A double-click on a band never starts a drag (the 3 px threshold already covers this) and
  never creates a band in the lane beneath.
- A double-click that lands on the editor layer never reaches the lane.
- Creating a band does not open the editor (v7 behaviour, kept).

### 2.6 Gesture robustness

- Pointer capture is taken on pointer down and released on up, cancel, and lost capture.
  Lost capture is treated as cancel: the band returns to its pre-drag bounds.
- `Escape` during a drag cancels it.
- If the track is removed while a drag or editor is active (by undo, for example), the
  gesture ends without writing.
- Only the primary button starts a gesture.

### 2.7 One transaction per gesture

A completed drag, an editor Apply, a create, and a delete each produce exactly one undo
step (see [undo-redo](undo-redo.md)). A drag that ends where it started produces none.
Nothing is written to the project store while a drag is in flight: the band previews from
view state and commits on pointer up.

### 2.8 Delete

The trash button deletes immediately, as in v7. There is no confirmation; undo is the
safety net.

### 2.9 Tooltip

The native `title` tooltip is replaced by the accessible name (see
[keyboard-and-accessibility](keyboard-and-accessibility.md) §3); the hover outline and the
drag chip carry the visual feedback. A native tooltip on a 7 px target that is also a
double-click target gets in the way.

### 2.10 Group rows

Group rows have the same six lanes, but nothing in them is editable. Each lane shows the
union of the bands of the sounds inside the group, as one or more read-only segments in the
derived style; see [tracks-and-groups](tracks-and-groups.md) §7. Every interaction in this
file applies to sound rows only.

## 3. Acceptance criteria

The v7 IDs F01–F13 apply as written. Additional:

| ID | Scenario | Pass condition |
|---|---|---|
| F14 | Open editor on an off-grid band, switch to Octave, switch back to Hz, Cancel | Stored band unchanged to full precision. |
| F15 | Same, but switch back to Hz and Apply without typing | Stored band unchanged to full precision. |
| F16 | Octave mode on an off-grid band | Preview shows the `snaps from` suffix with the committed values. |
| F17 | Band narrower than 14 px | No resize cursor anywhere on it; body drag works; editor opens on double-click. |
| F18 | Open editor on a band in the last visible row | Editor is fully visible and operable; nothing is clipped. |
| F19 | Scroll the page while the editor is open | Editor stays attached to its band; closes if the row leaves the viewport. |
| F20 | Press Escape mid-drag | Band returns to pre-drag bounds; no undo step is recorded. |
| F21 | Drag a band and release at the starting position | No undo step is recorded; project is not marked changed. |
| F22 | Reorder tracks, then edit a band | The edit lands on the same track as before the reorder. |
