# Tracks and groups

New in the prototype. The v7 reference shows eight fixed rows with placeholder controls; v7
spec §10.1 sketches track management but says nothing about nesting. Visuals are in
[03-ui-design](../03-ui-design.md) §4–§5 and mockup boards 1, 2, 3, and 5.

## 1. Concepts

- A **track** is a row. It is either a **sound** or a **group**.
- A **group** can contain sounds and other groups. A sound contains nothing.
- Depth is limited to three levels: a root row, a row inside a group, and a row inside a
  group that is itself inside a group (`MAX_DEPTH = 2`, counting from 0). OQ-4 asks whether
  that is enough.
- A group is a full row with its own lanes, pan, and levels. An empty group is valid.
- Exactly one track, or none, is **selected** at a time. Selection is view state. Clicking
  anywhere in a track cell selects that track. Multi-select is out of scope.

The file representation is in [01-data-model](../01-data-model.md) §2.2.

## 2. Adding

| Control | Result |
|---|---|
| `＋ Add track` | New sound named `New track`. |
| `＋ Add group` | New empty group named `New group`. |

Placement, for both:

- Nothing selected: appended at the end of the root.
- A sound selected: inserted immediately after it, as its sibling.
- An expanded group selected: inserted as the group's **last child**, if the depth limit
  allows; otherwise immediately after the group as its sibling.
- A collapsed group selected: inserted immediately after the group (and its hidden
  descendants) as its sibling.

Defaults: empty classification, all six bands null, pan 0, RMS and Peak unset, colour taken
from the default palette in [03-ui-design](../03-ui-design.md) §4.4 by cycling on the number
of existing tracks.

After adding: the new track is selected, scrolled into view, and its name is in inline
rename mode with the text selected. Escape at that point keeps the default name; it does not
remove the track.

## 3. Track menu

Opened by the `⋮` button, by right-click on the track cell, or by `Shift+F10` / the menu key
on a selected track.

| Item | Applies to | Behaviour |
|---|---|---|
| Rename | all | Inline edit of the name. Enter commits, Escape cancels. Empty or whitespace-only is rejected (reverts). Max 80 characters. |
| Classification… | all | Inline edit of the classification line. May be empty. Max 40 characters. Displayed upper-case; stored as typed. |
| Colour… | all | Opens the colour popover: the 12 default swatches plus a hex field accepting `#rgb` or `#rrggbb`. Invalid hex blocks Apply. |
| Duplicate | all | Copies the track (and, for a group, its whole subtree) with new IDs, inserted immediately after the original at the same level, named `<name> copy`. Refused with a message if it would exceed 500 tracks. |
| Move up / Move down | all | Moves among siblings only. Disabled at the first / last sibling. |
| Move into group ▸ | all | Submenu of groups this track may legally move into. |
| Move out of group | nested tracks | Becomes the next sibling of its former parent. |
| Ungroup | groups with children | Removes the group row; its children take its place at its level. The group's own bands, pan, and levels are discarded. |
| Delete | sounds, empty groups | Removes the row. |
| Delete group and N tracks | groups with children | Removes the group and every descendant. N is the descendant count. |

Double-clicking the name starts Rename; double-clicking the classification starts
Classification.

Delete and Ungroup have **no confirmation dialog**. Each is one undo step, and a toast
appears for 8 seconds: `Deleted "Drums" and 4 tracks · Undo`. The toast's Undo is the same
operation as `Ctrl+Z`.

## 4. Reordering and nesting by drag

The whole track cell is the drag handle (except the `⋮` button and any inline text field).
A drag starts after 4 px of vertical movement.

### 4.1 Drop targets

While dragging, the pointer's position over a row resolves to one of:

| Pointer position over target row | Meaning | Indicator |
|---|---|---|
| Top 25% | Insert before, as a sibling of the target | 2 px line in the focus colour across the track column at the target's top edge, indented to the target's depth |
| Bottom 25% | Insert after, as a sibling of the target (after its subtree) | Same line at the bottom edge |
| Middle 50% of a **group** | Insert as the group's last child | Group's track cell outlined in the focus colour |
| Middle 50% of a **sound** | Treated as top or bottom half | Line |

A collapsed group that is hovered in its middle for 700 ms expands.

### 4.2 Illegal drops

Not offered (no indicator, cursor `not-allowed`, release does nothing):

- Into itself or any of its own descendants.
- Any drop that would put any row of the dragged subtree deeper than `MAX_DEPTH`.

### 4.3 What moves

A dragged group carries its whole subtree. The dragged rows render at 50% opacity in place
during the drag; a compact ghost with the track name follows the pointer. Dropping on the
row's own current position is a no-op and records no undo step. Escape cancels.

### 4.4 Keyboard equivalents

With a track selected (focus in the track cell):

| Keys | Action |
|---|---|
| `Alt+↑` / `Alt+↓` | Move up / down among siblings. |
| `Alt+→` | Indent: become the last child of the sibling group immediately above, if there is one and depth allows. |
| `Alt+←` | Outdent: become the next sibling of the parent. |

All tree changes go through one pure function per operation in `shared/`, each of which
returns a `tracks` array that satisfies `validateTree`.

## 5. Collapse and expand

- A group with children shows a disclosure chevron. Click it, or press `←` / `→` on the
  selected group, to collapse or expand.
- A collapsed group hides all its descendants. The group row itself stays fully visible and
  editable.
