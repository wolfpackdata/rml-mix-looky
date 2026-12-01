# MIX / MAP — Version 7

## Design and implementation specification

**Status:** Approved direction for handoff (Version 7 is the current design baseline; final product acceptance has not yet occurred).  
**Audience:** Product/design, frontend, data-model, and QA implementation agents.  
**Target:** Desktop-first standalone browser application for recording and mixing engineers.  
**Deliverable scope:** Implement the current frequency-centric workstation, not a DAW or a time-based arrangement editor.  
**Source of truth:** This specification plus the accompanying `mix-map-v7.html` and `mix-map-v7-preview.png`. The HTML is the executable visual reference; the screenshot shows its unmodified initial state at a 1440 px desktop viewport.

> **Agent instruction:** Read this document and open the HTML before implementation. Reproduce the reference first. Do not redesign, reinterpret the colors, invent an analysis engine, add an arrangement timeline, or change other columns while improving a single feature. Separate baseline requirements from implementation recommendations and unresolved product decisions. Where a recommendation differs from the reference, make the difference explicit in the implementation notes and obtain approval for material visual or behavioral changes.

## 1. Product intent and boundaries

MIX / MAP is a manual visual mix-planning and documentation workstation. It provides an immediately comparable view of the relationships between instrument tracks and sound groups during stereo mixdown or tracking, primarily mixdown. It should feel familiar to an engineer who uses a professional DAW, but it is not a DAW itself.

The initial product answers three main questions:

1. **Processing distribution:** In which frequency range does distortion, saturation, overdrive, reverb, or delay occupy space for each sound?
2. **Frequency occupancy:** Which frequencies and musical octaves are occupied by the signal itself? Where do instruments and processing ranges overlap across the mix?
3. **Soundstage and gain staging:** Where is each sound panned, and what are its recorded/estimated RMS and peak levels?

The current version intentionally displays frequency horizontally, not time horizontally. A row represents a sound or manually defined group of sounds. Every row shares a frequency ruler, a pan ruler, and a gain ruler. These dimensions must align across rows so the engineer can visually compare tracks without calculations or navigation. A value is manually recorded metadata; editing it does not process, control, play, or change audio. There is no waveform, spectrogram, automatic frequency analysis, metering stream, DAW integration, or audio playback in this phase.

The UI is a compact, dark, utilitarian workstation. It uses consistent, categorical dimension colors and does not use decorative gradients except the meaningful pan gradient. Preserve restrained typography and thin dividers. The visual hierarchy should place frequency bands first, instrument names second, and metering readouts and controls next. There is no footer legend in this version.

### 1.1 Scope matrix

| Capability | Version 7 reference | First prototype direction |
|---|---|---|
| Four-column frequency-centric grid | Implemented | Required; preserve layout |
| Frequency band create/move/resize/edit/delete | Implemented | Required; harden behavior and accessibility |
| Per-track pan adjustment and numeric entry | Implemented | Required |
| Per-track RMS and Peak adjustment and numeric entry | Implemented | Required |
| Track/group identity, order, custom color | Sample rows shown | Required manual management (see §10) |
| Add track / Add group, track menu | Visual placeholders | Implement track management without redesign |
| Save project | Visual placeholder | Implement local project persistence; exact storage/format proposal in §10 |
| Track height / Fit | Visual placeholders | Implement useful display controls if included in prototype scope |
| BPM, meter, time zoom, cursor | Visual placeholders retained | BPM and meter metadata may be editable; time controls have no defined operation without a time axis |
| Arrangement tab | Current visible tab | Maintain exact label pending naming decision; no timeline |
| Snapshot view | Not shown or implemented | Out of scope; do not introduce it |
| Multi-band editing per dimension | Not supported | One contiguous band per dimension per track |
| DAW integration, audio analysis, processing | Not supported | Explicitly out of scope |

### 1.2 Terminology

- **Track:** A manually identified instrument/sound or group, not an audio channel controlled by the app.
- **Signal:** The overall occupied frequency range of that sound. Display label is `Signal` (not SRC or Source).
- **Band:** A horizontal, contiguous interval defined by two positive frequency bounds in Hz. A missing band is inactive/empty. Its length represents a logarithmic frequency span, not gain, intensity, amount of processing, duration, or playback.
- **Octave boundary:** The frequency of C at each successive octave, using the reference's C1–C10 convention. A one-octave band spans a frequency ratio of 2:1.
- **Soundstage:** Pan only in the current column. Do not put Peak or RMS here.
- **Gain Stage:** RMS and Peak together on a shared dBFS axis. These are metadata, not live measurements or gain knobs. A higher value is closer to 0 dBFS.

## 2. File package and run instructions

| File | Purpose |
|---|---|
| `mix-map-v7.html` | Standalone interactive HTML reference, inline CSS and JavaScript. No external dependencies, CDN, assets, build, framework, account, or API. |
| `DESIGN_SPEC.md` | This implementation specification. |
| `mix-map-v7-preview.png` | Actual screenshot rendered from the exported HTML, not a generated design approximation. |
| `smoke_test.py` | Optional reproducible browser smoke tests for the reference; requires Python Playwright and Chromium. |

Open the HTML file in a desktop browser. If local file URLs are blocked by browser policy, serve its directory locally using `python -m http.server 8000` and open `http://localhost:8000/mix-map-v7.html`. The app does not need an internet connection. Reloading restores the initial sample data. The reference was exported from Version 7 of the conversation; only the standalone HTML wrapper/body margin and equivalent source formatting were introduced during export. It is a design reference, not production-quality component architecture.

Optional smoke tests:

```sh
python -m pip install playwright
python -m playwright install chromium
python smoke_test.py
# Optional: use a system Chromium executable via CHROMIUM_PATH.
```

The screenshot is a 1440 px-wide capture of the app; browser chrome is intentionally excluded. A narrow window scrolls horizontally to maintain the minimum layout width.

## 3. Layout and geometry (normative reference)

All dimensions below are CSS pixels unless stated otherwise. Use `box-sizing: border-box` globally. The outer browser page has zero margin and the same background as the app. There is no centered maximum-width content container or card dashboard. The reference fills the width of the window.

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ MIX / MAP | TEMPO · BPM | METER | Arrangement        Untitled Mix 01 Save │ 47
├────────────────────────────────────────────────────────────────────────────┤
│ + Add track  + Add group | Time zoom − — + Fit | Track height      Cursor │ 37
├──────────────┬─────────────────────────────────────┬───────────┬───────────┤
│ TRACKS       │ FREQUENCY OCCUPANCY / Hz · Octave   │ SOUNDSTAGE│ GAIN STAGE│ 70
│              │           C1 C2 ... C10            │ -50...+50 │ -48...0   │
├──────────────┼─────────────────────────────────────┼───────────┼───────────┤
│ 01 Kick      │ Signal    ━━━━━━━                   │   C / 0   │ RMS  PEAK │
│    DRUMS     │ Dist         ━━━━                   │ ───▮───── │ ▰▰▰▰▰···· │ 82
│              │ Sat / Ovd / Reverb / Delay          │           │ ─────▏─── │
├──────────────┼─────────────────────────────────────┼───────────┼───────────┤
│ ...          │ ...                                 │ ...       │ ...       │
├──────────────┴─────────────────────────────────────┴───────────┴───────────┤
│                                      Manual entry · No DAW connection   │
└────────────────────────────────────────────────────────────────────────────┘
```

| Region | Width | Height | Behavior |
|---|---:|---:|---|
| App wrapper | 100% | Content-driven | `1px solid #373a40`, radius 9, overflow hidden |
| Inner workstation | Minimum 940 | Content-driven | Horizontal overflow on outer scrolling region |
| Top app bar | Full | 47 | Flex, centered vertically; padding 0 13; gap 17 |
| Tools bar | Full | 37 | Flex, centered vertically; padding 0 12; gap 12 |
| Column headers | Full | 70 | Same grid template as rows; bottom border |
| Track column | 155 | 82 per track | Fixed width |
| Frequency Occupancy | All remaining width | 82 per track | `minmax(0, 1fr)`; expands rather than shrinking adjacent fixed columns |
| Soundstage | 180 | 82 per track | Fixed width |
| Gain Stage | 180 | 82 per track | Fixed width; immediately right of Soundstage |
| Footer | Full | Content-driven (~34) | Padding 11 13, right-aligned status only |
| Bottom strip | Full | 4 | Background `#141619` |

