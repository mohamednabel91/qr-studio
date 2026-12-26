# Changelog

## Phase 1.1
- Split original CLI into modules and shared core.
- Extracted reusable payload builders.
- Made quick link mode non-interactive.
- Added English headers and documentation.
- Closed Excel workbook after reading.

## Phase 1.2
- Added shared validation, masked Wi-Fi input, unique output filenames, bounded logo loading and streaming Excel processing.
- Added reliability regression tests.

## Phase 1.3

- Added direct CLI for all eight modes and reusable Excel batch entry point.
- Added ten CLI regression tests, including OpenCV payload decoding.
- Preserved the interactive menu and legacy quick-link option.

## Phase 2
- Added compact PySide6 desktop interface and in-memory shared QR rendering.
- Preserved original CLI and batch workflows.

## Phase 2.1
- Split desktop configuration and responsive preview into two panels.
- Added colored mode icons, color swatches, hover states and clipboard image copying.
- Preserved existing backend and CLI.

## Phase 2.2
- Moved branding into the configuration panel and removed numbered section headings.
- Moved version and copyright to the footer.
- Preserved existing QR workflows.

## Phase 2.3
- Fixed mode grid, compact forms, SVG icons, input hints and clearer selection.

## Phase 3 — Reliability
- Added PNG/SVG export selection and explicit file extensions.
- SVG preserves the raster preview, including custom logos.
- URL/Text logo selection now requires an actual custom logo instead of silently ignoring the checkbox.
- Added OpenCV round-trip and export regression tests (31 tests passed).

## v1.0.0 — Release preparation
- Added release documentation, MIT license, application icon, examples and Windows build script.
- Preserved Phase 3 functionality and desktop layout.

## v1.1.0

- Verify the final desktop QR image against its exact original content before PNG or SVG export.
- Use a second local QR reader when the first does not find an exact match.
- Block export on different decoded content. Offer a one-time override when the code is unreadable or the check is unavailable.

## v1.1.1

- Added a compact About window, opened from the footer.
- Added the developer logo to the About window.

## v1.2.0

- Added style presets: save the QR color, background, resolution and logo under a name and apply them with one click.
- Presets are stored in `presets.json` in the app data folder; custom logos are copied as PNG. Field content is never stored.
- Invalid preset files are renamed to `presets.json.bad` instead of being overwritten.

## v1.2.1

- Replaced the developer logo in the About window with the mn mark from brand kit v1.2 (40 x 40 px).
- Added the LinkedIn link to the About window: GitHub, LinkedIn, Website.

## v1.2.2

- Formatted all Python files with Ruff and fixed the lint warnings. The app works the same as v1.2.1.
- Added the Ruff settings in `pyproject.toml` and pinned `ruff==0.17.8` in `requirements-dev.txt`.
- Added a lint step to the GitHub Actions workflow, before the tests.
