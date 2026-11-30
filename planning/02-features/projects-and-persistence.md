# Projects and persistence

New in the prototype. Replaces the v7 `Save project` placeholder and v7 spec §10.1's
storage suggestion. File format and API are in [01-data-model](../01-data-model.md).
Visuals: [03-ui-design](../03-ui-design.md) §3 and §6, mockup boards 1 and 6.

## 1. Two screens

| Screen | URL | Purpose |
|---|---|---|
| Project list | `/` | Create, open, import, duplicate, rename, delete. |
| Recently deleted | `/trash` | Restore a deleted project, or delete it forever (§2.1). |
| Workstation | `/p/<project-id>` | The four-column grid for one project. `/p/sample` is the sample. |

The server answers every non-`/api` path with the UI's `index.html`, so these URLs survive a
reload and can be bookmarked.

On launch the browser opens `/`. If `settings.lastProjectId` names a readable project, the
list shows it first with a `Continue` button; the app does not jump straight into it.

## 2. Project list

Each row: project name, track count, last-modified time (relative, with the absolute time
as accessible text), and a `⋮` menu. Sorted by last modified, newest first. The sample is
pinned at the bottom under a `Sample` heading.

| Action | Behaviour |
|---|---|
| `New project` | Creates an empty project named `Untitled mix`, de-duplicated as `Untitled mix 2`, `3`, …, and opens it. |
| Open (click or Enter on a row) | Opens the workstation. |
| `Import…` | File picker for `.json`. See §7. |
| Rename | Inline. Same rules as a track name. Names need not be unique. |
| Duplicate | New project with a new ID named `<name> copy`; stays on the list. |
| Export JSON | Same as in the workstation (§7). |
| Delete | Asks first (D-015, revised): a modal dialog `Delete "Name"?` with the line `You can restore it from Recently deleted.`, `Cancel` (default focus) and `Delete`. On Delete the file moves to trash and a toast shows `Deleted "Name" · Undo` for 8 seconds. Undo calls the restore endpoint with the `trashId` the delete returned, so the same file comes back with the same ID, revision, and timestamps. After the toast expires, the project is restored from Recently deleted (§2.1). |

Unreadable files appear in the list greyed out with the validation message and only two
actions: `Show file location` (displays the path as selectable text) and `Delete`.

The footer shows `Projects are stored in <dataDir>`, a `Recently deleted (N)` link when the
trash is not empty, and, on a test instance, the `TEST INSTANCE` chip.

Empty state (no projects): a short line, `No projects yet.`, with `New project`,
`Import…`, and `Open the sample` buttons.

### 2.1 Recently deleted

A list in the same layout as the project list, at `/trash`, newest deletion first. Each row:
project name, track count, and when it was deleted.

| Action | Behaviour |
|---|---|
| `Restore` | Puts that exact file back: same ID, revision, and timestamps. The row leaves this list and the project reappears in the project list. |
| `Delete forever` | Asks first: `Delete "Name" forever? This can't be undone.` with `Cancel` (default focus) and `Delete forever`. Erases the file. This is the only action in the app that cannot be undone. |

There is no `Empty trash`, no retention period, and no size limit: nothing leaves the trash
except by these two actions. The empty state reads `Nothing has been deleted.` A `← Projects`
link returns to the list.

## 3. Workstation project controls

The right side of the app bar, replacing v7's static name and `Save project` button:

- **Project name.** Click to rename inline.
- **Save state** (§4).
- **Project menu `▾`:** `Export JSON`, `Export PNG…`, `Duplicate`, `Close project` (returns
  to the list).

The brand at the left of the app bar is also a link to the project list.

## 4. Autosave

There is no Save button (D-004).

- Every committed change to the project document schedules a save 800 ms after the last
  change. A save in flight is never overlapped: a change during a save schedules exactly
  one follow-up save.
- The save state shows one of:

| State | Text | When |
|---|---|---|
| Saved | `Saved` | The file on disk matches the document. |
| Pending | `Saving…` | A change is waiting or a save is in flight. Shown only if it lasts longer than 400 ms, to avoid flicker. |
| Failed | `Not saved — Retry` (in the invalid colour) | The last save failed. `Retry` is a button. |
| Conflict | `Changed elsewhere` | See §5. |
| Deleted | `Deleted elsewhere` (in the invalid colour) | See §5.1. |
| Sample | `Sample — not saved` | See §6. |

- On failure the app retries after 2, 5, and 15 seconds, then waits for `Retry` or the next
  edit. Editing continues to work; nothing is lost while the tab stays open.
- Leaving the workstation (Close, the brand link, browser back) flushes a pending save
  first. If it cannot be saved, a dialog offers `Stay`, `Export JSON`, or `Leave without
  saving`.
- Closing or reloading the tab with unsaved changes triggers the browser's standard
  "leave site?" prompt, and a best-effort save is sent with `keepalive`.
- `Ctrl+S` / `Cmd+S` saves immediately and suppresses the browser's save-page dialog.

Undo history lives in memory only and is lost on reload (see [undo-redo](undo-redo.md)).

## 5. The same project in two places

Two tabs, or later a DAW connector, can write the same file. Every save sends the
`revision` the tab last saw.

