# =============================================================================
# Project     : QR Studio
# File        : modules/url_text.py
# Description : Single text or URL QR workflow.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Single text or URL QR workflow."""

from pathlib import Path

from core.generator import generate_qr
from core.logo_manager import resolve_single_logo


def handle_single_qr(output_dir: Path, custom_logo_arg: Path | None = None) -> None:
    """Handle single qr."""
    data = input("Enter link or text: ").strip()
    if not data:
        print("Input cannot be empty.")
        return
    logo = resolve_single_logo(custom_logo_arg)
    saved = generate_qr(data, output_dir, logo_img=logo, filename_prefix="single_qr")
    print(f"Saved: {saved}")
