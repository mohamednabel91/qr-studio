# =============================================================================
# Project     : QR Studio
# File        : modules/email.py
# Description : Email payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Email payload construction and CLI handler."""

from pathlib import Path
from urllib.parse import quote

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import validate_email


def build_email_payload(recipient: str, subject: str = "", body: str = "") -> str:
    """Build the QR payload independently of the command line."""
    recipient = validate_email(recipient)
    params = []
    if subject:
        params.append(f"subject={quote(subject)}")
    if body:
        params.append(f"body={quote(body)}")

    mailto_url = f"mailto:{quote(recipient, safe='@.')}"
    if params:
        mailto_url += "?" + "&".join(params)
    return mailto_url


def handle_email_qr(output_dir: Path) -> None:
    """Handle email qr."""
    recipient = input("Recipient Email: ").strip()
    if not recipient or "@" not in recipient:
        print("Please enter a valid email address.")
        return

    subject = input("Subject (optional): ").strip()
    body = input("Body message (optional): ").strip()

    mailto_url = build_email_payload(recipient, subject, body)
    email_logo = build_builtin_icon("email")
    saved = generate_qr(
        mailto_url,
        output_dir,
        logo_img=email_logo,
        filename_prefix=f"email_{recipient.split('@')[0]}",
    )
    print(f"Saved: {saved}")
