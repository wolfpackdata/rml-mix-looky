# Tracks and groups

New in the prototype. The v7 reference shows eight fixed rows with placeholder controls; v7
spec §10.1 sketches track management but says nothing about nesting. Visuals are in
[03-ui-design](../03-ui-design.md) §4–§5 and mockup boards 1, 2, 3, and 5.

## 1. Concepts

- A **track** is a row. It is either a **sound** or a **group**.
- A **group** can contain sounds and other groups. A sound contains nothing.
- Depth is limited to three levels: a root row, a row inside a group, and a row inside a
  group that is itself inside a group (`MAX_DEPTH = 2`, counting from 0). The cap is final
  for the prototype (D-030).
- A group is a full row, but it holds no values of its own: its lanes, pan, and levels show
  what is calculated from the sounds inside it and are read-only (§7). An empty group is
  valid and its value cells are blank.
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

Defaults: empty classification; for a sound, all six bands null, pan 0, RMS and Peak unset
(a group has none of these); colour taken from the default palette in [03-ui-design](../03-ui-design.md) §4.4 by cycling on the number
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
| Colour… | all | Opens the colour popover: the 12 default swatches plus a hex field accepting `#rgb` or `#rrggbb`, in either case. On Apply, `#rgb` is expanded and the value lower-cased, so `#AbC` is stored as `#aabbcc`. Invalid hex blocks Apply. |
| Duplicate | all | Copies the track (and, for a group, its whole subtree) with new IDs, inserted immediately after the original at the same level, named `<name> copy`. Refused with a message if it would exceed 500 tracks. |
| Move up / Move down | all | Moves among siblings only. Disabled at the first / last sibling. |
| Move into group ▸ | all | Submenu of groups this track may legally move into. |
| Move out of group | nested tracks | Becomes the next sibling of its former parent. |
| Ungroup | groups with children | Removes the group row; its children take its place at its level. Nothing else is lost, because a group holds no values. |
| Delete | sounds, empty groups | Removes the row. |
| Delete group and N tracks | groups with children | After confirmation (below), removes the group and every descendant. N is the descendant count. |

Double-clicking the name starts Rename; double-clicking the classification starts
Classification.

Deleting a sound or an empty group, and Ungroup, have **no confirmation dialog**. Deleting
a group that has children asks first (D-015, revised): a modal dialog
`Delete "Drums" and its 4 tracks?` with `Cancel` (default focus) and `Delete`. The keyboard
`Delete` key follows the same rule.

Every delete and ungroup is one undo step, and a toast appears for 8 seconds:
`Deleted "Drums" and 4 tracks · Undo`. The toast's Undo is the same operation as `Ctrl+Z`.
The toast is announced through the live region and its `Undo` button is reachable with
`Alt+U` while it is showing, without moving focus out of the grid.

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
- A collapsed group hides all its descendants. The group row itself stays fully visible,
  and still shows the values calculated from the hidden rows.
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

## 7. Group aggregation

Decided (D-024, which closed OQ-1): a group row is **derived**. It shows only what is
calculated from the sounds inside it, and it is read-only.

### 7.1 Rules

1. **Derived, never stored.** A pure function
   `aggregateGroup(descendantSounds) -> GroupAggregate` in `shared/` computes every value on
   a group row. The file holds no values for a group
   ([01-data-model](../01-data-model.md) §2.2).
2. **Over all descendant sounds.** Sounds at any depth inside the group count equally. A
   subgroup contributes through its sounds, so the result is the same whether the subgroup
   is collapsed or expanded.
3. **Always shown**, collapsed or expanded, and drawn in the PNG export.
4. **Read-only.** A group's lanes, pan, and levels have no handles and open no editors.
   Pointer and keyboard editing gestures on them do nothing. Each cell's accessible
   description says `Calculated from N tracks`.
5. **Empty is blank.** A group with no descendant sounds (no children, or only empty
   subgroups) shows empty lanes, no pan marker, and no level readouts. It does not show the
   unset dash, which means "not measured" on a sound.
6. **Derived style.** Group values are drawn so they are never mistaken for typed ones:
   bands as a 1 px outline in the dimension colour with a 24% fill, pan as a hollow bar,
   levels as hollow markers. Mockup board 5.

### 7.2 What each cell shows