Canonical grid: `grid-template-columns: 155px minmax(0, 1fr) 180px 180px`. The fixed widths sum to 515 px, leaving approximately 923 px at a 1440 px outer viewport (after outer border), or 425 px at the minimum inner width. Header and data rows use the identical grid definition. All rows are separated by a single 1 px horizontal line, no row gaps. The app grows vertically with the number of tracks; there is no nested vertical scroller or sticky header in the reference. For a long track list, sticky headers are an implementation recommendation, not part of the current design. Avoid changing the viewport layout at desktop widths.

### 3.1 Top application bar

Read left to right, preserve these literal strings and initial values:

- `MIX / MAP` — 13 px, bold 700, 3 px letter-spacing, `#dfe2e9`. Separator after brand.
- `TEMPO · BPM` — small 9 px uppercase, 1 px letter-spacing, `#8d929d`. Value `120.00` and small `↕` glyph (`#858d99`, 10 px). Value uses 15 px semibold and tabular numerals.
- `METER` — same metadata style. Value `4/4`.
- Separator.
- Active tab: `▤  Arrangement` — 11 px, weight 600, background `#373c46`, radius 4, padding 7 14, text `#f1f2f5`.
- Flexible spacer; `Untitled Mix 01` text in `#959da9`; `Save project` control.

Top bar background `#202329`, bottom border `#373a40`. Separator dimensions 1 × 24, fill `#41444a`. Common button appearance: `#292d34` fill, `1px solid #424650`, radius 4, padding 5 9, `#c5c9d2` text, no wrapping. The reference uses static spans for these placeholder controls; replace with real semantic controls when implemented.

### 3.2 Tools bar

The visible order is `＋ Add track`, `＋ Add group`, separator, `Time zoom`, `−`, small zoom rail, `＋`, `Fit`, separator, `↕ Track height`, flexible spacer, `◆ Cursor: 17.1.1 / 00:32.00`. Background `#1b1e23`, bottom border `#373a40`. Use common button appearance. Time zoom label `#aab1bc`; mock zoom rail 64 × 3, `#535a66`, 8 px round thumb `#bdc5d2` at left 34/top −2. Cursor text `#d7dcae` and no wrap. Preserve as reference placeholders; never simulate a playback cursor or reintroduce an arrangement grid just to support these controls. See §10 for the prototype recommendation.

### 3.3 Column headers

Background `#202329`; column header cell padding 9 10; right divider `#3e4149`; header bottom line `#474b53`. Heading style 10 px, 600 weight, 1.1 px tracking, `#d0d4dc`; subtitle style 9 px, `#858b97`, top margin 5.

| Header | Secondary content |
|---|---|
| `TRACKS` | `8 sounds / groups`; `Name · color · order` (track count must become dynamic when track CRUD exists) |
| `FREQUENCY OCCUPANCY` | Inline ` / Hz · Octave` in 9 px, normal weight and tracking, `#949baa`; C octave labels over rounded frequency labels |
| `SOUNDSTAGE` | `PAN / Stereo position`; pan labels at every 10 units |
| `GAIN STAGE` | `RMS · Peak / dBFS`; gain labels every 6 dB |

No timeline, seconds ruler, bar ruler, waveform, or spectrogram appears in the grid. The term Arrangement remains a top navigation label only.

### 3.4 Track cells

Background `#21242a`; selected example Synth chords uses `#2a2e35` only in the track cell, not the entire row. Padding 10 8 10 14; gap 9. Divider on right `#424650`. Track color is a 4 px wide vertical strip at the extreme left, full cell height. Row number is two digits, 10 px tabular numerals, `#747a85`. Track name is 12 px, 600 weight, `#e9ebf0`; classification is 9 px uppercase, `#858c98`, 5 px margin above. Overflow menu `⋮` is 13 px, `#828a96`, pushed right via auto margin. Do not color the frequency bands with the track accent color; the two color systems are independent. Group rows have the same geometry and controls as sound rows. No mute, solo, record, or monitoring buttons in Version 7.

### 3.5 Footer

Background `#1e2126`. Text 10 px, `#969eab`, right-aligned. Exact text: `Manual entry · No DAW connection`. **Do not render a legend, swatch bar, inactive-band legend, or extra dimension labels in the footer.**

## 4. Design system

Use the reference system font stack: `-apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif`. Base 11 px. No custom font files, remote fonts, or decorative display faces. Numeric readouts and row numbers use tabular numerals. Dark theme is fixed in this design; do not automatically switch with OS appearance. Flat compact controls, restrained 1–5 px corner radii, and minimal shadows except floating editors and meter thumbs. All colors are sRGB hex.

### 4.1 Semantic dimension palette — exact, non-negotiable

| Lane index | Case-sensitive label | Full meaning | Hex | RGB |
|---:|---|---|---|---|
| 0 | Signal | Signal | `#FFFFFF` | 255, 255, 255 |
| 1 | Dist | Distortion | `#B815CD` | 184, 21, 205 |
| 2 | Sat | Saturation | `#F95954` | 249, 89, 84 |
| 3 | Ovd | Overdrive | `#E4F06E` | 228, 240, 110 |
| 4 | Reverb | Reverb | `#75ACEF` | 117, 172, 239 |
| 5 | Delay | Delay | `#4D0F89` | 77, 15, 137 |

Order is identical for every track. These exact colors apply to band fills across the entire product, independent of instrument. Do not use an intensity heatmap, turn bands into gradients, mix the colors together, or use a different palette for the same categories. The darker delay color is deliberately retained; use outline/focus states to improve visibility rather than recoloring. The hover brightness is a transient UI state only. Lane labels convey meaning without reliance on color.

### 4.2 Core chrome tokens

| Token / usage | Color |
|---|---|
| App/page background | `#141619` |
| Top bar, header, PAN and Gain Stage cell | `#202329` |
| Toolbar | `#1b1e23` |
| Track cell | `#21242a` |
| Selected track cell | `#2a2e35` |
| Frequency cell | `#1c1f24` |
| Footer | `#1e2126` |
| Main text | `#d5d8df` |
| Strong header | `#d0d4dc` |
| Track name | `#e9ebf0` |
| Lane label | `#939ba8` |
| Ruler label / subordinate Hz | `#aeb4bf` / `#727b89` |
| Outer border / bar separator | `#373a40` |
| Row separator | `#363a41` |
| Header divider / bottom line | `#3e4149` / `#474b53` |
| Track / frequency cell divider | `#424650` / `#464a52` |
| Frequency horizontal grid | `#252930` |
| Frequency, pan and gain vertical grid | `#363b45` |
| Emphasized PAN center line | `#696e77` |
| Default control surface / border | `#292d34` / `#424650` |
| PAN hard left / center / hard right | `#701017` / `#FFFFFF` / `#10612C` |
| Meter green / yellow / red | `#6bb16c` / `#d4bc4f` / `#d64d48` |
| Peak marker | `#FFFFFF` |
| Frequency editor surface / border | `#282c33` / `#555d69` |
| Frequency input surface / border | `#191c21` / `#535b68` |
| Focus border | `#75acef` |
| Invalid preview / destructive hover | `#f95954` |

