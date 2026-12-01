# App shell: app bar, toolbar, footer

**Baseline:** v7 spec §3.1, §3.2, §3.5. This file records what each v7 control becomes
(D-005, D-006). Visuals: [03-ui-design](../03-ui-design.md) §2–§3, mockup board 1.

## 1. Disposition of every v7 control

| v7 control | Prototype |
|---|---|
| Brand `MIX / MAP` | Reads `MIX LOOKY`, same style. Links to the project list. |
| `TEMPO · BPM` `120.00 ↕` | Editable (§2). The `↕` glyph is dropped: it implied a drag control that does not exist. |
| `METER` `4/4` | Editable (§2). |
| Tab `▤ Arrangement` | Kept as a single, non-interactive section label reading `Frequency map` (D-031). It is styled as in v7 and has no tab semantics until a second view exists. |
| `Untitled Mix 01` | The project's real name; click to rename. |
| `Save project` | Removed. Replaced by the save state and the project menu ([projects-and-persistence](projects-and-persistence.md) §3–§4). |
| `＋ Add track`, `＋ Add group` | Functional ([tracks-and-groups](tracks-and-groups.md) §2). |
| `Time zoom`, `−`, zoom rail, `＋` | **Removed.** There is no time axis. |
| `Fit` | **Removed** (not in prototype scope). |
| `↕ Track height` | **Removed** (not in prototype scope). |
| `◆ Cursor: 17.1.1 / 00:32.00` | **Removed.** There is no playback position. |
| Footer `Manual entry · No DAW connection` | Kept verbatim. |

Removed controls are not rendered at all. A disabled control that can never be enabled is
noise, and the v7 spec itself warns against simulating time features.

New in the toolbar: Undo and Redo buttons after the Add buttons' separator
([undo-redo](undo-redo.md) §4).

Resulting toolbar, left to right: `＋ Add track`, `＋ Add group`, separator, `↶`, `↷`,
flexible space. The toolbar keeps its 37 px height.

## 2. BPM and meter

Both are project metadata only. They affect nothing else in the prototype; they exist so
the map documents the session, and for the later DAW phase.

| Field | Editing | Validation |
|---|---|---|
| BPM | Click the value: it becomes a text field with the value selected. Enter or blur commits; Escape cancels. `↑`/`↓` step by 1, with Shift by 10, with Alt by 0.01. | 20.00–999.00. Out-of-range input is clamped and announced. Non-numeric input is discarded. Always shown with two decimals. |
| Meter | Click the value: a small popover with a numerator field (1–32) and a denominator select (1, 2, 4, 8, 16, 32), `Apply`, `Cancel`. | Invalid numerator blocks Apply. |

Each commit is one undo step.

## 3. Sticky header

v7 lists a sticky header as a recommendation. The prototype makes the app bar, toolbar, and
column-header row stick to the top of the viewport while rows scroll, because with nesting
a project easily exceeds one screen and the rulers are useless once scrolled away. Row
geometry is unaffected. Horizontal scrolling (below the 940 px minimum) moves headers and
rows together.

## 4. Test-instance indication

When `/api/status` reports `instanceKind: 'test'`:

- A `TEST INSTANCE` chip sits immediately after the brand.
- The document title is prefixed `[TEST] `.

On a production instance neither appears. Because either instance can end up on a port
other than its usual one ([00-overview](../00-overview.md) §7), the chip and the title are
the way to tell them apart; the port is not. Document title format:
`<project name> — Mix Looky`, or `Mix Looky` on the project list.

## 5. Notifications

- **Toasts** (bottom centre, one at a time, newest replaces): delete-with-undo and
  one-line confirmations such as `Exported "Name.png"`. They never carry errors that need
  action.
- **Bars** (full width under the toolbar, persistent until resolved): sample notice, save
  conflict, deleted elsewhere.
- **Dialogs** (modal, focus-trapped): import failure, leave-with-unsaved, PNG export
  options, and the three delete confirmations (group with children, project, delete
  forever). Nothing else is modal.

## 6. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| H01 | Inspect the toolbar and app bar | No Time zoom, Fit, Track height, Cursor, or Save project control exists in the DOM. |
| H02 | Set BPM to `128.5`, `5`, `abc` | `128.50`; clamped to `20.00` with an announcement; unchanged. |
| H03 | Set meter to 7/8 | Shows `7/8`; persisted; one undo step. |
| H04 | Scroll a 40-track project | App bar, toolbar, and column headers stay visible; rulers stay aligned with rows. |
| H05 | Open the test instance and the production instance side by side | Only the test instance shows the chip and the `[TEST]` title prefix. |
| H06 | Click the brand from a project with a pending save | Save is flushed, then the list shows. |
| H07 | Narrow the window below 940 px | Horizontal scroll appears; header and rows scroll together; the fixed column widths hold. |
