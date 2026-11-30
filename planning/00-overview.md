# Mix Looky — overview

**Status:** spec for the first prototype. No application code exists yet.
**Audience:** whoever builds the prototype (human or agent) and whoever reviews it.

## 1. What this folder is

| Path | Contents |
|---|---|
| `00-overview.md` | This file: product, scope, phases, stack, architecture, how it runs. |
| [`01-data-model.md`](01-data-model.md) | Project file format, validation rules, nesting model, storage layout, API. |
| [`02-features/`](02-features/) | One spec per feature, each ending in acceptance criteria. |
| [`03-ui-design.md`](03-ui-design.md) | Every visual change from the v7 reference and every new surface. |
| [`04-open-questions.md`](04-open-questions.md) | Product decisions still owed. Group aggregation is the main one. |
| [`05-test-plan.md`](05-test-plan.md) | Test layers, the v7 acceptance IDs carried forward, and new ones. |
| [`06-decisions.md`](06-decisions.md) | Numbered decision log (D-###). |
| [`mockups/`](mockups/) | Static HTML mockups for surfaces the v7 reference did not design. |
| [`reference/mix-map-v7/`](reference/mix-map-v7/) | The original handoff package, unmodified. |

### Precedence when documents disagree

1. Feature specs in `02-features/`
2. `03-ui-design.md` and `01-data-model.md`
3. `reference/mix-map-v7/DESIGN_SPEC.md` (called "the v7 spec" below) and its HTML
4. The mockups in `mockups/` (illustrative; the specs win over a mockup detail)

The v7 spec remains the normative source for everything these documents do not restate:
layout geometry, the colour palette, axis mathematics, snap and drag rules, and both editors.
These documents record only **what changes** and **what is new**. A builder reads the v7 spec
first.

## 2. Product

Mix Looky is a manual visual mix-planning and documentation tool for recording and mix
engineers. Each row is a sound or a group of sounds. Every row shares three rulers:

- **Frequency occupancy** — six lanes per row (Signal, Dist, Sat, Ovd, Reverb, Delay), each
  holding at most one band on a logarithmic 20 Hz – 20 kHz axis.
- **Soundstage** — pan from −50 to +50.
- **Gain stage** — RMS and Peak in dBFS from −48 to 0.

Values are metadata the engineer types or drags in. The app does not play, analyse, or
process audio, and the horizontal axis is frequency, never time.

The v7 package brands the app "MIX / MAP". The product name is **Mix Looky** (D-006); the
app bar reads `MIX LOOKY`.

## 3. Scope of the first prototype

| Area | In the prototype | Spec |
|---|---|---|
| Four-column grid, rulers, palette | Yes, pixel-faithful to v7 | v7 spec §3–§7 |
| Frequency bands: create, move, resize, edit, delete | Yes, hardened | [frequency-occupancy](02-features/frequency-occupancy.md) |
| Pan, RMS, Peak: drag and numeric entry | Yes, hardened | [soundstage-and-gain-stage](02-features/soundstage-and-gain-stage.md) |
| Unset state for RMS and Peak | Yes (new) | same |
| Track and group create, rename, colour, reorder, delete | Yes (new) | [tracks-and-groups](02-features/tracks-and-groups.md) |
| Nested groups with collapse | Yes (new) | same |
| Group aggregation | Designed as a slot; behaviour is open (OQ-1) | same |
| Project list, autosave, JSON export and import, sample project | Yes (new) | [projects-and-persistence](02-features/projects-and-persistence.md) |
| Undo and redo | Yes (new) | [undo-redo](02-features/undo-redo.md) |
| PNG export of the map | Yes (new) | [png-export](02-features/png-export.md) |
| BPM and meter as editable metadata | Yes | [app-shell](02-features/app-shell.md) |
| Keyboard access to the core workflow | Yes | [keyboard-and-accessibility](02-features/keyboard-and-accessibility.md) |
| Production and test instances side by side | Yes | §7 below |
| Time zoom, Cursor readout | Removed (D-005) | [app-shell](02-features/app-shell.md) |
| Track height presets, Fit, larger-density mode | No | — |
| More than one band per lane | No | — |
| DAW integration | No; planned for phase 2–3, seam specified | §8 below |
| Audio playback, analysis, metering | No | — |
| Installers, code signing, auto-update | No | — |
| Touch layout | No | — |

## 4. Phases

| Phase | Goal |
|---|---|
| **1 — Prototype** (this spec) | The complete manual workflow, running locally and offline from a checkout of this repo on Windows and macOS. |
| **2–3 — DAW integration** | Tracks and values can come from a DAW session. Which DAW, which direction, and how live are open (OQ-3). |
| Later | Packaging for other engineers, Snapshot view, multi-band lanes. None is designed here. |

## 5. Stack

Decision D-001. The setmaster3 survey that informed it is summarised in D-001's rationale.

| Layer | Choice | Notes |
|---|---|---|
| UI | React, TypeScript, Vite | Same family as setmaster3. |
| UI state | zustand | One project store, one view store. |
| Schema and validation | zod, in a package shared by UI and server | One definition of a valid project. |
| Local server | Node (LTS) with Fastify | Serves the built UI and a small JSON API. Binds to `127.0.0.1` only. |
| Persistence | One JSON file per project in the data directory | No database. |
| Unit tests | Vitest | Pure maths, parsing, validation, reducers, aggregation. |
| End-to-end tests | Playwright (Chromium) | Boots its own server on a temporary data directory. |
| PNG export | `html-to-image`, bundled | See [png-export](02-features/png-export.md) for the fallback. |

Exact versions are pinned when the code is scaffolded: the current stable release of each,
recorded in the lockfile. No runtime dependency may load anything from the network; fonts
are the system stack the v7 spec names, so there are no font files.

**Why not setmaster3's Python backend.** setmaster3 needs pandas; Mix Looky computes nothing
on the server. A Python backend would bring setmaster3's whole list of bundling problems
(relocatable interpreters, `.pyc` path leaks, macOS signature breakage) for no benefit. One
Node toolchain builds the UI and runs the server.

**Why a server at all.** Project files on disk in an overridable directory are what make
the test instance, backups, and later DAW integration straightforward. Browser storage alone
would tie data to a browser profile and an origin.

## 6. Architecture

```mermaid
flowchart LR
  subgraph Browser["Browser tab (127.0.0.1:PORT)"]
    UI["React UI<br/>grid, editors, project list"]
    PS["Project store<br/>(document + undo history)"]
    VS["View store<br/>(selection, open editor, drag)"]
    UI <--> PS
    UI <--> VS
  end
  subgraph Shared["shared package"]
    SC["zod schema"]
    MA["axis maths, parsing,<br/>snapping, aggregation"]
  end
  subgraph Server["Node local server"]
    API["/api/* JSON"]
    ST["Static files (web/dist)"]
    FS["Project repository<br/>atomic writes, revisions"]
    SEAM["Integration seam<br/>(phase 2-3, not built)"]
    API --> FS
    SEAM -.-> FS
  end
  DD[("Data directory<br/>projects/*.json")]
  PS -- "autosave PUT" --> API
  UI -- "GET" --> ST
  FS --> DD
  SC --- PS
  SC --- FS
  MA --- UI
```

Rules that follow from the diagram:

- The **project store** holds the one canonical copy of the open project. Components never
  keep their own copy of a value.
- All pixel positions, colours, labels, ordinals, and aggregates are **derived** by pure
  functions in the shared package. Nothing derived is persisted.
- The server validates every project it reads or writes with the same schema the UI uses.
- The server is the only thing that touches the data directory.

### Repository layout (to be created at scaffold time)

```text
shared/      schema, maths, parsing, aggregation — no DOM, no Node APIs
web/         React UI (Vite)
server/      Fastify server
e2e/         Playwright specs
launchers/   start, stop, test-instance, reset scripts for Windows and macOS
planning/    these documents
```

An npm workspace at the repo root ties `shared`, `web`, and `server` together.

## 7. Running it: production and test instances

Decision D-002. All mutable state lives under one data directory.

| Setting | Default | Per-process override |
|---|---|---|
| Data directory | Windows: `%APPDATA%\MixLooky` · macOS: `~/Library/Application Support/MixLooky` | `MIXLOOKY_DATA_DIR` |
| Port | `8237` | `MIXLOOKY_PORT` |
| Bind address | `127.0.0.1` (not configurable in the prototype) | — |

The overrides double as the seam for automated tests: Playwright starts a server with a
temporary data directory and a free port.

### Launchers

| Launcher | Windows | macOS | Behaviour |
|---|---|---|---|
| Start | `Mix Looky.cmd` | `Mix Looky.command` | Builds if `web/dist` or `server/dist` is missing or stale, starts the server, opens the default browser at the instance URL. If this instance is already running, only opens the browser. |
| Stop | `Stop Mix Looky.cmd` | `Stop Mix Looky.command` | Stops the production instance. |
| Start test instance | `Mix Looky (test instance).cmd` | `Mix Looky (test instance).command` | Sets `MIXLOOKY_PORT=8240` and `MIXLOOKY_DATA_DIR` to the sibling folder `MixLooky-test` **for that process only**, then runs the normal start logic. |
| Stop test instance | `Stop test instance.cmd` | `Stop test instance.command` | Stops the test instance only. |
| Reset test instance | `Reset test instance.cmd` | `Reset test instance.command` | Deletes the test data directory so the next start is factory-fresh. |

Requirements:

- Launchers never set environment variables globally (no `setx`, no shell profile edits).
- Windows launchers are `.cmd` files that call PowerShell scripts. No VBScript: it is being
  removed from Windows 11.
- Both instances can run at the same time. "Already running" is decided per instance, by
  identity, never by port alone: on start the server writes `instance.json` in its data
  directory (pid, port, random token), and `GET /api/status` returns that token. A launcher
  treats an instance as running only if the token in the file matches the token the port
  returns. Stop uses the same check before ending a process.
- **Reset is fenced.** The reset script takes no path argument. It computes the test path
  itself, and refuses to run unless the folder's name is exactly `MixLooky-test`, the folder
  is not a symlink or junction, and the test instance is stopped. It cannot be pointed at
  the production directory.
- The server refuses to start if its data directory is not writable, and says so.
- Server output goes to `logs/server-<port>.log` in the data directory.

### Telling the instances apart

setmaster3's two instances look identical and rely on the user checking the port. Mix Looky
improves on that: `GET /api/status` reports `instanceKind` (`production` or `test`), and a
test instance shows a `TEST INSTANCE` chip in the app bar and prefixes the browser tab title
with `[TEST]`. See [03-ui-design](03-ui-design.md) §2.

### README content the prototype must ship

Written for an end user, covering:

- What the test instance is, and that real projects are untouched by it.
- How to start, stop, and reset it.
- Cautions: check for the `TEST INSTANCE` chip (or the port in the address bar) before
  deleting or importing anything; import, delete, and reset act on whichever instance is in
  the current tab.

## 8. DAW integration seam (phase 2–3, not built)

The prototype is manual-only, and its footer still reads `Manual entry · No DAW connection`.
To avoid a rewrite later, phase 1 commits to these and nothing more:

1. **The server owns integration.** A future connector lives in `server/` (or a sibling
   process it supervises) and writes through the same project repository as the API. The UI
   never talks to a DAW.
2. **The schema reserves two optional fields**, ignored by the prototype's UI but preserved
   on load and save (see [01-data-model](01-data-model.md) §2.5): a per-track `link` naming
   an external track, and a per-value `provenance` map recording whether a value was typed
   or imported.
3. **Stable track IDs.** Every track has an ID that never changes on rename or reorder, so
   an external track can be mapped to it.
4. **External change handling.** The save path already detects that a project changed on
   disk underneath an open tab (revision check, [projects-and-persistence](02-features/projects-and-persistence.md)
   §5). A connector writing to a project reuses that path.

Which DAW, whether data flows one way or both, and whether it is a one-off import or a live
link are open (OQ-3). Nothing in phase 1 should assume an answer.

## 9. Non-functional requirements

- **Offline.** No network requests other than to its own `127.0.0.1` origin, at any time.
- **Local only.** The server binds to loopback and rejects requests whose `Host` header is
  not `127.0.0.1:<port>` or `localhost:<port>`. No CORS headers are sent.
- **Browsers.** Current Chrome and Edge on Windows; current Chrome and Safari on macOS.
  Firefox should work but is not a release gate for the prototype.
- **Size.** Smooth dragging with 100 tracks. No virtualisation is required at that size; if
  it proves necessary it must not change row geometry.
- **Data safety.** A crash or power loss during a save never leaves a truncated project
  file (atomic write). Deleting a project moves it to a trash folder rather than erasing it.
- **Untrusted text.** Track names, classifications, project names, and imported files are
  rendered as text, never as HTML.