- If the server's revision matches, the save succeeds and the tab adopts `revision + 1`.
- If not, the server replies `409` and the tab enters the **Conflict** state. Autosave
  stops. A non-modal bar under the toolbar reads
  `This project was changed in another window.` with two buttons:
  - `Reload theirs` — discard this tab's unsaved changes and load the file. Undo history is
    cleared.
  - `Keep mine` — save this tab's document over the file, using the server's current
    revision.
- There is no merge.

A tab does not poll; it discovers a conflict only when it next saves.

### 5.1 Deleted in another window

Delete carries no revision, so one tab can delete a project another tab has open. The open
tab finds out on its next save, which the server answers with `410 project_deleted` and the
`trashId`. The tab enters the **Deleted** state: autosave stops, the save state reads
`Deleted elsewhere` in the invalid colour, and an attention bar under the toolbar reads
`This project was deleted in another window.` with two buttons:

- `Restore it` — restores the file from trash, then saves this tab's document over it using
  the restored revision. The tab returns to normal with its undo history intact.
- `Close project` — returns to the project list. This tab's unsaved changes are dropped; the
  project stays in Recently deleted as it was when deleted.

If the project has also been deleted forever, `Restore it` is replaced by
`Save as a new project`, which creates a project from this tab's document. Editing keeps
working in the Deleted state; nothing is recreated without the user choosing it.

## 6. Sample project

The v7 fixture, shipped in the bundle ([01-data-model](../01-data-model.md) §4).

- It opens fully editable so a newcomer can try everything.
- Nothing is ever written: the save state reads `Sample — not saved`, and a bar under the
  toolbar reads `You're exploring the sample. Changes aren't kept.` with a
  `Save as my project` button, which creates a real project from the current state (new
  ID, name `Sample mix copy`) and switches to it.
- Reloading `/p/sample` restores the original fixture.
- Undo, redo, export JSON, and export PNG all work on the sample.

## 7. Export and import

### Export JSON

Downloads the current document as `<project name>.mixlooky.json`, pretty-printed with two
spaces. Characters illegal in file names on Windows or macOS are replaced with `_`. The
file is exactly the stored format, so an export is also a backup.

### Import

1. The user picks a file (or drops one onto the project list).
2. The browser parses and validates it with the shared schema, including `validateTree`.
3. **Valid:** the file is sent to the server unchanged as a new project. The server ignores
   the `id`, `revision`, and timestamps in it and assigns fresh ones, so importing never
   overwrites. The project keeps its name and opens.
4. **Invalid:** nothing is created. A dialog shows `This file can't be imported.` and the
   first problem in plain words with its location, for example
   `tracks[3].bands.signal: upper bound must be greater than lower bound`. Files over 5 MB
   are refused before parsing.

Import never modifies an existing project.

## 8. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| S01 | Edit, wait, reload | Every value round-trips, including full-precision Hz, order, nesting, colours, unset levels, collapsed groups. |
| S02 | Export JSON then import it | The new project's document equals the original apart from `id`, `revision`, and timestamps. |
| S03 | Kill the server during a save (test hook) | The project file on disk is either the old or the new version, never partial. |
| S04 | Make the data directory read-only, edit | State shows `Not saved — Retry`; editing still works; restoring write access and pressing Retry saves. |
| S05 | Open one project in two tabs; edit in A, then in B | B shows the conflict bar; `Reload theirs` shows A's edit; in a rerun, `Keep mine` makes the file match B. |
| S06 | Import a file with `lowHz >= highHz` | Refused with the field path; project list unchanged. |
| S07 | Import a file with `schemaVersion: 2` | Refused, naming both versions. |
| S08 | Import a file whose tree breaks contiguity | Refused. |
| S09 | Put a corrupt file in `projects/` and open the list | Listed as unreadable with a reason; the file is untouched; other projects open normally. |
| S10 | Delete a project, confirm, press Undo in the toast | The file is back byte for byte: same ID, revision, and timestamps. |
| S11 | Delete a project and let the toast expire | File is in `trash/`, not erased, and listed under Recently deleted. |
| S12 | Edit the sample, reload | Original fixture is back; nothing was written to the data directory. |
| S13 | `Save as my project` from an edited sample | A real project exists containing the edits. |
| S14 | Type, then immediately click `Close project` | The last change is on disk. |
| S15 | Run production and test instances together; create a project in each | Each project exists only in its own data directory. |
| S16 | Name a project `a/b:c*?` and export | Download succeeds with a sanitised file name; the project name in the file is unchanged. |
| S17 | Click Delete on a project, then `Cancel` | Nothing changes; no request is sent. |
| S18 | Restore a project from Recently deleted | It is back in the project list, byte for byte; the trash entry is gone. |
| S19 | `Delete forever`, confirm | The file is erased from `trash/`; cancelling the dialog erases nothing. |
| S20 | Open a project in tabs A and B; delete it in A; edit in B | B shows the deleted bar; nothing is written to `projects/`. |
| S21 | From S20, press `Restore it` in B | The project is back with B's edit saved; B's undo history still works. |
| S22 | From S20, delete it forever in A, then return to B | B offers `Save as a new project`; using it creates a project with B's document. |
| S23 | Import an exported file without editing it | Accepted; the new project has a new ID and revision 1. |
