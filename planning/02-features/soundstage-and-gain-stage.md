# Soundstage and gain stage

**Baseline:** v7 spec §6 (pan), §7 (gain meter), and §8 (shared interaction and numeric
editor) are normative. This file lists the hardening and one new state.

## 1. Unchanged from v7

Scales, tick positions, colours, the pan colour function, the 24-segment RMS meter, the
white Peak marker and stem, readout formats, the numeric editor's appearance, and the rule
that editing one of RMS and Peak never moves the other.

## 2. Custom sliders instead of native range inputs

The v7 reference draws a custom rail over an invisible native `<input type="range">`. That
is the source of two known defects: the thumb's travel is inset by a browser-dependent
amount, so the drawn marker and the pointer disagree near the ends; and the two clicks of a
double-click each move the value before the editor opens.

The prototype implements each of the three controls as a custom element with
`role="slider"`. This is conditional on a screen-reader proof in the first milestone; the
fallback is a hidden native input under the same rail
([keyboard-and-accessibility](keyboard-and-accessibility.md) §4).

- **Mapping:** value = linear map of pointer x across the full rail width, endpoints
  included. At the minimum and maximum the drawn marker is centred exactly on the rail end.
- **Press without movement does not change the value.** A value changes only when the
  pointer moves 3 px or more from the press point (a drag), or on a click that is not
  followed by a second click within the double-click interval.
  - To avoid delaying drags: movement past the threshold starts the drag immediately.
  - A single click (press and release without movement) is applied when the double-click
    interval expires without a second click. If a second click arrives, the click is
    discarded and the numeric editor opens with the value unchanged.
- **Double-click** on the rail or on the readout opens the numeric editor.
- **Keyboard:** see [keyboard-and-accessibility](keyboard-and-accessibility.md) §2.
- One drag is one undo step. Values preview from view state during the drag and commit on
  release.

### 2.1 Hit areas in the gain cell

v7's two hit areas overlap by 2 px (RMS 30–50, Peak 48–68). The prototype uses
non-overlapping bands measured from the top of the row:

| Control | Hit band (y) | Contains |
|---|---|---|
| RMS | 28–49 | The 12 px RMS rail (35–47) |
| Peak | 49–70 | The Peak rail (55–59) and marker |

The Peak marker's stem extends up into the RMS band visually. It is not interactive there:
a press in the RMS band always addresses RMS.

## 3. Numeric editor

As v7 §8, with these clarifications:

| Event | Result |
|---|---|
| Enter, or the ✓ button | Commit if valid, close, return focus to the slider. |
| Escape | Discard, close, return focus to the slider. |
| Blur with a valid, changed value | Commit. |
| Blur with an empty or invalid value | Discard. |
| Value outside the allowed range | Clamped on commit. The readout flashes its border in the focus colour for 600 ms and a polite live-region message says what happened, for example `RMS limited to Peak (−4.7)`. |
| Opening another editor, starting any drag, or selecting another track | The open numeric editor commits a valid changed value, otherwise discards, then closes. |

Only one editor (numeric or band) is open at a time.

The input is a text field with `inputmode="decimal"`, not `type="number"`, so that the
unset state can be typed (§4.3) and so the browser does not add spin buttons.

## 4. Unset levels (new)

Decision D-008. `rmsDbfs` and `peakDbfs` may each be `null`, meaning "not measured". New
tracks and groups start with both unset. Pan has no unset state; it starts at 0.

### 4.1 Rendering

| Element | Unset rendering |
|---|---|
| Readout | `RMS —` / `PEAK —` (em dash, same typography, value colour `#727b89`). |
| RMS rail | All 24 segments at the unlit opacity. No lit overlay. No RMS handle. |
| Peak rail | Rail only. No marker, no stem. |

See mockup board 4.

### 4.2 Setting a value

- Dragging or clicking on the rail sets the value at the pointer, exactly as for a set
  value.
- Double-click opens the numeric editor with an empty field and the placeholder `dBFS`.
- With the slider focused, any arrow key sets the value to the nearest end of its allowed
  range in the direction pressed: Right/Up from unset gives the maximum allowed, Left/Down
  gives the minimum allowed. (There is no "current value" to step from.)

### 4.3 Clearing a value

- With the slider focused: `Delete` or `Backspace`.
- In the numeric editor: commit an empty field with Enter or ✓. (Blur with an empty field
  still discards, so tabbing away never clears by accident.)

### 4.4 Constraints with one side unset

- RMS upper limit is Peak if Peak is set, otherwise 0.
- Peak lower limit is RMS if RMS is set, otherwise −48.
- Setting one never sets the other.

### 4.5 Meaning

Unset is not zero and not −48. PNG export and any future DAW import treat unset as
"no data". For a group, one unset descendant makes the group's RMS (or Peak) unset
([tracks-and-groups](tracks-and-groups.md) §7.2).

### 4.6 Group rows

A group's pan and levels are calculated and read-only: no handles, no editors, no keyboard
changes. Everything else in this file applies to sound rows only.

## 5. Acceptance criteria

v7 IDs P01–P02, G01–G04, N01–N03 apply as written. Additional:

| ID | Scenario | Pass condition |
|---|---|---|
| N04 | Double-click each of the Pan, RMS, and Peak rails away from the marker | Editor opens; stored value is unchanged. |
| N05 | Single click on a rail away from the marker | Value moves to the click position, once, after the double-click interval. |
| N06 | Press on a rail and drag immediately | Value follows the pointer with no perceptible delay. |
| N07 | Drag each control to both ends | Marker centre is on the rail end; value is exactly the domain limit. |
| N08 | Press at y just above and just below the RMS/Peak boundary | The upper press moves RMS only; the lower moves Peak only. |
| N09 | Type an out-of-range value | Value is clamped; the readout flashes; the live region announces the limit. |
| U01 | Add a track | Both readouts show `—`; no handles or lit segments; file has `null` for both. |
| U02 | Drag on the RMS rail of an unset track | RMS is set; Peak stays unset. |
| U03 | Set RMS to −10 with Peak unset, then set Peak by typing −20 | Peak is clamped to −10. |
| U04 | Focus a set RMS slider and press Delete | RMS becomes unset; one undo step; undo restores the value. |
| U05 | Open the editor on a set value, clear the field, press Enter | Value becomes unset. |
| U06 | Open the editor on a set value, clear the field, click elsewhere | Value is unchanged. |
| U07 | Save, reload | Unset values are still unset. |
