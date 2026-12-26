# =============================================================================
# Project     : QR Studio
# File        : modules/whatsapp.py
# Description : Whatsapp payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Whatsapp payload construction and CLI handler."""

from pathlib import Path
from urllib.parse import quote

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import validate_phone


def build_whatsapp_payload(digits: str, message: str = "") -> str:
    """Build the QR payload independently of the command line."""
    digits = validate_phone(digits)
    wa_url = f"https://wa.me/{digits}"
    if message:
        wa_url += f"?text={quote(message)}"
    return wa_url


def handle_whatsapp_qr(output_dir: Path) -> None:
    """Handle whatsapp qr."""
    raw_phone = input("Phone number with country code (e.g. 96550000000): ").strip()
    digits = validate_phone(raw_phone)
    if not digits:
        print("Valid phone number is required.")
        return

    message = input("Pre-filled message (optional): ").strip()
    wa_url = build_whatsapp_payload(digits, message)
    wa_logo = build_builtin_icon("whatsapp")
    saved = generate_qr(
        wa_url,
        output_dir,
        logo_img=wa_logo,
        filename_prefix=f"whatsapp_{digits}",
    )
    print(f"Saved: {saved}")
