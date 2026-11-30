# PNG export

New in the prototype (D-009). A picture of the map for session notes, recall sheets, and
sending to collaborators.

## 1. What is exported

`Project menu ▾ → Export PNG…` downloads one image of the **whole map**: the column
headers with their rulers and every visible row, regardless of what is scrolled into view
on screen.

| Aspect | Rule |
|---|---|
| Content | A title strip, the column headers, all rows, the footer. No app bar, no toolbar. |
| Title strip | 36 px tall, background `#202329`. Left: project name (13 px, 600). Right: `<s> sounds · <g> groups · <bpm> BPM · <meter> · exported <YYYY-MM-DD HH:mm>` in the subtitle style, local time. |
| Rows | Collapsed groups export collapsed, as shown. The dialog offers `Expand all groups for this export` (off by default); it does not change the project. |
| Width | 1440 CSS px, fixed, independent of the window. The frequency column takes the remainder, as on screen. |
| Height | Whatever the rows need. |
| Scale | 2× device pixels (2880 px wide). |
| Theme | The app's dark theme, unchanged. |
| Transient UI | None: no hover or selection highlight, no focus rings, no open editors, no drag chips, no toasts, no test-instance chip. The selected-track background is not drawn. |
| Footer | `Mix Looky · Manual entry` replaces the on-screen footer text. |
| File name | `<project name> — <YYYY-MM-DD>.png`, sanitised like the JSON export. |

The dialog is small: the expand option, the resulting pixel size, and `Export` / `Cancel`.
For very tall maps, where 2× would exceed 16,000 px in height, the scale drops to 1× and
the dialog says so.

## 2. How it is rendered

The export renders the same grid components into an off-screen container at 1440 px with
an `export` flag that suppresses transient UI, then rasterises that DOM with the bundled
`html-to-image` library and saves the result as a download.

This reuses the real rendering path, so the export cannot drift from the screen. It works
here because the UI uses only system fonts, inline SVG, and CSS, with no external
resources.

**Browsers (D-020, revised).** Export must work in Chrome and Edge. Safari is best-effort:
it is not a release check, and a Safari-only failure is recorded as a known limit rather than
fixed. No canvas painter is built for the prototype. If the DOM rasteriser fails in Chrome or
Edge during the first-milestone spike ([00-overview](../00-overview.md) §4), that is reported
to the Requester before any feature work continues.

Export works on the sample and on a project in the conflict or failed-save state; it uses
the document in the tab.

## 3. Out of scope

PDF, print stylesheet, light theme, choosing a width, exporting a subset of tracks, and
copying to the clipboard.

## 4. Acceptance criteria

| ID | Scenario | Pass condition |
|---|---|---|
| X01 | Export the sample | A PNG 2880 px wide downloads; height matches 2 × (title + header + 8 rows + footer). |
| X02 | Compare against the screen | The grid region of the export matches a 2× screenshot of the grid at a 1440 px viewport within the visual-regression tolerance. |
| X03 | Export with a track selected, a band hovered, and an editor open | None of those appear in the image. |
| X04 | Export a 60-track project in a short window | All 60 rows are in the image. |
| X05 | Export with a collapsed group, option off, then on | First image shows it collapsed; second shows it expanded; the project's collapsed state is unchanged afterwards. |
| X06 | Export on the test instance | No `TEST INSTANCE` chip in the image. |
| X07 | Export with the network disabled | Succeeds; the network panel shows no requests. |
| X08 | A track with unset levels | Rendered in the unset style, not at −48. |
| X09 | Export in Chrome and Edge on Windows | Both produce an image passing X01–X03. Browser versions are recorded with the result. |
| X10 | Export the nested fixture | Group rows show their derived bands, pan range, and levels in the derived style. |
