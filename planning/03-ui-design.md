# UI design: changes from v7 and new surfaces

The v7 spec §3–§8 and its HTML define the look. This document specifies only what differs
or is new. Every new surface uses the v7 tokens (v7 spec §4.2); no new colours are
introduced except the two called out in §2 and §4.4.

**Mockups:** [`mockups/mix-looky-additions.html`](mockups/mix-looky-additions.html) (open
it in a browser; it is self-contained) and a full-page render,
[`mockups/mix-looky-additions-preview.png`](mockups/mix-looky-additions-preview.png).
Board numbers below refer to that page. Boards 1 to 3 were drawn before group rows became
derived (D-024): they show typed-looking values on group rows. Board 5, candidate B, is the
correct picture of a group row; the others are to be redrawn when the design is next
iterated. The mockups are static; they copy the v7
stylesheet unchanged and add only the classes described here.

| Board | Shows | Spec |
|---|---|---|
| 1 | Workstation with nested groups, track menu, unset track | §2–§5 |
| 2 | Colour popover, truncation at depth 2, delete toast | §4 |
| 3 | Drag indicators | §5 |
| 4 | Unset level states | [soundstage-and-gain-stage](02-features/soundstage-and-gain-stage.md) §4 |
| 5 | Derived group rows: the chosen model and the two candidates not chosen | [tracks-and-groups](02-features/tracks-and-groups.md) §7 |
| 6 | Project list and its empty state | §6 |
| 7 | Save states, notice bars, empty project | §3, §7 |

## 1. Principles carried over

- Dark theme only; no OS theme switching.
- System font stack; no font files.
- Flat, compact controls; 1–5 px radii; shadows only on floating surfaces.
- The six dimension colours are fixed and are never used for anything else.
- No decorative gradients; the pan fill is the only gradient.
- No footer legend.

## 2. App bar

Left to right (board 1):

| Element | Spec |
|---|---|
| Brand | `MIX LOOKY`, v7 brand style (13 px, 700, 3 px tracking, `#dfe2e9`). Cursor pointer; links to the project list. |
| Test chip | Only on a test instance. `TEST INSTANCE`, 9 px, 700, 1 px tracking, text `#141619` on `#e4f06e`, radius 3, padding 3 6. The fill reuses the Overdrive yellow deliberately: it is the most conspicuous colour already in the palette. This is the one place a dimension colour appears outside a lane. |
| Separator | v7 |
| Tempo, Meter | v7 styles. No `↕` glyph. Hover: value gets a 1 px `#424650` underline to signal editability. Editing: the value becomes a field styled like the v7 numeric editor input. |
| Separator | v7 |
| Section label | v7 tab style, text `▤  Frequency map` (D-031). |
| Spacer | |
| Project name | 11 px, `#c5c9d2`. Hover underline as above. Max width 280 px, ellipsis. |
| Save state | 10 px, `#959da9`; failed, conflict, and deleted states in `#f95954`. `Retry` is underlined. Fixed min-width 110 px, right-aligned, so the bar does not shift as the text changes. |
| Project menu | v7 common button, text `Project ▾`. |

## 3. Toolbar and notice bars

Toolbar (board 1): `＋ Add track`, `＋ Add group`, separator, `↶`, `↷`, spacer. Undo and
redo are v7 common buttons, 26 px minimum width, 40% opacity when disabled.

Notice bar (board 7): full width directly under the toolbar, background `#262a31`, bottom
border `#373a40`, padding 7 13, 11 px text `#c5c9d2`. A 6 px dot at the left: `#75acef` for
information (sample), `#d4bc4f` for attention (conflict, deleted elsewhere). Actions are v7
common buttons at the right. At most one bar shows; deleted outranks conflict, which
outranks sample.

## 4. Track cell

### 4.1 Layout

The 155 px column and 82 px row are unchanged. Inside the cell, left to right:

`[4 px colour strip] [indent] [row number] [chevron] [name / classification] [⋮]`

