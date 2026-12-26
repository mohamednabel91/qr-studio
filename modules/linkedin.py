# =============================================================================
# Project     : QR Studio
# File        : modules/linkedin.py
# Description : Linkedin payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Linkedin payload construction and CLI handler."""

from pathlib import Path
from urllib.parse import urlparse

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import validate_social


def build_linkedin_payload(slug_or_url: str) -> tuple[str, str]:
    """Build the QR payload independently of the command line."""
    slug_or_url = validate_social(slug_or_url, "linkedin.com")
    if slug_or_url.startswith(("http://", "https://")):
        li_url = slug_or_url
        parsed_name = urlparse(li_url).path.strip("/").replace("/", "_") or "profile"
    else:
        cleaned = slug_or_url.lstrip("/")
        if cleaned.startswith(("in/", "company/")):
            li_url = f"https://www.linkedin.com/{cleaned}"
        else:
            li_url = f"https://www.linkedin.com/in/{cleaned}"
        parsed_name = cleaned.replace("/", "_")
    return li_url, parsed_name


def handle_linkedin_qr(output_dir: Path) -> None:
    """Handle linkedin qr."""
    slug_or_url = input(
        "LinkedIn profile/company slug or full URL (e.g. in/username): "
    ).strip()
    if not slug_or_url:
        print("LinkedIn profile or URL cannot be empty.")
        return

    li_url, parsed_name = build_linkedin_payload(slug_or_url)
    li_logo = build_builtin_icon("linkedin")
    saved = generate_qr(
        li_url,
        output_dir,
        logo_img=li_logo,
        filename_prefix=f"linkedin_{parsed_name}",
    )
    print(f"Saved: {saved}")
