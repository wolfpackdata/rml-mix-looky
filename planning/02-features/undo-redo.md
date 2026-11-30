# Undo and redo

New in the prototype (D-007). The v7 reference has none.

## 1. Model

- History belongs to the open project in the current tab. It is in memory only: reload,
  `Close project`, and `Reload theirs` clear it.
- History stores **document snapshots**, not inverse operations. The project document is a
  small immutable object (structural sharing keeps a snapshot cheap), and snapshotting
  cannot get an inverse wrong.
- A snapshot is the document **without its `view` section**. Applying one replaces
  everything except `view`, so the groups that are collapsed now stay collapsed whatever
  step is undone or redone. A restored group that did not exist a moment ago comes back
  expanded.
- Up to 200 steps. The oldest is dropped beyond that.
- Making a new edit after undoing discards the redo stack.

## 2. What is one step

One user-visible action is one step:

| Action | Steps |
|---|---|
| A completed band drag or resize | 1 |
| Band editor Apply | 1 |
| Band create; band delete | 1 each |
| A completed pan, RMS, or Peak drag | 1 |
| A numeric commit; a click-to-set; clearing to unset | 1 each |
| A run of arrow-key presses on one slider | 1, if each press follows the last within 800 ms on the same control |
| Add, rename, reclassify, recolour, duplicate | 1 each |
| A move (drag, menu, or keyboard) | 1 |
| Delete track; delete group with descendants; ungroup | 1 each |
| Rename project; change BPM; change meter | 1 each |
| A gesture that ends with no change | 0 |

**Not** steps, and not affected by undo: selection, collapse and expand, scroll position,
open editors, and anything on the project list.

## 3. Behaviour

- Undo and redo are disabled while a drag is in flight or an editor is open with a draft.
  If an editor is open, `Ctrl+Z` inside a text field is the field's own text undo.
- After undo or redo, the track that changed is selected and scrolled into view. If the
  step restored deleted rows, the first of them is selected.
- Undo and redo are ordinary document changes as far as autosave is concerned.
- Selection pointing at a track that no longer exists is cleared.

## 4. Controls

| Control | Action |
|---|---|
| Toolbar `↶` and `↷` buttons | Undo, redo. Disabled when their stack is empty. The accessible name includes what will be undone, for example `Undo: move Kick`. |
| `Ctrl+Z` / `Cmd+Z` | Undo |
| `Ctrl+Shift+Z` / `Cmd+Shift+Z`, and `Ctrl+Y` | Redo |

Each step carries a short label (`edit Kick Signal band`, `delete Drums and 4 tracks`) used
for the accessible names and the delete toast.

## 5. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| Z01 | Perform one of every action in §2, then undo each | Document deep-equals the starting document. |
| Z02 | Then redo each | Document deep-equals the state before the undos. |
| Z03 | Undo, then make a new edit | Redo is disabled. |
| Z04 | Hold an arrow key on a slider for a second, then undo once | Value returns to where it was before the first press. |
| Z05 | Press `Ctrl+Z` while typing in the band editor's Hz field | Only the field's text changes; the document does not. |
| Z06 | Collapse a group, then undo | The previous document edit is undone; the group stays collapsed. |
| Z07 | Make 201 edits, undo 200 times | Undo becomes disabled; the first edit remains applied. |
| Z08 | Undo a delete | Restored rows are in their original positions and the first is selected and visible. |
| Z09 | Undo, wait for autosave, reload | The undone state is what loads. |
| Z10 | Edit a band, collapse a group, undo, redo | The group is collapsed after each step; only the band changes. |