| Part | Spec |
|---|---|
| Indent | Left padding = 14 px + 10 px × depth. |
| Row number | v7. |
| Chevron | Groups with children only. `▾` expanded, `▸` collapsed, `#aeb4bf`, in a 9 px slot. Its hit area is 20 × 20 px centred on the glyph. Groups without children show no chevron and keep the slot empty so names align. |
| Name | v7 style. Single line, ellipsis. When a group is collapsed, a count follows the name: `+N` in 10 px `#747a85`, N = hidden descendants. |
| Classification | v7 style. Single line, ellipsis. An empty classification leaves the line blank; the name does not re-centre. |
| `⋮` | v7 glyph, now a real button with a 20 × 24 px hit area. |

Group rows use track-cell background `#1e2126` (the footer token) instead of `#21242a`, so
groups read as headers at a glance without a new colour. Selected still wins: `#2a2e35`.
Only the track cell's background changes. The other three cells keep the sound-row
geometry and rulers, but everything drawn in them is in the derived style (§4.6) and none of
it is interactive: no hover outline, no resize cursor, no handles, default cursor.

Truncated text is exposed in full through the accessible name and a tooltip on the name.

### 4.2 Inline rename

The name (or classification) is replaced in place by a field: background `#191c21`, 1 px
`#75acef` outline, radius 2, padding 2 3, same font as the text it replaces (board 1, last
row).

### 4.3 Track menu

Board 1. A floating menu anchored below the `⋮` button, flipping above when there is no
room, rendered in the same layer as the band editor.

- Surface: band-editor tokens (`#282c33`, border `#555d69`, radius 5, shadow
  `0 5px 20px #0009`), min-width 186 px, padding 4 0.
- Item: 11 px, padding 6 12. Shortcut hints right-aligned in 9 px `#858c98`.
- Hover / keyboard focus: background `#353a43`.
- Disabled: text `#6c7380`.
- Destructive (Delete, Ungroup): text `#f95954`.
- Separators: 1 px `#3e4149`, margin 4 0.

### 4.4 Colour popover

Board 2. Band-editor surface, 196 px wide. A 6 × 2 swatch grid, then a hex field, then
`Cancel` / `Apply` in the band-editor button style. The selected swatch has a 1 px white
outline with 1 px offset.

Default palette, in cycle order. The first eight are the v7 fixture accents; the last four
are new and chosen in the same subdued range:

`#ca7770` `#bc9a63` `#b9a76c` `#80ad91` `#729abf` `#ac8cc6` `#c27c9b` `#6aa8ae`
`#9fb06f` `#7f93c9` `#c9906a` `#8c9aa8`

### 4.5 Toast

Board 2. Bottom centre of the viewport, 24 px from the bottom. Surface `#30353d`, border
`#525966`, radius 5, padding 8 12, 11 px text; the action (`Undo`) in `#75acef`, 600.

### 4.6 Derived values on group rows

Board 5, candidate B. Rules are in
[tracks-and-groups](02-features/tracks-and-groups.md) §7.

| Value | Rendering |
|---|---|
| Band segment | Same geometry as a typed band. 1 px outline in the dimension colour, fill `color-mix(in srgb, <dimension colour> 24%, transparent)`, no handles. A lane may hold several. |
| Pan range | A hollow bar on the rail from the leftmost to the rightmost value: 1 px `#aeb4bf` outline, no fill, rail height. Equal values: one hollow marker. Readout `L30 – R15` in the v7 readout style. |
| RMS | Segments unlit; a hollow marker (1 px `#aeb4bf` outline) at the value. Readout prefixed `≈ `. Above 0 dBFS the marker sits at the top of the scale and the readout is in `#f95954`. |
| Peak | Hollow marker and stem (1 px white outline, no fill). Readout prefixed `≥ `. |
| Unset because a descendant is unset | Readout `—`, as on a sound. |
| Empty group | Lanes, pan cell, and gain cell drawn with their rails and rulers and nothing else: no markers, no readouts, no dash. |

### 4.7 Confirmation dialogs

Three, all the same small modal on the band-editor surface, 320 px wide: one line of 12 px
text, an optional second line in `#959da9`, and two buttons right-aligned. `Cancel` has
default focus and Escape cancels. The confirming button uses the destructive text colour
`#f95954`.