### 4.3 Typography and spacing reference

| Role | Font size | Weight/other |
|---|---:|---|
| Brand | 13 | 700, 3 px tracking |
| Large BPM/meter value | 15 | 600, tabular numbers |
| Main column labels | 10 | 600, 1.1 px tracking |
| Track name | 12 | 600 |
| Track classification, subtitle | 9 | Normal |
| Lane name | 8 | Normal, 11 px line height |
| Frequency scale | 8 | Normal |
| Pan scale | 7 (labels), 8 (L/C/R) | Normal |
| Gain scale | 8 | Normal |
| Pan readout | 11 | Tabular |
| Gain readout | 10 (value), 8 (RMS/PEAK) | Tabular |
| Footer | 10 | Normal |
| Band editor title / labels / input | 11 / 9 / 12 | Title 600, input normal |

These small sizes reflect the desktop density of the reference, not general accessibility targets. Keep the compact default but support browser zoom and consider a larger/accessible density mode instead of sacrificing legibility. Exact CSS class definitions for all minor values (including shadows, state opacities and padding) are supplied in the HTML; use those as a companion to these tokens, not a framework's default component theme.

## 5. Frequency Occupancy — visual rendering and mathematics

### 5.1 Row internals

- Cell background `#1c1f24`; padding top/bottom 6, left/right 8; right divider `#464a52`. Grid: 35 px label gutter, then remaining width plot. The gutter was intentionally widened to fit `Reverb` and `Delay`.
- Labels right-aligned, 8 px, `#939ba8`, 11 px line-height, right padding 6, no wrap. Labels remain visible even when a lane is empty.
- Six lanes each 11 px tall, single 1 px bottom line `#252930`. No vertical gap. Empty lanes have no filled bar. Each lane supports one band or null.
- The vertical octave guides run through all six lanes of each track. Guides are 1 px, `#363b45`, noninteractive. At a given width, all octave guide x-coordinates align for every row.
- A band is a positioned rectangular horizontal bar, 7 px tall, top offset 2, radius 2, minimum rendered width 2 px, solid dimension color, no text inside. The bar depicts the inclusive frequency interval conceptually; it is not a signal strength or amplitude bar.
- Hover/selected: brightness 1.15, 1 px white outline with alpha `#ffffff65`, 1 px offset. Dragging: cursor `grabbing`, outline `#ffffff90`. Empty lane hover background `#ffffff06`, cursor crosshair; body of band cursor grab. Edge handle cursor `ew-resize`.
- Left and right edge hit zones are 6 px wide, extend 2 px vertically beyond the band, and show 2 px white line with .75 opacity on hover. They may overlap in very narrow bands; see QA hardening notes.
- Drag feedback is a temporary floating chip above the lane (top −20, 9 px white text, `#30353d`, `#525966` border, padding 3 5, radius 3, shadow). It shows the actual lower and upper frequency in Hz as the pointer moves. It disappears when the gesture ends.
- Header ruler position: left 43, right 8, bottom 7, height 26. Two centered text lines: octave label above display Hz, 3 px margin between. Match plot width and offset; compensate for any 1 px border discrepancies in production.

### 5.2 Axis and octave definitions

Frequency axis domain is 20 Hz to 20,000 Hz, inclusive for numeric bounds. It is logarithmic, with an increasing frequency to the right. One octave has constant display width independent of frequency. The following equations use CSS percent coordinates, not pixels:

```js
const fMin = 20;
const fMax = 20000;
const pos = f => 100 * Math.log(f / fMin) / Math.log(fMax / fMin);
const inv = p => fMin * Math.pow(fMax / fMin, p / 100);
const oct = Array.from({length: 10}, (_, i) => 32.7031956626 * 2 ** i);
const octavePercentWidth = 100 * Math.log(2) / Math.log(1000);
```

A band starting at `low` ends at `high`: `left = pos(low)%`, `width = (pos(high) - pos(low))%`. For an actual plot width `W`, x = `W × pos(f)/100`. 20 Hz maps to 0%, 20 kHz to 100%; a doubled frequency advances ~10.0343% of the plot width. Store the frequency values themselves, not x-coordinates or label strings. Recalculate positions whenever the viewport changes.

The reference uses C1 at 32.7031956626 Hz, doubling ten times across the displayed boundary set (nine intervals). It does not define C0 or C11 snapping. Use the exact numeric constants from the HTML, not the rounded ruler labels.

| Musical boundary | Approximate actual Hz | Reference ruler label |
|---|---:|---|
| C1 | 32.7032 | 33 |
| C2 | 65.4064 | 65 |
| C3 | 130.8128 | 131 |
| C4 | 261.6256 | 262 |
| C5 | 523.2511 | 523 |
| C6 | 1,046.5023 | 1.0k |
| C7 | 2,093.0045 | 2.1k |
| C8 | 4,186.0090 | 4.2k |
| C9 | 8,372.0181 | 8.4k |
| C10 | 16,744.0362 | 16.7k |

Ruler display: below 1 kHz round to whole Hz; at or above 1 kHz, use `(f / 1000).toFixed(1) + 'k'`. In the editor and drag tooltips, use up to two fractional Hz digits, comma separators (en-US). The exact Hz are more important than visual label rounding. Note that the rounded header label `1.0k` does NOT equal the exact C6 frequency. Typing `1k` is exactly 1,000 Hz.

### 5.3 Core state and interaction contract

A single lane is either empty (`null`) or contains `[lowHz, highHz]` with both values finite, `20 <= low < high <= 20000`. This supports six independent ranges per track. Existing initial fixture bands are deliberately not forced onto octave boundaries. Manual numeric input preserves precise off-grid values. Dragging snaps to the C grid.

| Gesture | Behavior |
|---|---|
| Hover filled band | Native title shows full dimension name, current frequency interval, and double-click hint; highlight band and edge handles |
| Double-click empty lane | Create one contiguous octave band at the clicked position, clamped to valid C1–C10 intervals |
| Double-click occupied band | Open the frequency editor for that track + dimension |
| Double-click empty area in occupied lane | No new band (one-band policy) |
| Drag band body horizontally | Move both bounds by a whole number of octaves while keeping the snapped octave span; no vertical movement or lane transfer |
| Drag left endpoint | Snap low bound to nearest C boundary; high bound unchanged |
| Drag right endpoint | Snap high bound to nearest C boundary; low bound unchanged |
| Pointer up | Commit final values, remove drag feedback |
| Pointer cancellation | Restore pre-drag bounds, remove feedback |
| Enter on focused band | Open the editor |
| Delete control in editor | Remove band, keep lane label and grid intact |

**Create algorithm:** Convert the pointer x into a clamped percentage within the lane; inverse-map to frequency. Compute `k = clamp(floor(log2(f / C1)), 0, 8)`. Set band to `[oct[k], oct[k + 1]]`. A click below C1 creates C1–C2, a click at or above C10 creates C9–C10. Creation is immediate and does not automatically open the editor.

