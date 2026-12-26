# =============================================================================
# Project     : QR Studio
# File        : core/presets.py
# Description : Save and load named style presets (colors, size, logo).
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Save and load named style presets (colors, size, logo).

A preset holds only the style of a QR code, never its content. Presets live
in one JSON file, ``presets.json``, in a data folder the caller passes in.
Custom logos are copied into ``<data folder>/logos/`` as PNG files.
"""

import io
import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass
from pathlib import Path

from PIL import Image

from core.logo_manager import checked_logo

FOREGROUNDS = ("Black", "Navy", "DarkGreen", "Purple", "DarkRed")
BACKGROUNDS = ("White", "Ivory", "LightCyan", "LightYellow")
RESOLUTIONS = (512, 1024, 2048)

FILE_NAME = "presets.json"
BAD_SUFFIX = ".bad"
LOGO_DIR = "logos"
FORMAT_VERSION = 1
MAX_PRESETS = 20
MAX_NAME_LENGTH = 40
DEFAULT_NAME = "Default"
_LOGO_FILE = re.compile(r"[a-z0-9_-]{1,48}\.png")
_PRESET_KEYS = {
    "name",
    "foreground",
    "background",
    "resolution",
    "center_logo",
    "logo_file",
}


class PresetError(ValueError):
    """A preset could not be saved; the message is shown to the user."""


@dataclass(frozen=True)
class Preset:
    name: str
    foreground: str = "Black"
    background: str = "White"
    resolution: int = 1024
    center_logo: bool = False
    logo_file: str | None = None


DEFAULT_PRESET = Preset(DEFAULT_NAME)


def clean_name(name: str) -> str:
    """Return the trimmed name, or raise PresetError if it is not allowed."""
    name = name.strip() if isinstance(name, str) else ""
    if not name:
        raise PresetError("Enter a preset name.")
    if len(name) > MAX_NAME_LENGTH:
        raise PresetError(f"Preset names can be at most {MAX_NAME_LENGTH} characters.")
    if not name.isprintable():
        raise PresetError("Preset names cannot contain control characters.")
    if name.casefold() == DEFAULT_NAME.casefold():
        raise PresetError(f"'{DEFAULT_NAME}' is reserved. Choose another name.")
    return name


def _check_style(foreground, background, resolution, center_logo) -> None:
    if foreground not in FOREGROUNDS:
        raise PresetError(f"Unknown QR color: {foreground!r}.")
    if background not in BACKGROUNDS:
        raise PresetError(f"Unknown background: {background!r}.")
    if type(resolution) is not int or resolution not in RESOLUTIONS:
        raise PresetError(f"Unsupported resolution: {resolution!r}.")
    if type(center_logo) is not bool:
        raise PresetError("Center logo must be true or false.")


def _parse(data) -> list[Preset]:
    """Validate the decoded JSON and return its presets."""
    if not isinstance(data, dict) or data.get("version") != FORMAT_VERSION:
        raise PresetError("Unsupported preset file version.")
    items = data.get("presets")
    if not isinstance(items, list) or len(items) > MAX_PRESETS:
        raise PresetError("Invalid preset list.")
    presets, names, logos = [], set(), set()
    for item in items:
        if not isinstance(item, dict) or set(item) != _PRESET_KEYS:
            raise PresetError("Invalid preset entry.")
        name = item["name"]
        if not isinstance(name, str) or clean_name(name) != name:
            raise PresetError("Invalid preset name.")
        if name.casefold() in names:
            raise PresetError("Duplicate preset name.")
        _check_style(
            item["foreground"],
            item["background"],
            item["resolution"],
            item["center_logo"],
        )
        logo = item["logo_file"]
        if logo is not None and (
            not isinstance(logo, str) or not _LOGO_FILE.fullmatch(logo) or logo in logos
        ):
            raise PresetError("Invalid logo file name.")
        names.add(name.casefold())
        if logo is not None:
            logos.add(logo)
        presets.append(Preset(**item))
    return presets


def _write_atomic(target: Path, data: bytes) -> None:
    """Write to a temporary file in the same folder, then replace the target."""
    fd, temp = tempfile.mkstemp(
        dir=target.parent, prefix=f".{target.name}.", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, target)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


class PresetStore:
    """The presets in one data folder.

    After construction ``load_error`` is ``None``, or a message saying that an
    unreadable file was renamed to ``presets.json.bad``.
    """

    def __init__(self, folder):
        self.folder = Path(folder)
        self.path = self.folder / FILE_NAME
        self.logo_folder = self.folder / LOGO_DIR
        self.load_error = None
        self._presets = self._load()

    @property
    def presets(self) -> list[Preset]:
        return list(self._presets)

    def get(self, name: str) -> Preset | None:
        key = name.strip().casefold()
        return next((p for p in self._presets if p.name.casefold() == key), None)

    def logo_path(self, preset: Preset) -> Path | None:
        """Return the preset's stored logo, or None if it has none or it is missing."""
        if preset.logo_file is None:
            return None
        path = self.logo_folder / preset.logo_file
        return path if path.is_file() else None

    def save(
        self,
        name,
        foreground,
        background,
        resolution,
        center_logo,
        logo_source=None,
        *,
        replace=False,
    ) -> Preset:
        """Save the style under ``name`` and return the stored preset.

        ``logo_source`` is the custom logo chosen in the window, if any. It is
        checked and copied into the logos folder as PNG, only when
        ``center_logo`` is on.
        """
        name = clean_name(name)
        _check_style(foreground, background, resolution, center_logo)
        old = self.get(name)
        if old is not None and not replace:
            raise PresetError(f"A preset named '{old.name}' already exists.")
        if old is None and len(self._presets) >= MAX_PRESETS:
            raise PresetError(
                f"You can keep at most {MAX_PRESETS} presets. Delete one first."
            )

        logo_file, written = None, None
        if logo_source is not None and center_logo:
            try:
                with Image.open(logo_source) as img:
                    logo = checked_logo(img)
            except (OSError, ValueError, Image.DecompressionBombError) as error:
                raise PresetError(f"Could not read the logo image: {error}") from error
            logo_file = (
                old.logo_file if old and old.logo_file else self._new_logo_file(name)
            )
            self.logo_folder.mkdir(parents=True, exist_ok=True)
            target = self.logo_folder / logo_file
            existed = target.exists()
            _write_atomic(target, _png_bytes(logo))
            written = None if existed else target

        preset = Preset(
            name, foreground, background, resolution, center_logo, logo_file
        )
        presets = [preset if p is old else p for p in self._presets]
        if old is None:
            presets.append(preset)
        try:
            self._write(presets)
        except BaseException:
            if written is not None:
                written.unlink(missing_ok=True)
            raise
        self._presets = presets
        if old is not None and old.logo_file and old.logo_file != logo_file:
            (self.logo_folder / old.logo_file).unlink(missing_ok=True)
        return preset

    def delete(self, name: str) -> None:
        """Delete the preset and its logo file."""
        old = self.get(name)
        if old is None:
            return
        presets = [p for p in self._presets if p is not old]
        self._write(presets)
        self._presets = presets
        if old.logo_file:
            (self.logo_folder / old.logo_file).unlink(missing_ok=True)

    def _load(self) -> list[Preset]:
        try:
            raw = self.path.read_bytes()
        except FileNotFoundError:
            return []
        except OSError:
            self.load_error = "Could not read the style presets file."
            return []
        try:
            return _parse(json.loads(raw.decode("utf-8")))
        except (UnicodeDecodeError, json.JSONDecodeError, PresetError, TypeError):
            bad = self.path.with_name(FILE_NAME + BAD_SUFFIX)
            try:
                os.replace(self.path, bad)
                self.load_error = (
                    f"The style presets file was invalid and was renamed to {bad.name}."
                )
            except OSError:
                self.load_error = (
                    "The style presets file is invalid and could not be renamed."
                )
            return []

    def _write(self, presets: list[Preset]) -> None:
        if self.load_error and self.path.exists():
            raise PresetError(
                "The presets file could not be read, so it was not overwritten."
            )
        self.folder.mkdir(parents=True, exist_ok=True)
        data = {"version": FORMAT_VERSION, "presets": [asdict(p) for p in presets]}
        _write_atomic(self.path, (json.dumps(data, indent=2) + "\n").encode("utf-8"))

    def _new_logo_file(self, name: str) -> str:
        stem = re.sub(r"[^a-z0-9]+", "_", name.casefold()).strip("_")[:40] or "preset"
        used = {p.logo_file for p in self._presets if p.logo_file}
        candidate, number = f"{stem}.png", 2
        while candidate in used or (self.logo_folder / candidate).exists():
            candidate, number = f"{stem}-{number}.png", number + 1
        return candidate


def _png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
