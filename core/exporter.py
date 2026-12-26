# =============================================================================
# Project     : QR Studio
# File        : core/exporter.py
# Description : Safe output filename utilities.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Safe output filename utilities."""

import re


def sanitize_filename(name: str) -> str:
    """Sanitize filename."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name.strip()).strip("._")
    return cleaned[:60] if cleaned else "qr_item"