**Drag algorithm:** On primary pointerdown, capture pointer and initial low/high/x, distinguish body/left/right handle. Ignore movement less than 3 px (prevents accidental movement on ordinary/double click). After movement threshold, close open band editor, set dragging style, and update feedback. Let `delta = (currentX - initialX) / plotWidth * 100`. Nearest octave index is `clamp(round(log2(f / C1)), 0, 9)`. Resize uses `inv(pos(originalBound) + delta)` then nearest octave. If candidate crosses the untouched bound, choose the nearest valid boundary strictly inside the ordering constraint (or retain original if none exists). Body movement computes `a = clamp(nearest(originalLow), 0, 8)`, `z = clamp(nearest(originalHigh), a+1, 9)`, `span = z-a`; `start = clamp(a + round(delta / octavePercentWidth), 0, 9-span)`. Commit `[oct[start], oct[start+span]]`. Thus body dragging an off-grid band may first quantize its width; it preserves its *snapped octave span*, not necessarily its original exact ratio. No band can cross the snap range. Pointer capture maintains drag when moving beyond lane edges. Never modify another lane or track.

**Precision override:** The 20 Hz–20 kHz numeric domain is larger than the C1–C10 graphical snapping domain. The user can enter 20 Hz or 20 kHz manually even though they are not snap points. Only the moved edge snaps on resizing; the untouched edge remains exact. This is intentional; do not silently coerce all existing bands to C values on render or save.

### 5.4 Frequency editor

A compact, floating local editor appears on double-click. It is not a full screen/modal workflow. The band remains visible/selected underneath. Only one frequency editor is open at a time. Its position is anchored approximately to the band and clamped horizontally to the cell; for last two rows the reference opens above the row. Production must make this placement robust to viewport scroll and popup height (see §11).

Editor width 260 px, z-index 30, padding 10, radius 5, background `#282c33`, border `#555d69`, shadow `0 5px 20px #0009`. Title row uses gap 6 and bottom margin 10. From left to right: 9 × 9 dimension swatch (radius 2), track name in semibold 11, slash + short lane name in 9 normal muted text, flex spacer, small trash icon. Trash is a 13 × 14 line icon, default `#9da6b5`, red `#f95954` on hover, no filled background. Title and accessible name identify deletion as deleting this specific frequency band (not track or effect elsewhere). The reference deletes immediately on click; a confirmation modal is not part of the baseline. Undo is a recommended prototype addition.

Below title, two equally sized segmented buttons: `Frequency (Hz)` and `Octave (C)`. Background inactive `#22252b`, text `#9ca5b2`; active `#424957`, white text. 1 px `#4c535f` borders, outer radius 3, padding 5, 10 px font. Default mode is Hz on every open. The two modes represent the same underlying band, not two independent configurations.

**Hz mode:** Two columns, equal widths, 8 px gap. Labels `Lower bound`, `Upper bound` at 9 px `#a5adba`. Fields top margin 5, padding 7 6, background `#191c21`, border `#535b68`, radius 3, text `#e9ecf2`, 12 px. Focus border `#75acef`. Inputs are text (not HTML numeric inputs) to accept shorthand. Show actual values to at most six decimal places when prefilled. Placeholders `e.g. 250`, `e.g. 1k`. Auto-focus and select the lower bound on open. Accepted examples:

| Input | Parsed Hz |
|---|---:|
| `250` | 250 |
| `440 Hz` | 440 |
| `1k` / `1K` / `1 kHz` | 1000 |
| `1.25k` | 1250 |
| `2.5kHz` | 2500 |
| `8,000` / `8000` | 8000 |

Parser trims, lowercases, strips commas, matches an unsigned decimal with optional suffix `khz`, `k`, or `hz`. Multiplication by 1000 for k/khz only. Reject blank, nonnumeric, negative, zero, infinities, scientific notation (not supported by current parser), values outside 20–20,000 Hz, and non-increasing ranges. The original regex permits a leading decimal point, but bounds validation will reject sub-20 Hz inputs. In prototype, consider stricter comma-format validation; current implementation simply strips commas.

**Octave mode:** Labels `Lower octave`, `Upper octave`. Native dropdowns with options `C1 · 32.7`, etc. from C1 through C10, frequencies formatted to at most two decimal places. Select values are octave indices; store actual mapped Hz. When entering octave mode from arbitrary Hz, display nearest valid lower/upper C boundaries with at least one octave between. Reference switches modes by preserving a valid draft and drawing the new representation; switching from Hz to octave approximates off-grid values. Applying in octave mode commits the snapped values. If user switches back to Hz, draft may now reflect snapped values; see §11 recommendation to prevent unintended loss of exact Hz if toggling only for inspection.

**Preview:** Beneath fields, 9 px `#969fad`, top padding 7, minimum height 22. For valid input show `55 – 1,250 Hz  ·  4.51 oct` (actual octave span formula `log2(high / low)`, two decimals; example 55–1250 is approximately 4.51 oct). For invalid input display exactly `Enter ascending bounds between 20 Hz and 20 kHz.` in `#f95954`. No mutation while editing or previewing. Apply is blocked until valid. Do not reorder invalid bounds silently.

**Actions:** Bottom right `Cancel` then `Apply`, gap 6, top margin 5. 10 px, padding 5 9, radius 3, border `#4c535f`, default background `#353a43`, apply `#4b5360`, text `#e0e3e8`. Hover `#424853`. Enter applies; Escape cancels. Clicking outside closes/discards the draft. Deletion immediately commits null and closes. Apply updates only the active track/dimension, closes popup, and re-renders that lane. Cancel/discard preserves prior band. Keyboard focus return and explicit error semantics are hardening requirements (§11).

## 6. Soundstage — pan-only column

### 6.1 Scale and data

The signed pan coordinate ranges from -50 (hard L) to 0 (center) to +50 (hard R), in integer units. `panPosition(p) = p + 50` percent. This is an application-specific scale, not degrees or percent gain. No stereo width control in Version 7. A pan position is not enough to describe stereo image width; do not imply otherwise.

Fixed 180 px column, background `#202329`, 13 px left/right padding, right divider `#3e4149`. Header ruler left/right 13, bottom 6, height 21. 11 equally spaced positions from −50 to +50 at 10-unit increments; label positive numbers with a leading `+`. Label `L` under −50, `C` under 0, and `R` under +50 in 8 px muted text with 3 px top margin. Full-height per-row background gridlines align with these positions. Center line is `#696e77`; others `#363b45`.

### 6.2 Row rendering

- Centered 11 px numeric readout, top 13; display `C / 0`, `L / -18`, `R / +22` etc. Text remains light, not color-coded. Cursor text on readout to communicate editing.
- Horizontal neutral rail top 39, height 7, `#292d34`, `1px solid #434751`, radius 2. Its span is the full usable width inside the padded column.
- Center-out filled segment spans from 0 to current pan value only; the rest of the rail stays neutral. At center the fill width is zero; thumb is white. No permanently colored full-width gradient rail.
- Thumb 10 × 16, centered vertically/horizontally at value position, radius 2, `1px solid rgba(255,255,255,.55)`, shadow `0 1px 4px #101114`.
- Interactive slider hit area top 30, height 25, full width, transparent native range in reference, 1 unit step. Use visible focus indicator and maintain exact geometric mapping in production.