| Cell | Calculation | Display |
|---|---|---|
| Frequency lane, per dimension | The **union** of the descendants' bands in that dimension. Bands that overlap or touch merge into one segment; a gap stays a gap. | One derived segment per merged range, so a lane can show several. The one-band-per-lane rule applies to typed bands on sounds only. A dimension no descendant uses is empty. |
| Pan | The leftmost and rightmost descendant pan. | A hollow bar from one to the other on the pan rail; a single hollow marker if they are equal. Readout as a range, for example `L30 – R15`, or one value if equal. |
| RMS | Power sum of the descendants: `10 · log10(Σ 10^(rms/10))`, rounded to 0.1. **Unset if any descendant sound has unset RMS.** | Hollow marker and a readout prefixed `≈`, for example `≈ −9.4`. It is an estimate that assumes uncorrelated signals, not a bus measurement. |
| Peak | The largest descendant Peak. **Unset if any descendant sound has unset Peak.** | Hollow marker and a readout prefixed `≥`, for example `≥ −3.0`: the real bus peak can be higher. |

A power sum can exceed 0 dBFS. The readout shows the calculated number (for example
`≈ +1.8`) in the invalid colour, and the marker sits at the top of the scale.

When a group's RMS or Peak is unset because a descendant is unset, the readout shows `—`
and its accessible description names the count: `2 of 5 tracks have no RMS`.

### 7.3 Not in the prototype

Typed bus-level values on a group, a per-group choice of calculation, and any record of how
levels were measured (D-028). A measured bus level has nowhere to be entered; that is the
accepted cost of the derived model.

## 8. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| T01 | Add track with nothing selected | Appended at root end; selected; name in rename mode; defaults per §2. |
| T02 | Add track with an expanded group selected | New track is the group's last child. |
| T03 | Add group at the depth limit | Inserted as a sibling instead; file still validates. |
| T04 | Rename to an empty string | Rejected; previous name kept. |
| T05 | Set colour by hex and by swatch; enter `#AbC` | Colour strip updates; band colours do not change; the file holds `#aabbcc`. |
| T06 | Rename a track to `<img src=x onerror=alert(1)>` | Shown as literal text; no script runs. |
| T07 | Drag a sound onto the middle of a group | Becomes its last child; contiguity holds. |
| T08 | Drag a group between two root rows | Whole subtree moves; order within it preserved. |
| T09 | Drag a group onto its own descendant | No drop indicator; nothing changes on release. |
| T10 | Drag a two-level group into another group | Refused (would exceed depth). |
| T11 | `Alt+↑`, `Alt+↓`, `Alt+→`, `Alt+←` | Behave as §4.4; each is one undo step. |
| T12 | Delete a group with 4 descendants | A confirmation dialog names the count; `Cancel` changes nothing. On `Delete`, 5 rows are removed; the toast names the count; Undo restores all 5 with every value intact and in place. |
| T13 | Ungroup | Children take the group's position at its level, in order. |
| T14 | Duplicate a group | New subtree with new IDs directly after the original; values equal. |
| T15 | Collapse a group, reload the project | Still collapsed. |
| T16 | Collapse a group | Row numbers of rows below it do not change. |
| T17 | Edit a band, reorder tracks, undo twice | Band and order both restored. |
| T18 | Any sequence of the above | `validateTree` passes after every step (property-based unit test over random operation sequences). |
| T19 | Header subtitle | Matches the actual counts after every add, delete, ungroup, and duplicate. |
| T20 | A group whose sounds have Signal bands 50–100 Hz and 8–16 kHz | The group's Signal lane shows two derived segments with a gap between them. |
| T21 | Same group, add a sound with Signal 90–200 Hz | The low segment becomes 50–200 Hz; still two segments. |
| T22 | Group of sounds panned −30, 0, +15 | Pan cell shows a hollow bar from −30 to +15 and the readout `L30 – R15`. |
| T23 | Group of two sounds with RMS −12.0 each | Group RMS reads `≈ −9.0`. |
| T24 | Clear RMS on one of them | Group RMS shows `—`; the description reads `1 of 2 tracks have no RMS`. |
| T25 | Group of sounds with Peak −6.0 and −3.0 | Group Peak reads `≥ −3.0`. |
| T26 | Double-click, drag, and press editing keys on a group's lanes, pan, and levels | Nothing changes; no editor opens; no undo step. |
| T27 | An empty group, and a group holding only an empty subgroup | All value cells blank; no dash. |
| T28 | Collapse a subgroup inside a group | The outer group's values do not change. |
| T29 | Import a file whose group object has a `pan` field | Refused, naming the field. |
| T30 | Delete an empty group; delete a sound | No dialog; toast with Undo. |
| T31 | With a delete toast showing, press `Alt+U` | The delete is undone; focus stays in the grid. |
