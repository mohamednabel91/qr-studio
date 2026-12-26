# QR Studio

[![Tests](https://github.com/mohamednabel91/qr-studio/actions/workflows/tests.yml/badge.svg)](https://github.com/mohamednabel91/qr-studio/actions/workflows/tests.yml)

**Create. Customize. Scan.** v1.2.2

A lightweight Python desktop toolkit for generating, customizing and scanning QR codes, with Excel batch processing and a command-line interface. Local generation and scanning work offline.

![QR Studio desktop app (v1.2.0)](docs/desktop-preview.webp)

## Features

- Text/URL, Wi-Fi, WhatsApp, email, vCard, GitHub and LinkedIn payloads.
- Custom colors, resolution, center logo and image preview.
- PNG export and SVG export with embedded raster image (not true vector).
- Desktop single-code export checks the final PNG or embedded SVG image against its original content before saving. Different content blocks export. An unreadable code or unavailable check requires explicit confirmation to continue.
- QR decoding from image files using OpenCV; no live camera mode.
- Excel batch generation with generated, failed and skipped counts.
- Interactive and direct CLI modes.

## Code Cleanup (v1.2.2)

This release changes how the code is written, not what the app does. Every Python file now follows one Ruff format, and the lint warnings are fixed. GitHub Actions runs the same Ruff checks before the tests, so a change that breaks them fails early. QR content, exported files, CLI commands and Excel batch results are the same as in v1.2.1.

## About Brand Update (v1.2.1)

The About window now uses the new mn logo from the author's brand kit v1.2 (the light-on-dark mark, since QR Studio has one dark theme), shown at 40 × 40 px. The developer card has three links in this order: GitHub, LinkedIn and Website. LinkedIn was missing before. Nothing else in the app changed.

## Style Presets (v1.2.0)

Save the look you use every time and bring it back with one click. Set the colors, resolution and logo, then choose **Save…** next to **Style preset** and give it a name. Pick it from the list later to apply it; whatever you typed stays as it is.

- A preset keeps the QR color, background, resolution, the Center logo setting and, when Center logo is on, a copy of the custom logo chosen with **+ Add Logo**.
- A preset never keeps field content: no text, URL, Wi-Fi password, phone, email or any other value you typed.
- Presets are stored in `presets.json` in the app data folder (`%APPDATA%\QR Studio` on Windows), with custom logos copied to its `logos` subfolder as PNG.
- Up to 20 presets, with names of 1 to 40 characters. An unreadable file is renamed to `presets.json.bad` and the app starts with no presets.

## About Window (v1.1.1)

The desktop app now has a compact About window. Open it from **About** in the footer. It shows the version, the key features, the latest updates, and a developer card with the author's MN logo and links to GitHub and the website.

## Export Read-back Check (v1.1.0)

A QR code can look fine on screen and still fail to scan once colors, a logo or a small size are applied. Before saving a PNG or SVG from the desktop app, QR Studio now reads the final image back and compares it with what you entered:

1. The first reader decodes the final image.
2. If it can't confirm an exact match, a second reader tries.
3. If the content matches, the save dialog opens as usual.

- Different content: export is blocked and nothing is saved.
- Unreadable code or check unavailable: a warning appears with Cancel (default) or Export Anyway for that file.

The check covers desktop single-code export only. The CLI, Excel batch, image copy and scanning are unchanged.

## Getting started

Python 3.10+; Python 3.12 recommended for the Windows build.

```bash
python -m pip install -r requirements.txt -r requirements-gui.txt
python gui.py
```

For the CLI:

```bash
python main.py
python main.py --mode text --data "https://example.com" --no-logo
python main.py --mode github --data octocat/Hello-World
python main.py --help
```

## Examples

Use `examples/QR_Scan_Test.png` in Scan QR. Expected text: `QR Studio V1.0.0 - Scan Test Successful`.

Use `examples/QR_Batch_Test.xlsx` in Batch Excel and choose an output directory. The active sheet uses the first column for data and optional second column for filename. The sample should generate five images and skip one empty row. Batch mode uses its own default styling.

## Architecture

- `gui.py`: PySide6 desktop interface.
- `about.py`: About window.
- `assets/`: app icon and the author's logo.
- `main.py`, `cli.py`: command-line entry points.
- `core/`: rendering, validation, logo management and export.
- `modules/`: payload builders and Excel workflow.
- `tests/`: automated regression and decoding tests.

## Testing

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
ruff check .
ruff format --check .
python -m unittest discover -v
```

65 automated tests passed for v1.2.2. A separate 1,080-case read-back matrix passed for v1.1.0, and the author completed manual checks on the v1.2.1 Windows build. Readability is not guaranteed for every color combination, logo or camera.

## Windows executable

On Windows, run `build_windows.bat` from the project folder. The build uses PyInstaller and produces `dist/QR Studio.exe`. Test the executable before publishing it. The executable is not included in this source archive.

## Privacy and limitations

Wi-Fi QR codes contain network credentials. Do not share sensitive QR images. CLI remote logo downloads require network access and should use trusted URLs only; requests are not sandboxed. SVG contains an embedded PNG rather than vector modules. Social payload validation does not verify account existence.

## Version History

### v1.2.2

- Code cleanup with Ruff and a lint step in GitHub Actions; no change in features (65 tests in total)

### v1.2.1

- New mn logo (brand kit v1.2) in the About window
- Added the LinkedIn link to the About window, between GitHub and Website
- About tests check the logo file and the three links (65 tests in total)

### v1.2.0

- Added style presets: save colors, resolution and logo under a name and reuse them
- Presets never store field content
- Added preset tests (64 tests in total)

### v1.1.1

- Added an About window, opened from the footer
- Added the developer logo to the About window
- Added About and logo tests (44 tests in total)

### v1.1.0

- Desktop PNG and SVG export checks the final image against the original content before saving
- A second local reader is used when the first can't confirm a match
- Export is blocked on different content; unreadable codes need an explicit Export Anyway
- Added read-back tests (39 tests in total)

### v1.0.0

- Initial release: desktop app, CLI, Excel batch, PNG/SVG export, scanning from image files and Windows build

## License

This project is licensed under the [MIT License](LICENSE).
Third-party dependencies retain their respective licenses.
The MN logo is the author's personal mark and is not covered by the MIT licence.

---

## 👨‍💻 Author

**Mohamed Nabel**  
*Procurement & Operations Professional | Python Automation*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/mohamed-nabel-abdeldayem-b80174a5)
[![GitHub](https://img.shields.io/badge/GitHub-mohamednabel91-181717?style=flat&logo=github)](https://github.com/mohamednabel91)
