# E Ink Reader

A practical monochrome Obsidian theme for actual e-ink devices.

The theme supports Light mode. The [installation manifest](manifest.json) records the published version and minimum Obsidian version. The preview was captured in Obsidian 1.15.1 on Windows.

The theme uses monochrome colours, disables CSS animations and transitions, and adds outlines to focused controls. Display ghosting and cursor behaviour have not been verified on physical e-ink hardware.

## Preview

![Light mode](screenshot.png)

## Install manually

1. Download `manifest.json` and `theme.css` from the [latest published release](https://github.com/tutivsoft-com/obsidian-theme-e-ink-reader/releases/latest).
2. Put both files in `.obsidian/themes/E Ink Reader/` in your vault.
3. Open **Settings > Appearance**, set the base colour scheme to **Light**, and select **E Ink Reader**.

## Run the source checks

```text
python -m pip install "cssselect2>=0.8,<1" "tinycss2>=1.4,<2"
python -B -m unittest discover -s tests -v
```

The tests parse the stylesheet and check the matching styles for sample editor, reading and navigation elements.

See the [desktop verification and its ten screenshots](docs/qa/2026-11-24/README.md).
See the [keyboard and layout checks](docs/qa/2026-12-17/README.md) for the unpublished source.
See the [original design plan](PLAN.md). [MIT license](LICENSE).

## Next source version

Source version 3.2.4. Keyboard focus rings now sit outside primary buttons and checked boxes so they remain visible against dark fills. Use the next source [manifest](next-release/manifest.json) and [stylesheet](next-release/theme.css). The root installation files remain at published version 3.2.2. This next version is not published.
