# =============================================================================
# Project     : QR Studio
# File        : core/generator.py
# Description : Shared QR rendering and PNG output.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Shared QR rendering and PNG output."""

from pathlib import Path
from uuid import uuid4

import qrcode
from PIL import Image

from core.exporter import sanitize_filename
from core.validators import require_text


def render_qr(
    data: str,
    logo_img: Image.Image | None = None,
    *,
    foreground="black",
    background="white",
    resolution=None,
) -> Image.Image:
    """Render in memory for both CLI and desktop preview."""
    require_text(data)
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=15,
        border=7,
    )
    qr.add_data(data)
    qr.make(fit=True)

    qr_img = qr.make_image(fill_color=foreground, back_color=background).convert("RGB")
    qr_width, qr_height = qr_img.size

    if logo_img is not None:
        logo_size = int((qr_width - 2 * qr.border * qr.box_size) * 0.15)
        resized_logo = logo_img.convert("RGBA")
        resized_logo.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)

        padding = max(2, logo_size // 12)
        logo_with_border = Image.new(
            "RGBA",
            (logo_size + padding * 2, logo_size + padding * 2),
            background,
        )
        mask = resized_logo if resized_logo.mode == "RGBA" else None
        logo_with_border.paste(
            resized_logo,
            (
                (logo_size - resized_logo.width) // 2 + padding,
                (logo_size - resized_logo.height) // 2 + padding,
            ),
            mask,
        )

        border_width, border_height = logo_with_border.size
        pos = (
            (qr_width - border_width) // 2,
            (qr_height - border_height) // 2,
        )
        qr_img.paste(logo_with_border, pos, logo_with_border)

    if resolution is not None:
        if resolution < 128 or resolution > 4096:
            raise ValueError("Resolution must be 128–4096 pixels.")
        qr_img = qr_img.resize((resolution, resolution), Image.Resampling.NEAREST)
    return qr_img


def generate_qr(
    data: str,
    output_dir: Path,
    logo_img: Image.Image | None = None,
    filename_prefix: str = "qrcode",
) -> Path:
    qr_img = render_qr(data, logo_img)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Random identifiers avoid exposing a deterministic hash of sensitive data.
    short_hash = uuid4().hex
    safe_prefix = sanitize_filename(filename_prefix)
    file_path = output_dir / f"{safe_prefix}_{short_hash}.png"
    with file_path.open("xb") as stream:
        qr_img.save(stream, format="PNG")
    return file_path
