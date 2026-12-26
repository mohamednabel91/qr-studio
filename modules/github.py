# =============================================================================
# Project     : QR Studio
# File        : modules/github.py
# Description : Github payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Github payload construction and CLI handler."""

from pathlib import Path
from urllib.parse import urlparse

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import validate_social


def build_github_payload(user_or_url: str) -> tuple[str, str]:
    """Build the QR payload independently of the command line."""
    user_or_url = validate_social(user_or_url, "github.com")
    if user_or_url.startswith(("http://", "https://")):
        gh_url = user_or_url
        parsed_name = urlparse(gh_url).path.strip("/").replace("/", "_") or "profile"
    else:
        clean_handle = user_or_url.lstrip("@").strip("/")
        gh_url = f"https://github.com/{clean_handle}"
        parsed_name = clean_handle.replace("/", "_")
    return gh_url, parsed_name


def handle_github_qr(output_dir: Path) -> None:
    """Handle github qr."""
    user_or_url = input("GitHub username or full URL (e.g. mohamednabel91): ").strip()
    if not user_or_url:
        print("GitHub username or URL cannot be empty.")
        return

    gh_url, parsed_name = build_github_payload(user_or_url)
    gh_logo = build_builtin_icon("github")
    saved = generate_qr(
        gh_url,
        output_dir,
        logo_img=gh_logo,
        filename_prefix=f"github_{parsed_name}",
    )
    print(f"Saved: {saved}")
