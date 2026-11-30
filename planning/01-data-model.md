# Data model, storage, and API

This document defines the project file, the rules a valid project obeys, where files live,
and the server API. It replaces the "recommended prototype model" in the v7 spec §9.2.

## 1. Entity overview

```mermaid
erDiagram
  PROJECT ||--o{ TRACK : "tracks (display order)"
  TRACK ||--o{ TRACK : "parentId (groups only)"
  TRACK ||--|| BANDS : has
  BANDS ||--o| BAND : "one per dimension, or null"
  PROJECT ||--|| VIEW : "view (collapsed groups)"
  PROJECT {
    int schemaVersion
    string id
    string name
    number bpm
    object meter
    int revision
    string createdAt
    string updatedAt
  }
  TRACK {
    string id
    string kind "sound | group"
    string parentId "nullable"
    string name
    string classification
    string color
    int pan
    number rmsDbfs "nullable"
    number peakDbfs "nullable"
  }
  BAND {
    number lowHz
    number highHz
  }
```

## 2. Project file

One project is one UTF-8 JSON file. TypeScript shape (the zod schema in `shared/` is the
executable version of this):

```ts
type Dimension = 'signal' | 'distortion' | 'saturation' | 'overdrive' | 'reverb' | 'delay';

type Band = { lowHz: number; highHz: number };

type Track = {
  id: string;                         // UUID v4, never changes
  kind: 'sound' | 'group';
  parentId: string | null;            // id of the containing group, or null at the root
  name: string;                       // 1-80 chars after trimming
  classification: string;             // 0-40 chars, free text
  color: string;                      // '#rrggbb', lower case
  bands: Record<Dimension, Band | null>;
  pan: number;                        // integer -50..+50
  rmsDbfs: number | null;             // -48.0..0.0 in 0.1 steps, or null = unset
  peakDbfs: number | null;            // same
  link?: ExternalLink;                // reserved, section 2.5
  provenance?: Provenance;            // reserved, section 2.5
};

type MixProject = {
  schemaVersion: 1;
  id: string;                         // UUID v4
  name: string;                       // 1-80 chars after trimming
  bpm: number;                        // 20.00..999.00, two decimals
  meter: { numerator: number; denominator: number };
  tracks: Track[];                    // display order, section 2.2
  view: { collapsedGroupIds: string[] };
  revision: number;                   // integer >= 1, set by the server
  createdAt: string;                  // ISO 8601 UTC, set by the server
  updatedAt: string;                  // ISO 8601 UTC, set by the server
};
```

### 2.1 Field rules

| Field | Rule |
|---|---|
| `bands[d]` | `null`, or `20 <= lowHz < highHz <= 20000`, both finite. Stored at full precision; never rounded on save. |
| `pan` | Integer in −50…+50. New tracks start at 0. |
| `rmsDbfs`, `peakDbfs` | `null`, or a multiple of 0.1 in −48.0…0.0. If both are set, `rmsDbfs <= peakDbfs`. |
| `color` | Exactly `#` plus six hex digits. Normalised to lower case on write. |
| `meter.numerator` | Integer 1…32. |
| `meter.denominator` | One of 1, 2, 4, 8, 16, 32. |
| `bpm` | Rounded to two decimals on commit. |
| `view.collapsedGroupIds` | IDs of groups currently collapsed. Unknown IDs are dropped on load, not rejected. |

`view` is the one piece of view state kept in the file, so a project reopens the way it was
left. Selection, open editors, scroll position, and undo history are never persisted.

Dimension order is fixed everywhere: signal, distortion, saturation, overdrive, reverb,
delay. Labels and colours for each come from the v7 spec §4.1 and are not stored.

### 2.2 Order and nesting

`tracks` is a flat array in **display order** (top to bottom, pre-order: a group, then
everything inside it, then the next sibling). `parentId` gives the tree. Both are stored, so
a valid file must satisfy all of:

1. Every `id` is unique.
2. A non-null `parentId` names a track that exists, has `kind: 'group'`, and appears
   **earlier** in the array.
3. **Contiguity:** the descendants of a group form one unbroken run immediately after it.
4. **Depth:** a root track is at depth 0; the maximum depth is 2. So the deepest allowed
   shape is group → group → track. `MAX_DEPTH = 2` is one constant in `shared/`.
5. A `sound` never has children.
6. At most 500 tracks.

Rules 2 and 3 together mean the array alone determines the tree and the tree alone
determines the array; the editor's reorder operations (see
[tracks-and-groups](02-features/tracks-and-groups.md) §4) must keep them true, and a pure
function `validateTree(tracks)` checks them on every load, import, and save.