Pan fill and thumb use continuous piecewise RGB interpolation. Endpoint colors were chosen as reference design tokens, not audio industry conventions:

```js
function panColor(p) {
  const endpoint = p < 0 ? [112, 16, 23] : [16, 97, 44];
  const t = Math.abs(p) / 50;
  return endpoint.map(c => Math.round(255 + (c - 255) * t));
}
// fill left = min(50, p+50)%; width = abs(p)%
// leftward fill: linear-gradient(to left, white, panColor(p))
// rightward fill: linear-gradient(to right, white, panColor(p))
```

| PAN | Actual interpolated RGB/hex |
|---:|---|
| −50 | 112,16,23 / `#701017` |
| −25 | 184,136,139 / `#B8888B` |
| 0 | 255,255,255 / `#FFFFFF` |
| +25 | 136,176,150 / `#88B096` |
| +50 | 16,97,44 / `#10612C` |

Use the equation as normative rather than hand-entered midpoint hexes. The `+50` endpoint is intended as symmetrical hard right. Pan numeric input and drag interactions are defined in §8.

## 7. Gain Stage — Dorrough-inspired manual meter

### 7.1 Design intent and scope

Preserve the accepted meter design: a segmented horizontal RMS bar plus an independent white Peak position marker on the same dB scale. It borrows the visual vocabulary of Dorrough loudness metering, without reproducing a hardware meter or claiming standardized metering calibration. Both are editable controls, unlike normal read-only metering. Distance from RMS to Peak is a visual indication of crest factor for compatible measurements. Do not add crest factor as a visible extra metric, replace with a vertical meter, merge PAN and Gain Stage, animate fake audio, or add loudness/LUFS, clipping counters, or playback behavior.

### 7.2 Domain and scale

Both RMS and Peak are signed numeric dBFS in the inclusive range −48.0 to 0.0, precision 0.1 dB. Use a linear screen mapping **in dB**, not in amplitude:

```js
const gainPos = value => 100 * (value + 48) / 48;
const gainTicks = [-48, -42, -36, -30, -24, -18, -12, -6, 0];
```

Always maintain `-48 <= rms <= peak <= 0`. Peak and RMS must be interpreted as comparable readings from the same signal/measurement reference. This convention avoids pretending to account for different RMS calibration standards or measurement windows. Do not change the underlying value when only the other handle is edited; instead constrain the active handle. No live RMS window or true-peak definition is implemented. The editor records manually supplied dBFS values only.

Fixed 180 px column, background `#202329`, 13 px left/right padding. Header ruler left/right 13, bottom 6, height 21. Nine labels, 8 px `#aeb4bf`; background gridlines on the same positions. Same x-scale for both meter indicators.

### 7.3 Row internals and visual states

| Element | Reference rendering |
|---|---|
| Readouts | Top 12, left/right aligned flex; RMS left, PEAK right; `RMS -15.4` and `PEAK -6.2` example. Label 8 px `#969da9` with 3 px margin; value 10 px `#d5d8df`; background `#202329`, padding 2 3. One decimal always. |
| RMS rail | Top 35, height 12, full usable width, background `#17191d`, radius 2. |
| Segments | 24 equally sized LEDs separated by 2 px gaps, radius 1. Each represents a 2 dB visual interval; each segment color determined by starting dB (−48 + 2i). |
| Unlit LEDs | Same segment color at opacity .14. |
| Lit LEDs | Opacity 1; overlay of same 24-segment geometry clipped from right at `100 - gainPos(rms)` percent, allowing partial final segment. |
| RMS handle | 5 px wide × 12 high, left at `gainPos(rms)%`, centered horizontally, radius 1, `0 0 3px #111` shadow; actual fill `ledColor(rms)`. |
| Peak rail | Top 55, height 4, background `#363b45`, radius 2. |
| Peak marker | White 5 × 13, centered on rail and value, radius 1, shadow `0 0 4px #ffffff40`; 2 × 10 white stem extends upward from marker, indicating x-position relative to RMS. |
| RMS interactive region | Top 30, height 20, full usable width, invisible range input. |
| Peak interactive region | Top 48, height 20, full usable width, invisible range input. |

LED colors are determined by dB location, not by RMS globally:

```js
function ledColor(v) {
  return v >= -4 ? '#d64d48' : v >= -12 ? '#d4bc4f' : '#6bb16c';
}
```

- Green: −48 inclusive to below −12 dBFS.
- Yellow: −12 inclusive to below −4 dBFS.
- Red: −4 inclusive to 0 dBFS.

These are visual meter zones, **not universal target levels or official Dorrough thresholds**. Peak marker always stays white regardless of level. At −48, no lit fill (the RMS handle still marks its value); at 0, all segments lit. Equal RMS and Peak values are permitted; the two indicators remain identifiable via separate rails and readouts. The reference has 24 segments rather than a one-segment-per-dB display. Retain this geometry unless a higher-resolution option is deliberately specified.

## 8. Shared PAN/RMS/Peak interaction and numeric editor

All three parameters can be dragged independently along their rails, adjusted via click and arrow keys, or entered numerically by double-clicking the corresponding slider **or** numeric readout. Reference uses native `<input type="range">` beneath a custom rendered rail/marker. Each slider has an accessible name containing the track name and parameter.

| Parameter | Domain | Precision | Effective limits |
|---|---|---|---|
| PAN | −50 to +50 | 1 | Always full domain |
| RMS | −48 to 0 | 0.1 | Maximum = current Peak |
| Peak | −48 to 0 | 0.1 | Minimum = current RMS |

Visual updates are immediate during slider input; the readout, marker, and fill must remain synchronized. Use shared state, not three independent copies of a value. `update()` in the reference rounds to nearest increment then clamps to applicable bounds. It never moves the other handle. Out-of-range numeric values are clamped; invalid/blank input does not change the current value. Production should communicate clamping rather than making it mysterious, without adding intrusive dialogs.

Double-click opens a small inline floating editor over the same control row. Editor: z-index 8, top 8, centered horizontally via translateX(−50%), flex gap 4, background `#2a2e35`, padding 4, `1px solid #6d7686`, radius 3, shadow `0 2px 6px #111`. From left to right: uppercase parameter label (8 px `#aeb4bf`), numeric input 65 px wide (padding 4, background `#141619`, border `#666f7c`, radius 2, text `#f5f5f5`, 11 px), apply checkmark button (`✓`, background `#3c424c`, border `#555e6c`, radius 2, padding 3, white text). Use number input with appropriate step/min/max. Focus and select the value when opened. Enter or checkmark commits; Escape discards; blur commits a valid nonempty value. Enter while the slider is focused also opens the numeric editor. Single click/drag on another control should not leave the old editor obscuring the UI.

**Important prototype hardening:** A native range may change its value during the two constituent clicks before the `dblclick` event. The exported reference retains that native behavior; the numeric readout can be double-clicked without moving the value. Implement reliable double-click-vs-drag semantics for the first prototype: double-click should open the editor with the original value (or the intentionally adjusted value if a genuine drag completed); cancelling should leave the pre-edit value unchanged. Avoid a long single-click delay on slider dragging. Use pointer gesture discrimination or capture/restore the pre-double-click state. At the 180 px width the two gain hit areas overlap slightly (RMS 30–50, Peak 48–68); ensure they are distinct and predictable, particularly around the Peak stem. Production should have precise visual/hit alignment including at minimum and maximum, not inherit native range's browser-dependent thumb offset.

