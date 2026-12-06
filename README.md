# QR Studio

**Create. Customize. Scan.** — v1.1.0

A lightweight Python desktop toolkit for generating, customizing and scanning QR codes, with Excel batch processing and a command-line interface. Local generation and scanning work offline.

![Desktop interface preview (Phase 2.3)](docs/desktop-preview.webp)

## Features

- Text/URL, Wi-Fi, WhatsApp, email, vCard, GitHub and LinkedIn payloads.
- Custom colors, resolution, center logo and image preview.
- PNG export and SVG export with embedded raster image (not true vector).
- Desktop single-code export checks the final PNG or embedded SVG image against its original content before saving. Different content blocks export. An unreadable code or unavailable check requires explicit confirmation to continue.
- QR decoding from image files using OpenCV; no live camera mode.
- Excel batch generation with generated, failed and skipped counts.
- Interactive and direct CLI modes.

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
- `main.py`, `cli.py`: command-line entry points.
- `core/`: rendering, validation, logo management and export.
- `modules/`: payload builders and Excel workflow.
- `tests/`: automated regression and decoding tests.

## Testing

```bash
python -m pip install -r requirements.txt -r requirements-dev.txt
python -m unittest discover -v
```

31 automated tests passed during v1.0.0 release preparation. The author also completed seven manual acceptance checks on Phase 3. Readability is not guaranteed for every color combination, logo or camera.

## Windows executable

On Windows, run `build_windows.bat` from the project folder. The build uses PyInstaller and produces `dist/QR Studio.exe`. Test the executable before publishing it. The executable is not included in this source archive.

## Privacy and limitations

Wi-Fi QR codes contain network credentials. Do not share sensitive QR images. CLI remote logo downloads require network access and should use trusted URLs only; requests are not sandboxed. SVG contains an embedded PNG rather than vector modules. Social payload validation does not verify account existence.

## License

This project is licensed under the [MIT License](LICENSE).
Third-party dependencies retain their respective licenses.

---

## 👨‍💻 Author

**Mohamed Nabel**  
*Procurement & Operations Professional | Python Automation*

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://www.linkedin.com/in/mohamed-abdeldayem-b80174a5)
[![GitHub](https://img.shields.io/badge/GitHub-mohamednabel91-181717?style=flat&logo=github)](https://github.com/mohamednabel91)