- Collapsed state is stored in the project (`view.collapsedGroupIds`) and saved by the
  normal autosave, but collapsing and expanding are **not** undo steps.
- If the selected track becomes hidden by a collapse, selection moves to the collapsed
  group.

## 6. Numbering and header counts

- Row numbers are the track's position in the full display order (collapsed rows still
  count), two digits, three when there are 100 or more tracks. Numbers therefore do not
  change when a group is collapsed.
- The Tracks header subtitle reads `<s> sounds · <g> groups`, with singular forms where
  needed, and `No tracks yet` for an empty project.

## 7. Group aggregation — design slot, behaviour open (OQ-1)

A group with children raises the question of what its own row shows. The Requester asked
for aggregation to be part of the design and reserved the behaviour as an open decision.
This section fixes everything that does not depend on that decision.

### 7.1 Fixed regardless of the decision

1. **Aggregates are derived, never stored.** A pure function
   `aggregateGroup(group, descendants) -> GroupAggregate` in `shared/` computes them. No
   schema change is needed for any candidate below.
2. **A group always keeps its own stored values** in the file. Whether the UI lets the user
   edit them while children exist is part of the decision.
3. **Unset and null are "no data"**, never zero. A group whose descendants have no data in
   a dimension has no aggregate in that dimension.
4. **Rendering slot.** A derived value on a group row is drawn in a visually distinct
   "derived" style so it can never be mistaken for a typed value: band outline only (1 px
   in the dimension colour, no fill), pan as a hollow marker or a range bracket, levels as
   hollow markers. The style is shown on mockup board 5.
5. **Direct children or all descendants:** aggregates are computed over all descendant
   *sounds*; intermediate groups contribute through their own sounds, not their own stored
   values. (This is the only reading that stays consistent when a subgroup is collapsed.)

### 7.2 Prototype behaviour until OQ-1 is answered

Candidate A below: groups are manual rows and nothing is derived. `aggregateGroup` and the
derived rendering style are **not built** until the decision is made, so no speculative
code ships.

### 7.3 Candidates

Mockup board 5 draws A, B, and C for the same group.

| | Candidate | Group row shows | Group row editable? |
|---|---|---|---|
| A | **Manual** | Only what the engineer typed for the group. | Yes, always. |
| B | **Derived** | Only the aggregate of its descendants, in the derived style. | No, while it has children; yes when empty. |
| C | **Manual with derived underlay** | The typed values as normal, plus the aggregate drawn behind them in the derived style, so drift between the two is visible. | Yes, always. |

A per-group switch between these is possible but multiplies states; it is listed as a
sub-question rather than a candidate.

### 7.4 What "aggregate" would compute — each needs a ruling

| Dimension | Options | Note |
|---|---|---|
| Frequency lanes | (i) envelope: lowest low to highest high across descendants, per dimension; (ii) true union, which can have gaps | (ii) conflicts with the one-band-per-lane rule and would need a multi-segment derived band. |
| Pan | (i) a range bracket from the leftmost to the rightmost descendant; (ii) the mean; (iii) nothing | A mean of −30 and +30 reads "centre", which is misleading for a wide group. |
| RMS | (i) power sum of descendants (assumes uncorrelated signals); (ii) the maximum; (iii) nothing | A power sum is an estimate, not a bus measurement. Any unset descendant makes the sum a lower bound. |
| Peak | (i) the maximum of descendants; (ii) nothing | The true bus peak can exceed the largest child peak. |
| Collapsed vs expanded | Show aggregates always, or only when collapsed | |

The precise questions for the Requester are in
[04-open-questions](../04-open-questions.md) OQ-1.

## 8. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| T01 | Add track with nothing selected | Appended at root end; selected; name in rename mode; defaults per §2. |
| T02 | Add track with an expanded group selected | New track is the group's last child. |
| T03 | Add group at the depth limit | Inserted as a sibling instead; file still validates. |
| T04 | Rename to an empty string | Rejected; previous name kept. |
| T05 | Set colour by hex and by swatch | Colour strip updates; band colours do not change. |
| T06 | Rename a track to `<img src=x onerror=alert(1)>` | Shown as literal text; no script runs. |
| T07 | Drag a sound onto the middle of a group | Becomes its last child; contiguity holds. |
| T08 | Drag a group between two root rows | Whole subtree moves; order within it preserved. |
| T09 | Drag a group onto its own descendant | No drop indicator; nothing changes on release. |
| T10 | Drag a two-level group into another group | Refused (would exceed depth). |
| T11 | `Alt+↑`, `Alt+↓`, `Alt+→`, `Alt+←` | Behave as §4.4; each is one undo step. |
| T12 | Delete a group with 4 descendants | 5 rows removed; toast names the count; Undo restores all 5 with every value intact and in place. |
| T13 | Ungroup | Children take the group's position at its level, in order. |
| T14 | Duplicate a group | New subtree with new IDs directly after the original; values equal. |
| T15 | Collapse a group, reload the project | Still collapsed. |
| T16 | Collapse a group | Row numbers of rows below it do not change. |
| T17 | Edit a band, reorder tracks, undo twice | Band and order both restored. |
| T18 | Any sequence of the above | `validateTree` passes after every step (property-based unit test over random operation sequences). |
| T19 | Header subtitle | Matches the actual counts after every add, delete, ungroup, and duplicate. |
