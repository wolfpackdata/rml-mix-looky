# Keyboard and accessibility

**Baseline:** v7 spec §11.2. The goal for the prototype is that the complete core workflow
can be done without a pointer, and that every control has a correct name, role, and value.
A full audit against WCAG is not a prototype gate.

## 1. Focus order and navigation model

Tab order: app bar controls → toolbar → the grid → footer. The grid is **one tab stop**
(a roving tabindex): Tab enters it at the last-focused cell, or the first track cell, and
Tab again leaves it. Inside the grid, arrow keys move.

Each row has these focusable cells, left to right:

1. Track cell
2. Six lane cells (Signal … Delay)
3. Pan slider
4. RMS slider
5. Peak slider

| Keys | In the grid |
|---|---|
| `↑` / `↓` | Same column, previous / next visible row. In the lanes: previous / next lane, crossing into the adjacent row at the ends. |
| `Tab` / `Shift+Tab` inside a row | Not used for cell movement (they leave the grid). |
| `Ctrl+→` / `Ctrl+←` | Next / previous cell group within the row (track → lanes → pan → RMS → peak). |
| `Home` / `End` | First / last row, same column. |

Plain `←` / `→` are reserved for the focused control's own action (below), which is why
moving between cell groups uses `Ctrl`.

Focusing any cell selects its track.

## 2. Per-control keys

### Track cell

| Keys | Action |
|---|---|
| `F2` or `Enter` | Rename |
| `Shift+F10` or the menu key | Open the track menu |
| `Delete` | Delete the track, with the undo toast. A group with children asks for confirmation first ([tracks-and-groups](tracks-and-groups.md) §3). |
| `←` / `→` | Collapse / expand a group. On a nested row, `←` moves focus to the parent. |
| `Alt+↑↓←→` | Move, indent, outdent ([tracks-and-groups](tracks-and-groups.md) §4.4) |
| `Ctrl+D` | Duplicate |

### Lane cell

| State | Keys | Action |
|---|---|---|
| Empty | `Enter` or `Space` | Create a one-octave band C4–C5 and open its editor. (A pointer chooses the octave by position; the keyboard cannot, so it creates a fixed band and immediately offers the editor.) |
| Occupied | `Enter` | Open the band editor |
| Occupied | `←` / `→` | Move the band one octave down / up (same rule as a body drag) |
| Occupied | `Shift+←` / `Shift+→` | Move the **upper** bound one C boundary down / up |
| Occupied | `Alt+←` / `Alt+→` | Move the **lower** bound one C boundary down / up |
| Occupied | `Delete` or `Backspace` | Delete the band |

Keyboard moves obey the same clamping as drags and never produce an invalid band; a move
that is not possible does nothing and is announced (`Already at the lowest octave`).

### Pan, RMS, Peak sliders

| Keys | Action |
|---|---|
| `←` / `↓`, `→` / `↑` | One step down / up (pan 1; levels 0.1 dB) |
| `Shift` + arrow | Ten steps (pan 10; levels 1.0 dB) |
| `Home` / `End` | Minimum / maximum currently allowed |
| `0` (pan only) | Centre |
| `Enter` | Open the numeric editor |
| `Delete` / `Backspace` (levels only) | Clear to unset |

### Editors and popovers

`Enter` applies, `Escape` cancels, focus returns to the control that opened it. Tab cycles
within the band editor in visual order (mode buttons, fields, Cancel, Apply, trash) and
then leaves it, which closes it and discards the draft. Menus follow the standard menu
pattern: arrows move, `Enter` activates, `Escape` closes, typing a letter jumps.

### Global

| Keys | Action |
|---|---|
| `Ctrl/Cmd+Z`, `Ctrl/Cmd+Shift+Z`, `Ctrl+Y` | Undo, redo |
| `Ctrl/Cmd+S` | Save now |
| `Escape` | Cancel the current drag, or close the open editor, menu, or popover |

No single-letter global shortcuts: they collide with typing in fields and with assistive
technology.