| Trigger | Text | Confirm button |
|---|---|---|
| Delete a group with children | `Delete "Drums" and its 4 tracks?` | `Delete` |
| Delete a project | `Delete "Name"?` / `You can restore it from Recently deleted.` | `Delete` |
| Delete forever | `Delete "Name" forever?` / `This can't be undone.` | `Delete forever` |

## 5. Drag indicators

Board 3.

| State | Rendering |
|---|---|
| Dragged rows | 50% opacity, in place. |
| Ghost | Drag-chip tokens (`#30353d`, border `#525966`, radius 3), 11 px white text: the track name, plus `· N tracks` for a group. Offset 12 px right of the pointer. |
| Insert line | 2 px `#75acef`, across the track column only, starting at the target depth's indent. |
| Drop into group | 1 px `#75acef` inset outline on the group's track cell. |
| Illegal target | No indicator; cursor `not-allowed`. |

The indicators live in the track column only. The frequency, pan, and gain cells do not
react to a row drag.

## 6. Project list

Board 6. A single centred column, max-width 760 px, inside the same outer frame as the
workstation, under an app bar that carries only the brand (and the test chip).

- Heading `Projects`, 16 px, 600. Right: `Import…` (common button) and `＋ New project`
  (common button with the Apply fill `#4b5360` and white text; the only emphasised button
  on the screen).
- List: 1 px `#373a40` border, radius 6. Rows: background `#1c1f24`, hover `#23272d`,
  1 px `#2c3037` dividers, padding 11 14. Columns: name (12 px, 600), track count, last
  edited, `⋮`. The most recent project carries an inline `Continue` button.
- Unreadable file: name in `#858c98` regular weight, reason in `#f95954`.
- `SAMPLE` section label in the v7 small-caps metadata style, then the sample row.
- Footer line: 10 px, `#727b89`. When the trash is not empty it ends with a
  `Recently deleted (N)` link in `#75acef`.
- Empty state: dashed 1 px `#424650` box with one line of text and three buttons.

### 6.1 Recently deleted

Not drawn on a board yet. Same column and list styling as the project list. Heading
`Recently deleted`, with a `← Projects` link at the left of the heading row. Row columns:
name (12 px, 600), track count, `Deleted <relative time>`, then `Restore` (common button)
and `Delete forever` (common button, text `#f95954`). Empty state: the dashed box with
`Nothing has been deleted.` and no buttons.

## 7. Empty project

Board 7. App bar, toolbar, and column headers render normally with their rulers. In place
of rows: one full-width block, background `#1c1f24`, centred text `This project has no
tracks.` and the two Add buttons. Footer as normal. The Tracks header reads `No tracks
yet`.

## 8. Popups: one layer, one rule

The band editor, numeric editor, track menu, colour popover, meter popover, and project
menu all render in one overlay layer above the grid, positioned from their anchor's
viewport rectangle: prefer below, flip above, clamp horizontally with a 5 px inset,
reposition on scroll and resize. Only one is open at a time. This replaces v7's per-cell
absolute positioning and its hard-coded offset for the last two rows.

## 9. Deliberate departures from the v7 reference

| # | Departure | Why | Decision |
|---|---|---|---|
| 1 | Brand text | Product name | D-006 |
| 2 | Time zoom, Fit, Track height, Cursor removed | Nothing to control | D-005 |
| 3 | `Save project` replaced by save state and menu | Autosave | D-004 |
| 4 | Tab relabelled | No arrangement view exists | D-005, D-031 |
| 5 | Undo and redo buttons added | New feature | D-007 |
| 6 | Unset level rendering | New state | D-008 |
| 7 | Group rows: indent, chevron, darker cell, derived read-only values | Nesting and aggregation | D-010, D-024 |
| 8 | Sticky header | Long projects | D-018 |
| 9 | Native tooltips on bands removed | They obstruct a small double-click target | — |
| 10 | Tracks header subtitle wording | Counts sounds and groups separately | — |

With the sample project loaded and nothing selected or hovered, the grid region (column
headers and rows) must still match the v7 screenshot, apart from the header subtitle text
and the absence of the Synth chords selection highlight when nothing is selected. That is
the visual-regression baseline in [05-test-plan](05-test-plan.md) §3.