## 9. Data contract and example project

### 9.1 Canonical fixture

The executable reference stores the following eight rows. Preserve order, accents, names, group labels, and values as the initial demo/project fixture. These are illustrative, manually entered values, not measured audio. A dash means `null` rather than zero or full-spectrum.

| # | Track | Classification | Accent | PAN | RMS dBFS | Peak dBFS |
|---:|---|---|---|---:|---:|---:|
| 01 | Kick | DRUMS | `#ca7770` | 0 | -15.4 | -6.2 |
| 02 | Bass | LOW END | `#bc9a63` | 0 | -17.2 | -9.3 |
| 03 | Snare / Clap | DRUM GROUP | `#b9a76c` | -4 | -22.8 | -10.1 |
| 04 | Hi-hats | DRUM GROUP | `#80ad91` | +22 | -28.5 | -16.8 |
| 05 | Synth chords | HARMONY | `#729abf` | -18 | -20.1 | -12.0 |
| 06 | Lead synth | MELODY | `#ac8cc6` | +8 | -19.6 | -9.8 |
| 07 | Vocal chops | VOCALS | `#c27c9b` | -12 | -21.3 | -11.2 |
| 08 | Atmosphere | TEXTURE / FX | `#6aa8ae` | 0 | -32.1 | -20.5 |

| Track | Signal (Hz) | Dist (Hz) | Sat (Hz) | Ovd (Hz) | Reverb (Hz) | Delay (Hz) |
|---|---|---|---|---|---|---|
| Kick | 38–220 | 110–350 | 50–160 | — | 120–450 | — |
| Bass | 40–950 | — | 80–450 | 230–1100 | — | — |
| Snare / Clap | 170–10500 | 800–3400 | 350–2700 | — | 550–8100 | — |
| Hi-hats | 3200–17000 | — | 4500–10000 | — | 5500–14500 | — |
| Synth chords | 140–6800 | — | 250–1600 | 450–2500 | 380–8400 | 600–5800 |
| Lead synth | 260–12000 | 1000–5500 | 500–2400 | — | 600–11000 | 800–7400 |
| Vocal chops | 180–14500 | — | 500–4000 | — | 400–9600 | 900–6800 |
| Atmosphere | 300–15500 | — | — | — | 320–17000 | 600–12000 |

Initial display selects Synth chords (track cell background only). 8 tracks × 6 lanes = 48 lanes; 31 occupied and 17 empty. The reference uses `tracks[i].b[j]` in lane order; array index is sufficient for static fixture only. Production must use stable track identifiers.

### 9.2 Recommended prototype model (not an existing persistence format)

The source HTML is vanilla JS with an in-memory array. The production architecture is not prescribed by the user. A typed normalized representation prevents accidental state duplication and keeps future integrations possible. Example TypeScript:

```ts
type Dimension = 'signal' | 'distortion' | 'saturation' | 'overdrive' | 'reverb' | 'delay';
type Band = { lowHz: number; highHz: number };
type Track = {
  id: string;                  // stable UUID or equivalent
  kind: 'sound' | 'group';     // explicit manual grouping identity
  name: string;
  classification: string;     // free editable label
  color: string;              // #RRGGBB track accent, independent of dimensions
  bands: Record<Dimension, Band | null>;
  pan: number;                // integer, -50 ... +50
  rmsDbfs: number;            // -48 ... 0; <= peakDbfs
  peakDbfs: number;           // -48 ... 0
};
type MixProject = {
  schemaVersion: 1;
  id: string;
  name: string;
  bpm: number;                // metadata, 120.00 initial
  meter: { numerator: number; denominator: number };
  tracks: Track[];            // array order = displayed track order
};
```

Derived state: all pixel positions, octave tick labels, pan color, LED colors/fills, row ordinal and track count, preview text and validity. Do not persist derived pixels, formatted numbers, or DOM state. Store `null` for absent bands; do not use [0,0] or fake zero dB to represent an empty frequency range. Persist frequencies at full useful precision; format only when presenting them. Distinguish project data from transient view state (`selectedTrackId`, currently active editor, draft bounds, drag gesture, scroll position, track height). A group is an independently editable summary row; no automatic child-band aggregation, nesting, or routing assumptions are required in this phase.

Use pure functions for math, parsing, validation, formatting and snapping, independently unit-testable. Use stable IDs instead of mutable array indices to route edits. Maintain one canonical project state per open project; changes update only the intended track/property. Use semantic accessible DOM with CSS layout/positions or SVG where needed; preserve the exact default reference visual rather than rebuilding it with a library's visual defaults. No technology stack beyond browser delivery is required by the user.

### 9.3 Suggested component boundaries

- `AppShell`, `ProjectToolbar`, `TrackGrid`, `ColumnHeaders`, `FooterStatus`
- `TrackRow`, `TrackIdentity`, `TrackMenu`
- `FrequencyRuler`, `FrequencyPlot`, `FrequencyLane`, `FrequencyBand`, `BandEditor`
- `PanRuler`, `PanControl`, `GainRuler`, `GainMeter`, `NumericValueEditor`
- Shared tokens, axis math, validation, gesture utilities and project store

Render rulers using the same geometry as associated plots; avoid separate independently calculated offsets. Use stable IDs for keyboard focus and popup anchoring. Keep frequency bands as ordinary stateful controls rather than drawing all content in a raster canvas. Any architectural refactor should preserve the rendered design, behavior and numeric fixture.

## 10. First-prototype functionality beyond the mockup

This section is explicitly **recommended implementation scope**, not behavior already present in Version 7. The original product intent requires tracks to be manually added/removed/customized. The visible toolbar and track menu are placeholders in the reference. Implement these without adding visual clutter or changing the four-column default.

### 10.1 Track/project management

- `Add track` creates an editable sound row; `Add group` creates an editable group row with the same six lanes and meters. Use the current controls and existing small menu conventions. No automatic audio-derived fields. Suggested defaults: editable `New track`/`New group`, empty classification, user-editable subdued accent, six null bands, pan 0, RMS and Peak −48. The −48 default is the lower display limit and must not be interpreted as a measured level. Consider an unset state in a future product decision if distinguishing unmeasured levels becomes important.
- Track menu supports rename, change classification/color, move up/down or reorder, and remove. Row numbering updates dynamically. Deleting a track deletes its associated band/pan/gain metadata, not other rows. Confirm destructive track deletion or make it undoable. Do not require DAW track import. A duplicate-track command and drag reorder are useful, but not necessary for minimum prototype.
- Track accent editor should allow arbitrary hex sRGB colors. Never change fixed dimension colors when track accent changes.
- Preserve demo fixture as a sample project rather than overwriting actual user data. Provide explicit new/open/save behavior when persistence is introduced; project names editable, track count dynamic.
- Suggested `Save project` behavior: serialize a versioned JSON model, store locally in browser storage, and provide an explicit JSON export/import path to prevent relying solely on browser storage. Validate schema and ranges on load; reject corrupt input with a meaningful error. No external storage/backend required. User did not specify persistence mechanics or extension; choose and record the decision. Handle storage disabled/quota errors and unsaved edits visibly. Do not imply successful save on failure. File import/export should operate on project data, not the HTML reference itself.

### 10.2 View controls and deferred UI

