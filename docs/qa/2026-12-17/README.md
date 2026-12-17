# Keyboard focus and layout checks, 17 December 2026

The six existing source tests passed before the change. All seven passed after adding the focus regression. Offline Chromium 151.0.7922.34 rendered the root 3.2.2 and candidate 3.2.4 stylesheets at both widths. All four runs passed.

With the old rule, keyboard focus drew a dark outline 2 px inside a primary button or checked box with the same fill (#161616). The candidate places that outline 2 px outside. Unchecked boxes keep the inset outline.

## Browser fixtures

These are synthetic HTML controls with the installed Obsidian 1.15.0 base CSS. The test supplies layout and interactions. The images show the candidate. The base CSS predates the minimum supported app version of 1.15.1. These checks do not verify a native Obsidian session, mobile WebView, real CodeMirror, or e-ink hardware. See the [earlier desktop session](../2026-11-24/README.md) for 3.2.2.

| Interaction or state | 680 px | 360 px |
| --- | --- | --- |
| Follow a local link and check the bullet | [Wide](680-reading.png) | [Narrow](360-reading.png) |
| Toggle a task with Space and restore it | [Wide](680-checked.png) | [Narrow](360-checked.png) |
| Insert and delete text, then select the line | [Wide](680-selection.png) | [Narrow](360-selection.png) |
| Compare active and inactive file outlines | [Wide](680-navigation.png) | [Narrow](360-navigation.png) |
| Tab to the second menu button | [Wide](680-menu.png) | [Narrow](360-menu.png) |
| Filter two notes and clear with Escape | [Wide](680-search.png) | [Narrow](360-search.png) |
| Submit an empty required field | [Wide](680-validation.png) | [Narrow](360-validation.png) |
| Enter a name, focus Create and submit | [Wide](680-primary.png) | [Narrow](360-primary.png) |
| Set the range to 22 px and check wrapping | [Wide](680-large.png) | [Narrow](360-large.png) |
| Focus Close and dismiss with Enter | [Wide](680-modal.png) | [Narrow](360-modal.png) |

The test also checks motion on the primary button and switches to Dark to check that the Light text override stops applying. The menu actions and file entries are visual samples only.

## Repeat locally

Follow the [source test instructions](../../../README.md#run-the-source-checks). For the optional [browser test](../../../tests/browser_smoke.py), install Python Playwright and its Chromium browser. Supply the path to a local Obsidian installation archive. The test reads app.css into memory. Omit the optional second argument to skip PNG output.

```text
python -B tests/browser_smoke.py path/to/obsidian.asar
```
