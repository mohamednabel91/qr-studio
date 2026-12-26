# =============================================================================
# Project     : QR Studio
# File        : core/logo_manager.py
# Description : Built-in icons and optional logo loading.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Built-in icons and optional logo loading."""

import io
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

from config import DEFAULT_LOGO_PATH, MAX_LOGO_BYTES, MAX_LOGO_PIXELS


def _load_font(size: int) -> ImageFont.ImageFont:
    """load font."""
    for font_name in (
        "arialbd.ttf",
        "arial.ttf",
        "DejaVuSans-Bold.ttf",
        "DejaVuSans.ttf",
    ):
        try:
            return ImageFont.truetype(font_name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def build_builtin_icon(mode: str, size: int = 256) -> Image.Image:
    """Create a clean, crisp built-in icon for each QR mode."""
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pad = int(size * 0.06)
    radius = int(size * 0.22)

    if mode == "excel":
        # Excel green badge with white 'X'
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(29, 111, 66, 255),
        )
        font = _load_font(int(size * 0.56))
        bbox = draw.textbbox((0, 0), "X", font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(
            ((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1]),
            "X",
            fill=(255, 255, 255, 255),
            font=font,
        )

    elif mode == "wifi":
        # Blue Wi-Fi badge with arcs + dot
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(14, 116, 144, 255),
        )
        cx, cy = size // 2, int(size * 0.72)
        stroke = max(6, int(size * 0.065))
        for r_factor in (0.48, 0.33, 0.18):
            r = int(size * r_factor)
            draw.arc(
                [cx - r, cy - r, cx + r, cy + r],
                start=225,
                end=315,
                fill=(255, 255, 255, 255),
                width=stroke,
            )
        dot_r = max(6, int(size * 0.055))
        draw.ellipse(
            [cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r],
            fill=(255, 255, 255, 255),
        )

    elif mode == "whatsapp":
        # WhatsApp green badge with speech bubble + handset
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(37, 211, 102, 255),
        )
        cx, cy = size // 2, int(size * 0.48)
        r = int(size * 0.30)
        stroke = max(6, int(size * 0.055))
        draw.ellipse(
            [cx - r, cy - r, cx + r, cy + r],
            outline=(255, 255, 255, 255),
            width=stroke,
        )
        tail = [
            (cx - int(r * 0.65), cy + int(r * 0.65)),
            (cx - int(r * 1.02), cy + int(r * 1.02)),
            (cx - int(r * 0.25), cy + int(r * 0.88)),
        ]
        draw.polygon(tail, fill=(255, 255, 255, 255))
        hr = int(r * 0.52)
        draw.arc(
            [cx - hr, cy - hr, cx + hr, cy + hr],
            start=35,
            end=215,
            fill=(255, 255, 255, 255),
            width=max(7, int(size * 0.065)),
        )

    elif mode == "email":
        # Blue envelope badge
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(37, 99, 235, 255),
        )
        left, right = int(size * 0.20), int(size * 0.80)
        top, bottom = int(size * 0.30), int(size * 0.70)
        stroke = max(5, int(size * 0.045))
        draw.rounded_rectangle(
            [left, top, right, bottom],
            radius=int(size * 0.04),
            outline=(255, 255, 255, 255),
            width=stroke,
        )
        draw.line(
            [(left + 4, top + 4), (size // 2, int(size * 0.53)), (right - 4, top + 4)],
            fill=(255, 255, 255, 255),
            width=stroke,
        )

    elif mode == "github":
        # Dark GitHub badge with cat silhouette
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(24, 23, 23, 255),
        )
        cx, cy = size // 2, int(size * 0.50)
        outer_r = int(size * 0.34)
        draw.ellipse(
            [cx - outer_r, cy - outer_r, cx + outer_r, cy + outer_r],
            fill=(255, 255, 255, 255),
        )
        head_rx, head_ry = int(size * 0.19), int(size * 0.15)
        head_cy = cy - int(size * 0.02)
        draw.ellipse(
            [cx - head_rx, head_cy - head_ry, cx + head_rx, head_cy + head_ry],
            fill=(24, 23, 23, 255),
        )
        draw.polygon(
            [
                (cx - int(size * 0.16), head_cy - int(size * 0.07)),
                (cx - int(size * 0.14), head_cy - int(size * 0.21)),
                (cx - int(size * 0.05), head_cy - int(size * 0.13)),
            ],
            fill=(24, 23, 23, 255),
        )
        draw.polygon(
            [
                (cx + int(size * 0.16), head_cy - int(size * 0.07)),
                (cx + int(size * 0.14), head_cy - int(size * 0.21)),
                (cx + int(size * 0.05), head_cy - int(size * 0.13)),
            ],
            fill=(24, 23, 23, 255),
        )
        torso_rx, torso_ry = int(size * 0.11), int(size * 0.16)
        torso_cy = cy + int(size * 0.20)
        draw.ellipse(
            [cx - torso_rx, torso_cy - torso_ry, cx + torso_rx, torso_cy + torso_ry],
            fill=(24, 23, 23, 255),
        )

    elif mode == "linkedin":
        # LinkedIn blue badge with bold 'in'
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(10, 102, 194, 255),
        )
        font = _load_font(int(size * 0.46))
        bbox = draw.textbbox((0, 0), "in", font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.text(
            ((size - tw) / 2 - bbox[0], (size - th) / 2 - bbox[1] - int(size * 0.02)),
            "in",
            fill=(255, 255, 255, 255),
            font=font,
        )

    elif mode == "vcard":
        # Slate/indigo contact card badge with person silhouette
        draw.rounded_rectangle(
            [pad, pad, size - pad, size - pad],
            radius=radius,
            fill=(30, 41, 59, 255),
        )
        cx = size // 2
        head_r = int(size * 0.14)
        head_cy = int(size * 0.36)
        draw.ellipse(
            [cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r],
            fill=(255, 255, 255, 255),
        )
        # Shoulders arc/rounded box
        sh_left, sh_right = int(size * 0.24), int(size * 0.76)
        sh_top, sh_bottom = int(size * 0.56), int(size * 0.80)
        draw.pieslice(
            [sh_left, sh_top, sh_right, sh_bottom + int(size * 0.20)],
            start=180,
            end=360,
            fill=(255, 255, 255, 255),
        )

    return img


def fetch_logo_from_url(url: str, timeout: int = 8) -> Image.Image:
    """Fetch logo from url."""
    if urlsplit(url).scheme not in {"http", "https"}:
        raise ValueError("Logo URL must use HTTP or HTTPS.")
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 QRGenerator/1.0"})
    with urlopen(req, timeout=timeout) as resp:
        data = resp.read(MAX_LOGO_BYTES + 1)
    if len(data) > MAX_LOGO_BYTES:
        raise ValueError("Logo exceeds the download size limit.")
    with Image.open(io.BytesIO(data)) as img:
        return checked_logo(img)


def checked_logo(img: Image.Image) -> Image.Image:
    """Limit decoded image dimensions before loading pixel data."""
    if img.width * img.height > MAX_LOGO_PIXELS:
        raise ValueError("Logo exceeds the pixel limit.")
    return img.convert("RGBA")


def resolve_single_logo(
    custom_logo_arg: Path | None = None, *, interactive: bool = True
) -> Image.Image | None:
    """Resolve single logo."""
    if custom_logo_arg is not None:
        if custom_logo_arg.exists():
            with Image.open(custom_logo_arg) as img:
                return checked_logo(img)
        print(f"Warning: Specified logo '{custom_logo_arg}' not found.")

    if DEFAULT_LOGO_PATH.exists():
        print(f"Using local logo: {DEFAULT_LOGO_PATH.name}")
        with Image.open(DEFAULT_LOGO_PATH) as img:
            return checked_logo(img)

    if not interactive:
        return None
    print(f"No '{DEFAULT_LOGO_PATH.name}' found in the project directory.")
    logo_url = input("Enter logo image URL (or press Enter to skip logo): ").strip()
    if not logo_url:
        return None

    try:
        return fetch_logo_from_url(logo_url)
    except Exception as exc:
        print(f"Warning: Could not download logo ({exc}). Generating QR without logo.")
        return None