- `Track height`: compact 82 px default; if implemented, provide a larger density option keeping all lane/plot/grid/header alignment and semantic colors intact. Exact additional sizes are not specified. Avoid shrinking controls below current compact hit sizes.
- `Fit`: if implemented, fit the current desktop workstation to available width while preserving the fixed side columns and minimum readable frequency area. No change to frequency domain just because width changes.
- BPM and meter can become manually editable metadata while preserving appearance. They do not affect frequency, pan, or gain mapping. Validate sensible positive BPM and musical meter if exposed.
- `Time zoom` and cursor currently have no time axis to control. Do not implement misleading functionality. Recommended production treatment: retain them as clearly disabled placeholders until the user decides whether to remove or repurpose them. The exact reference keeps them visible and nonfunctional. Do not create a new time series view under this instruction.
- Snapshot view is a future concept only. No new tabs, timeline, arrangement regions, transport, plugins, or audio engine are in the current scope.

## 11. UX hardening, accessibility and edge cases

Reference behavior is a minimum proof of concept, not a finished accessibility or cross-browser implementation. Do not silently hide known edge cases from the next agent. These recommendations should be addressed in the first usable prototype while keeping its default visual baseline recognizable.

### 11.1 Interaction reliability

1. Frequency editor anchoring: fit/clamp against actual popup dimensions and visible scroll viewport; prefer opening below, flip above if insufficient space. Ensure popup remains within app and can overlay adjacent rows (avoid clipping). Test all rows, narrow horizontal scrolling, browser zoom, resized window. Reference uses a hard-coded −154 px offset for bottom rows and a fixed 260 px width.
2. Handle hit targets: preserve 7 px visible bands but provide as much non-overlapping hit space as lane geometry allows. Short bands can have overlapping 6 px edge handles; choose a reliable center/body target and clear resize behavior, or rely on the numeric editor for extremely narrow bands. Never accidentally move another lane.
3. Octave mode toggle: avoid silently committing approximations merely from toggling the display. The reference draft is transformed on mode switch; a more robust implementation can keep independent draft representation and require an explicit octave Apply to quantize. Communicate any change in preview. Retain exact frequency state when canceling.
4. Pan/gain native input and dblclick behavior: see §8. Also guard keyboard Enter and Escape; focus returns to originating control. Separate the two gain hit zones and ensure custom markers align with actual pointer positions.
5. One active editing context: closing a popup should neither lose previously committed values nor silently apply invalid drafts. Decide whether opening a different editor cancels band draft or prompts only for meaningful edits; baseline band outside click discards, numeric outside click commits valid input. Preserve this distinction unless an explicitly documented UX change is approved.
6. Undo/redo: strongly recommended for frequency deletion, band drags and track removal. Treat one drag gesture or one numeric Apply as one history transaction. No undo implementation in the reference. Avoid accidental deletes on double-click or nested event bubbling.
7. Do not let click-through or scroll cause unintended edits. Use pointer capture and release/cancel; handle lost capture, escape from gesture, track deletion during edit, and unmount cleanup. No vertical transfer between lanes.
8. Prevent injection when using editable names/classifications/imported files: render text via framework escape or `textContent`. The reference's template strings are safe only for its fixed trusted fixture; do not directly insert arbitrary user text into `innerHTML`.

### 11.2 Accessible desktop controls

- Give actual semantic buttons/inputs to interactive controls; visible placeholders are not functionality. Provide keyboard navigation for track list and editable ranges. Frequency band already has focusable role button and Enter support in reference, but empty lane creation and graphical resize lack keyboard equivalents. Provide focusable empty lane with Enter/Space to create a one-octave band at a documented default or open the editor. Expose numeric entry and delete for all bands via keyboard without dragging.
- Use programmatic names such as `Kick — Signal frequency band, 38 to 220 Hz`, `Kick — pan`, `Kick — RMS dBFS`, `Kick — Peak dBFS`. Associate validation feedback with fields; set aria-invalid and sensible announcements. Announce range units and current values; do not rely on color alone. Popup has accessible label, predictable tab order, focus entry/return, Escape cancel. Avoid trapping focus in a non-modal popup unless appropriate.
- Retain visible focus states. The compact reference font sizes and thin bars are not in themselves an accessibility guarantee. Provide zoom support, a larger density mode if feasible, enlarged hit targets or keyboard alternatives, and readable labels on small-scale rulers. Maintain dark color scheme and semantic dimension fills; add focus/hover outlines where necessary (Delay color contrast is limited).
- Provide numeric values alongside all color indicators. Maintain consistent sign formatting and one-decimal dB readouts. Support mouse and trackpad first; pointer input architecture should not unnecessarily exclude pen. Touch layout is not specified and should not dictate the desktop design.
- No external fonts, libraries or images should be mandatory for basic rendering. Icons may be small inline SVG; preserve visual role and text alternatives.

### 11.3 Validation, data and rendering edge cases

| Case | Expected behavior |
|---|---|
| Empty frequency lane | Remains visible; double click creates one octave; cannot create second band when occupied |
| Creation near ends | First or last valid octave interval; never outside C1–C10 snap set |
| Low equal to or higher than high | Invalid; block Apply, keep prior band |
| Numeric 20 / 20000 | Valid manual bounds; visually fill axis endpoints |
| Input `1k`, `1.25k`, `1 KHz` | Parse exactly to 1000/1250/1000 Hz |
| Negative, blank, NaN, invalid suffix | Reject numeric band Apply; do not mutate |
| Off-grid numeric band dragged | Quantize according to body/edge rules; not silently before interaction |
| Dragging across boundary or zero width | Clamp to valid ordering and available octave set; never swap endpoints or lose the band |
| Pointer cancel | Restore pre-drag values |
| PAN beyond bounds | Clamp at −50/+50, integer |
| RMS above Peak, Peak below RMS | Clamp active value to counterpart; no auto-change of other value |
| RMS/Peak same value | Both shown, separate handles/readouts |
| Native range precision | 0.1 dB values displayed with trailing decimal; exact state consistent within expected numeric tolerance |
| Empty/new project | Grid/header preserved, useful empty state and Add track visible; no phantom fixture rows |
| Many tracks | Vertical scroll remains usable; identical grid alignment; header accessibility |
| Long track name/classification | Prevent overlap with adjacent columns; recommended ellipsis + accessible full text; do not expand fixed column by default |
| Window below 940 px | Horizontal scrolling, fixed 155/180/180 side widths, no clipped inaccessible essential controls |
| Invalid imported project | Report validation issue; preserve existing project until successful load |

## 12. Acceptance tests and QA

The following checklist is written for implementation agents. Tests marked **verified reference** passed on the exported HTML in Chromium using Playwright with a 1440 × 900 viewport. Other tests are acceptance requirements or recommended hardening, not claims of completed testing. Include automated model/unit and end-to-end interaction tests in the prototype repository; verify screenshot comparisons in a consistent browser/OS font environment.

