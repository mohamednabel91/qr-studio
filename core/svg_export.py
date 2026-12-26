# =============================================================================
# Project     : QR Studio
# File        : svg_export.py
# Description : Lossless SVG export of the rendered QR, including its optional logo.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Lossless SVG export of the rendered QR, including its optional logo."""

from base64 import b64encode
from io import BytesIO


def save_svg(image, path):
    # Preserve the exact preview, including custom raster logos.
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    encoded = b64encode(buffer.getvalue()).decode("ascii")
    w, h = image.size
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" xlink:href="data:image/png;base64,{encoded}"/></svg>',
        encoding="utf-8",
    )
