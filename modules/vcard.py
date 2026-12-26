# =============================================================================
# Project     : QR Studio
# File        : modules/vcard.py
# Description : Vcard payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Vcard payload construction and CLI handler."""

from pathlib import Path

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import require_text, validate_email, validate_phone


def _escape_vcard_value(value: str) -> str:
    """escape vcard value."""
    return (
        value.replace("\r\n", "\n")
        .replace("\r", "\n")
        .replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace("\n", "\\n")
    )


def build_vcard_payload(
    full_name: str, phone: str = "", email: str = "", company: str = ""
) -> str:
    """Build the QR payload independently of the command line."""
    require_text(full_name)
    if email:
        email = validate_email(email)
    if phone:
        validate_phone(phone)
    parts = full_name.split()
    first_name = parts[0]
    last_name = " ".join(parts[1:]) if len(parts) > 1 else ""

    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{_escape_vcard_value(last_name)};{_escape_vcard_value(first_name)};;;",
        f"FN:{_escape_vcard_value(full_name)}",
    ]
    if company:
        lines.append(f"ORG:{_escape_vcard_value(company)}")
    if phone:
        lines.append(f"TEL;TYPE=CELL,VOICE:{_escape_vcard_value(phone)}")
    if email:
        lines.append(f"EMAIL;TYPE=INTERNET:{_escape_vcard_value(email)}")
    lines.append("END:VCARD")

    vcard_payload = "\r\n".join(lines) + "\r\n"
    return vcard_payload


def handle_vcard_qr(output_dir: Path) -> None:
    """Handle vcard qr."""
    full_name = input("Full Name: ").strip()
    if not full_name:
        print("Name cannot be empty.")
        return

    phone = input("Phone Number (optional): ").strip()
    email = input("Email Address (optional): ").strip()
    company = input("Company / Organization (optional): ").strip()

    vcard_payload = build_vcard_payload(full_name, phone, email, company)
    vcard_logo = build_builtin_icon("vcard")
    saved = generate_qr(
        vcard_payload,
        output_dir,
        logo_img=vcard_logo,
        filename_prefix=f"vcard_{full_name}",
    )
    print(f"Saved: {saved}")