| ID | Acceptance scenario | Pass condition | Reference status |
|---|---|---|---|
| L01 | Initial render | Four aligned columns in correct order, 8 tracks, 48 lanes, 31 bands | Verified reference |
| L02 | Style fidelity | Match screenshot/default CSS; exact palette, fonts, compact geometry; no timeline or legend | Screenshot inspected |
| L03 | Resize from 1440 to 940 and below | Side widths constant, central plot flexible, horizontal overflow below min, rulers align | Prototype QA |
| F01 | Double-click Kick Signal | Editor opens with correct track/dimension, lower/upper Hz, trash | Verified reference |
| F02 | Apply `55` and `1.25k` | Stored [55,1250]; only selected band repositions | Verified reference |
| F03 | Octave editor choose C2/C4 | High/low ratio 4; exact C frequencies | Verified reference |
| F04 | Drag snapped band one octave right | Both bounds double; span remains same | Verified reference |
| F05 | Drag right edge one octave right | High doubles, low unchanged | Verified reference |
| F06 | Double-click empty Kick Ovd | One band with high/low = 2; snap to click interval | Verified reference |
| F07 | Trash newly created band | Lane becomes null; rest of project unchanged | Verified reference |
| F08 | Invalid bounds/reversed range | Inline error; no update until valid; cancel restores prior | Prototype QA |
| F09 | Drag endpoints across each other and outside plot | No invalid data; clamp correctly | Prototype QA |
| F10 | Create at left/right extremes | C1–C2 or C9–C10 | Prototype QA |
| F11 | Pointer cancel | Restores original band | Prototype QA |
| F12 | Toggle editor modes, cancel | No persistent edit; explicit Apply required | Prototype QA |
| F13 | Delete near bottom / popup near boundary | Editor fully visible and operable | Prototype QA |
| P01 | Enter PAN -27 via readout | Value updates to -27 and position/colors follow | Verified reference |
| P02 | Drag pan to -50, 0, +50 | Color endpoints and fill semantics correct; full-height grid aligned | Prototype QA |
| G01 | Enter RMS -20.5 and Peak -4.7 via readouts | Both updates independently, one decimal, correct visual positions | Verified reference |
| G02 | Enter RMS 0 with Peak -4.7 | RMS clamped to Peak, Peak unchanged | Verified reference |
| G03 | Enter Peak below RMS | Peak clamps to RMS | Prototype QA |
| G04 | Move both handles and test -48/0 endpoints | Fill and markers correspond to shared axis; correct segment colors | Prototype QA |
| N01 | Double-click PAN slider | Numeric editor opens | Verified reference |
| N02 | Double-click RMS and Peak slider | Correct editor, no unintended movement before editing | Prototype QA / hardening |
| N03 | Escape, Enter, blur, arrow key | Documented behavior; focus retained/restored appropriately | Partial reference / prototype QA |
| T01 | Add, rename, color, reorder, delete track/group | Project order and track count update; stable unrelated values | Not in reference; implement |
| S01 | Save/export, reload/import | Model round trip without losing precise Hz, order or colors | Not in reference; implement |
| A01 | Keyboard-only create/edit/delete and pan/gain | Complete core workflow without a mouse | Partial reference / implement |
| A02 | Browser zoom and high density | All controls reachable and readable; no inaccessible popups | Prototype QA |

Browser test run: initial fixture, Hz numeric editor, octave mode editor, body drag, right-edge drag, empty-lane creation, deletion, PAN/RMS/Peak readout numeric entry, RMS guard, and PAN slider double-click all passed; no uncaught JavaScript errors were emitted in those scenarios. The test injected the exact HTML into Chromium rather than using `file://` navigation because the test environment blocked file URL navigation. The reference is otherwise self-contained. Only one browser/viewport and the listed interactions were verified. Browser compatibility, pointer edge cases, persistence, all accessibility requirements, and real-world audio use are not yet certified. The included smoke test is intentionally non-destructive to the fixture (it uses a fresh browser instance).

## 13. Agent handoff / work breakdown

| Agent workstream | Responsibilities | Definition of done |
|---|---|---|
| Visual/UI foundation | Tokens, exact app shell and four-column grid, rulers, track identity, compact controls | Screenshot match; no added design surfaces; responsive desktop sizing |
| Frequency interaction | Math, creation, snapped drag/resize, editor modes, validation, trash, keyboard access | F01–F13 + boundary/unit tests |
| PAN and Gain Stage | Position math, pan gradient, segmented RMS and separate Peak, direct entry and constraints | P01–P02, G01–G04, N01–N03 |
| Project state / tracks | Stable IDs, model validation, editable track metadata, track CRUD/reorder, persistence | T01, S01 and no unrelated state mutation |
| QA/accessibility | Interaction tests, zoom, focus, screen reader labels, popup placement, regression screenshots | A01–A02, all acceptance tests tracked; limitations recorded |

Implement the shared state/data contract first, then layout/visual tokens, then control behavior, then track and persistence features. Avoid separate parallel components calculating their own conflicting copies of scales. The executable HTML should be the golden UI reference and the sample values should become a fixture; componentized prototype code should be the long-term implementation, not a direct dependency on the HTML.

### 13.1 Design guardrails and unresolved product decisions

The following decisions were already established for Version 7: no timeline column; Frequency Occupancy fills available space; exact six lane labels and colors; one band per lane; snapped graphical edits and exact numeric overrides; PAN and Gain Stage separate and each 180 px; −50…+50 pan with red/white/green interpolation; −48…0 dBFS segmented RMS and white peak indicator; numeric double-click editing; no footer legend; manual-only state; desktop browser-first.

Still not specified by the user: framework/build stack, persistence format/backend, undo policy, exact behavior of track groups (nested or flat), multi-band future editing, measurement provenance/time window for recorded dBFS, extra track height presets, accessible density design, whether to rename the Arrangement tab, and what to do with inactive time controls. The recommendations in §§10–11 are reasonable defaults, not user-approved extensions. Resolve only what blocks a coherent first prototype and log decisions. Do not introduce audio analysis or timeline features to resolve these questions. No mockup behavior should be described as production-ready merely because it is visually demonstrated.

## Appendix A — source CSS/JS map

The HTML includes full exact selectors, styling and fixture definitions for minor visual details not repeated in prose. Key selectors and functions for implementation cross-check:

| Area | Selectors/functions |
|---|---|
| Shell | `.mx`, `.mxscroll`, `.mxinner`, `.mxbar`, `.mxtool`, `.mxgrid`, `.mxheader`, `.mxrow`, `.mxfooter` |
| Track | `.mxtrack`, `.mxtrackcolor`, `.mxtracknum`, `.mxtrackname`, `.mxtracktype`, `.mxmini`, `.mxselected` |
| Frequency | `.mxfreq`, `.mxflabel`, `.mxplot`, `.mxflane`, `.mxband`, `.mxedge`, `.mxguide`, `.mxfticks`, `pos`, `inv`, `oct`, `nearest`, `bandHTML`, `renderBand`, `paintBand` |
| Frequency editor | `.mxfeditor`, `.mxfetop`, `.mxfechip`, `.mxfedim`, `.mxfetrash`, `.mxfemode`, `.mxfefields`, `.mxfepreview`, `.mxfeactions`, `.mxfeedot`, `openFrequencyEditor`, `closeFrequencyEditor`, `parseFrequency` |
| Soundstage | `.mxlevels`, `.mxpangrid`, `.mxpanmark`, `.mxpanscale`, `.mxpanplot`, `.mxpanreadout`, `.mxpanrail`, `.mxpanfill`, `.mxpanthumb`, `.mxpanrange`, `panColor`, `panLabel`, `panStyle`, `panCell` |
| Gain | `.mxgain`, `.mxgainscale`, `.mxgainplot`, `.mxgainreadouts`, `.mxgainvalue`, `.mxgainrail`, `.mxsegments`, `.mxrmsthumb`, `.mxpeakrail`, `.mxpeakthumb`, `.mxgainrange`, `gpos`, `ledColor`, `segments`, `gainCell` |
| Numeric editors | `.mxeditor`, `limits`, `update`, `edit` |

End of Version 7 design specification.