A group is a row in its own right. It has its own six lanes, pan, and levels, exactly like a
sound. What those values *mean* for a group that has children is the aggregation question
(OQ-1); the file format is the same under every candidate answer, because aggregates are
derived and never stored.

### 2.3 Unset levels

`rmsDbfs: null` and `peakDbfs: null` mean "not measured". New tracks and groups start with
both null. This differs from the v7 spec, which defaulted new rows to −48 (D-008). Each of
the two can be set or unset independently.

### 2.4 Derived, never stored

Pixel and percent positions, formatted numbers, octave labels, pan colour, LED colours, row
ordinals, track and group counts, depth, whether a group has children, and any aggregate.

### 2.5 Reserved for DAW integration

Optional, absent in everything the prototype creates. The prototype's schema **accepts and
round-trips** them unchanged and gives them no UI.

```ts
type ExternalLink = { source: string; externalId: string; label?: string };

type ValueKey = Dimension | 'pan' | 'rmsDbfs' | 'peakDbfs';
type Provenance = Partial<Record<ValueKey, { origin: 'manual' | 'imported'; at: string }>>;
```

An absent `provenance` entry means "manual". Phase 2 may tighten these shapes with a schema
version bump; phase 1 only promises not to discard them.

### 2.6 Versioning and unknown fields

- `schemaVersion` is checked first. A file with a higher version than the app understands is
  refused with a message naming both versions; it is never opened lossy.
- Unknown top-level or per-track fields are **rejected** on import in the prototype (strict
  schema), with the path of the first offending field in the error. Strictness is cheap now
  and catches typos in hand-edited files; it can be relaxed deliberately later.
- Migrations, when version 2 exists, are pure functions `migrate_1_to_2(file)` in `shared/`,
  run on load, with the original file left untouched until the next successful save.

## 3. Data directory layout

```text
<data dir>/
  projects/
    <project-id>.json
  trash/
    <project-id>.<timestamp>.json     deleted projects
  settings.json                       app-level settings (last opened project id)
  instance.json                       pid, port, token of the running server
  logs/
    server-<port>.log
```

- File names use the project `id`, not the project name, so renaming never moves a file.
- **Atomic write:** write `<id>.json.tmp` in the same folder, flush, then rename over the
  target.
- **Delete** moves the file to `trash/` with a timestamp. The prototype has no UI to restore
  from trash; a user can move the file back by hand. The trash is never emptied
  automatically.
- A file in `projects/` that fails validation is **left in place** and listed in the project
  list as unreadable, with the validation message. It is never deleted or overwritten.

## 4. Sample project

The eight-track fixture from the v7 spec §9.1 ships **inside the app bundle**, not in the
data directory. It is a constant in `shared/`, with fixed IDs, all eight rows at the root
with `kind: 'sound'` and no nesting, so the v7 acceptance test L01 (8 rows, 48 lanes, 31
bands) holds unchanged. How it behaves when opened is in
[projects-and-persistence](02-features/projects-and-persistence.md) §6.

## 5. Server API

JSON over HTTP on the loopback port. All bodies are `application/json`. Errors are
`{ "error": { "code": string, "message": string, "path"?: string } }`.

| Method and path | Purpose | Notes |
|---|---|---|
| `GET /api/status` | Instance identity | `{ app: 'mix-looky', version, instanceKind, port, token, dataDir }` |
| `GET /api/projects` | List projects | Array of `{ id, name, trackCount, updatedAt, readable, problem? }`, newest first. |
| `POST /api/projects` | Create | Body: a project without `revision`, `createdAt`, `updatedAt`, or `{ name }` for an empty one. A body `id` that already exists gets a fresh ID (this is how import and duplicate work). Returns the stored project. |
| `GET /api/projects/:id` | Read | 404 if absent, 422 with the validation problem if unreadable. |
| `PUT /api/projects/:id` | Save | Body includes the `revision` the client last saw. If it matches the file, the server stores the project with `revision + 1` and returns it. If not, `409` with code `revision_conflict` and the current revision. |
| `DELETE /api/projects/:id` | Move to trash | 204. |
| `GET /api/settings` / `PUT /api/settings` | App settings | `{ lastProjectId: string \| null }` |

There is no export or import endpoint: export is a client-side download of the project
JSON, and import is a client-side file read, validated in the browser, then `POST`ed.

`dataDir` in `/api/status` is shown in the project list footer so the user can find their
files; it is the only place a filesystem path reaches the UI.
