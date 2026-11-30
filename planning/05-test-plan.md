# Test plan

## 1. Layers

| Layer | Tool | Covers | Runs |
|---|---|---|---|
| Unit | Vitest | Everything in `shared/`: axis maths, Hz parser, snapping, band move and resize, level constraints with unset values, tree operations and `validateTree`, schema validation, history. | CI and locally |
| Component | Vitest with a DOM | Editors' draft logic, slider gesture discrimination, popup placement maths. | CI and locally |
| Server | Vitest against a real server on a temporary data directory | API contract, atomic write, revision conflict, trash, unreadable files, Host-header rejection, instance identity. | CI and locally |
| End-to-end | Playwright (Chromium; WebKit for the export and layout specs) | The acceptance IDs below, through the real UI and server. | Locally before every PR; results stated in the PR body |
| Visual regression | Playwright screenshots | §3 | Locally, on one named machine |
| Launchers | Scripted smoke check per OS | §4 | Locally on Windows and on macOS |

CI is one inexpensive workflow on pull requests into `develop`: install, typecheck, lint,
unit, component and server tests, build. End-to-end and visual tests stay local, as in
setmaster3, because they need a consistent font environment. Adding the workflow is a
risk-tiered change under the GitHub SOP and takes the AI-review stage.

## 2. Acceptance IDs

Every ID is a row in a feature spec. A prototype release is acceptable when each is
automated or has a recorded manual result.

| Prefix | Source | Count |
|---|---|---|
| L01–L03 | v7 spec §12 (layout) | 3 |
| F01–F13 | v7 spec §12 | 13 |
| F14–F22 | [frequency-occupancy](02-features/frequency-occupancy.md) | 9 |
| P01–P02, G01–G04, N01–N03 | v7 spec §12 | 9 |
| N04–N09, U01–U07 | [soundstage-and-gain-stage](02-features/soundstage-and-gain-stage.md) | 13 |
| T01–T19 | [tracks-and-groups](02-features/tracks-and-groups.md) | 19 |
| S01–S16 | [projects-and-persistence](02-features/projects-and-persistence.md) | 16 |
| Z01–Z09 | [undo-redo](02-features/undo-redo.md) | 9 |
| X01–X09 | [png-export](02-features/png-export.md) | 9 |
| H01–H07 | [app-shell](02-features/app-shell.md) | 7 |
| A01–A07 | [keyboard-and-accessibility](02-features/keyboard-and-accessibility.md) | 7 |
| I01–I06 | §4 below (instances) | 6 |

The v7 IDs `T01`, `S01`, `A01`, and `A02` were single-line placeholders in the v7 spec.
The rows with those IDs in the feature specs replace them.

### Changes to v7 acceptance rows

| v7 ID | Change |
|---|---|
| L01 | Unchanged: the sample renders 8 rows, 48 lanes, 31 bands. |
| L02 | "Match screenshot" applies to the grid region only (§3); the app bar and toolbar differ by design. |
| N02 | Superseded by N04 (stricter: no movement at all). |
| N03 | Superseded by the tables in [soundstage-and-gain-stage](02-features/soundstage-and-gain-stage.md) §3 and [keyboard-and-accessibility](02-features/keyboard-and-accessibility.md) §2. |

## 3. Visual regression

- **Baseline A — v7 fidelity.** Load the sample at a 1440 × 900 viewport with nothing
  selected, hovered, or focused. Screenshot the grid region (column headers and rows).
  Compare with the same region of `reference/mix-map-v7/mix-map-v7-preview.png`, masking
  the Tracks header subtitle and the Synth chords track cell (selected in v7, unselected
  here). Tolerance: at most 0.5% of pixels differing by more than a small colour distance,
  to absorb font rasterisation. This is the check that the rebuild did not drift.
- **Baseline B — own snapshots.** After baseline A passes, the prototype's own screenshots
  of each surface (workstation with a nested fixture, project list, each popup, unset
  states, empty project) become the regression baseline for later changes.
- Screenshots are only comparable on one OS and browser version. Record which machine
  produced the baselines; do not regenerate them elsewhere.

## 4. Instance tests

| ID | Scenario | Pass condition |
|---|---|---|
| I01 | Start production, then test | Both serve; `/api/status` on each reports its own `instanceKind`, port, and data directory. |
| I02 | Start an instance that is already running | No second server; the browser opens. |
| I03 | Occupy port 8237 with an unrelated process, then start | The launcher reports the port is in use by something else and does not stop that process. |
| I04 | Stop test while production runs | Production keeps serving. |
| I05 | Reset the test instance while it is running; and with the test folder replaced by a link to the production folder | Both refused with a clear message; production data untouched. |
| I06 | After starting the test instance, open a new terminal and print the environment | `MIXLOOKY_PORT` and `MIXLOOKY_DATA_DIR` are not set. |

Run on Windows and on macOS. The macOS run has to be done by a person on that machine.

## 5. Manual checks

A short script, run before calling the prototype done, for what automation does not judge:

- Drag feel on bands and sliders at 100 tracks.
- Screen-reader spot check (A04).
- The README's test-instance instructions, followed literally by someone who did not write
  them.
- PNG export opened in an image viewer at 100%: text is sharp, colours match.

## 6. Verifying these documents

For the pull request that adds this folder:

- Every relative link in `planning/**/*.md` resolves.
- `mockups/mix-looky-additions.html` opens from `file://` with no console errors and no
  network requests.
- `reference/mix-map-v7/smoke_test.py` passes from its new location.