## 3. Names, roles, values

| Element | Role | Accessible name / value |
|---|---|---|
| Grid | `grid`, labelled `Mix map` | — |
| Row | `row` | `aria-level` for nesting depth; `aria-expanded` on groups with children |
| Track cell | `rowheader` | `Kick, sound, DRUMS, row 1 of 8` |
| Occupied lane | `gridcell` containing a `button` | `Kick — Signal band, 38 to 220 hertz, 2.53 octaves` |
| Empty lane | `gridcell` containing a `button` | `Kick — Distortion, empty. Press Enter to add a band.` |
| Pan | `slider` | name `Kick — pan`; `aria-valuetext` `18 left`, `centre`, `22 right` |
| RMS / Peak | `slider` | name `Kick — RMS, dBFS`; `aria-valuetext` `minus 15.4` or `not set` |
| Rulers | hidden from assistive technology (the values carry the information) | — |
| Band editor | `dialog`, non-modal, labelled `Kick — Signal band` | Invalid state: `aria-invalid` on both fields, message linked with `aria-describedby` |
| Trash in band editor | `button` | `Delete Kick Signal band` |
| Group lane | `gridcell`, read-only | `Drums — Signal, 50 to 100 hertz and 8 to 16 kilohertz, calculated from 4 tracks`, or `Drums — Signal, empty` |
| Group pan, RMS, Peak | `gridcell` with `aria-readonly`, not `slider` | `Drums — pan, 30 left to 15 right, calculated from 4 tracks`; `Drums — RMS, about minus 9.4`; `Drums — Peak, at least minus 3.0`; `Drums — RMS, not available, 2 of 5 tracks have no RMS` |
| Save state | `status` (polite) | Its text |

A single polite live region announces results that have no other audible effect: clamping,
impossible moves, undo and redo labels, and toast text.

## 4. Visual requirements

- Every focusable control shows a visible focus indicator: a 1 px outline in the focus
  colour `#75acef` with 1 px offset (2 px on the track cell, inset). Bands additionally
  keep the v7 white hover outline; on the dark Delay colour the focus outline is what makes
  focus findable.
- Nothing is conveyed by colour alone: lanes are labelled, pan side is in the readout text,
  levels are numeric.
- The layout holds at 200% browser zoom: the grid scrolls horizontally, popovers stay
  inside the viewport.
- `prefers-reduced-motion`: the clamp flash and toast transitions become instant.
- Pointer targets keep at least the v7 sizes. The compact density is intentional; a larger
  density mode is out of scope for the prototype.
- **Release bar for A02 and A04 (D-032).** A check that every task can be completed passes,
  even if it is slow; slowness is written down as a finding for the next phase. Only a task
  that cannot be completed blocks release.
- **Slider proof (D-014, revised).** The custom sliders are checked with NVDA during the
  first-milestone spike, before any visual polish. If name, role, value, or keyboard
  operation fails there, the three controls switch to a visually hidden native range input
  under the same drawn rail, and the switch is recorded in the decision log.

## 5. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| A01 | With no pointer: create a project, add a group and two tracks inside it, name them, create and edit a band, set pan, set and clear RMS, reorder, undo, export JSON | Every step completes. |
| A02 | 200% zoom at a 1440 px window | All controls reachable; editors and menus fully visible. |
| A03 | Automated accessibility scan (axe) of the project list and the workstation with the sample loaded | No critical or serious violations, other than colour-contrast findings on the fixed v7 palette, which are listed in the test report rather than fixed. |
| A04 | Screen-reader spot check (NVDA on Windows, VoiceOver on macOS): move through one row | Name, role, and value are read for the track, a band, an empty lane, pan, RMS, and Peak as in §3. |
| A05 | Open and cancel each editor and menu | Focus returns to the control that opened it. |
| A06 | Press `→` on an occupied lane at C9–C10 | Nothing changes; the live region announces the limit. |
| A07 | Tab from the toolbar | Focus enters the grid once and leaves it on the next Tab. |
