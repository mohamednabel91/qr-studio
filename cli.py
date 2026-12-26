# =============================================================================
# Project     : QR Studio
# File        : cli.py
# Description : Non-interactive command-line workflows.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Non-interactive command-line workflows."""

import argparse
import os
from pathlib import Path

from config import DEFAULT_OUTPUT_DIR
from core.generator import generate_qr
from core.logo_manager import build_builtin_icon, resolve_single_logo
from modules.batch_excel import generate_batch
from modules.email import build_email_payload
from modules.github import build_github_payload
from modules.linkedin import build_linkedin_payload
from modules.vcard import build_vcard_payload
from modules.whatsapp import build_whatsapp_payload
from modules.wifi import build_wifi_payload


def run_cli(argv: list[str]) -> int:
    """Parse a mode and generate QR files without interactive prompts."""
    parser = argparse.ArgumentParser(description="QR Studio direct generation")
    parser.add_argument(
        "--mode",
        required=True,
        choices=[
            "text",
            "wifi",
            "whatsapp",
            "email",
            "github",
            "linkedin",
            "vcard",
            "excel",
        ],
    )
    parser.add_argument(
        "--data",
        required=True,
        help="Text, SSID, phone, email, profile, name or workbook path",
    )
    parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("-i", "--logo", type=Path)
    parser.add_argument("--no-logo", action="store_true")
    parser.add_argument("--security", choices=["WPA", "WEP", "nopass"], default="WPA")
    parser.add_argument("--hidden", action="store_true")
    parser.add_argument("--message", default="")
    parser.add_argument("--subject", default="")
    parser.add_argument("--phone", default="")
    parser.add_argument("--email", default="")
    parser.add_argument("--company", default="")
    args = parser.parse_args(argv)
    try:
        if args.mode == "excel":
            if args.logo or args.no_logo:
                raise ValueError("Excel mode uses its built-in logo.")
            count, failed, _ = generate_batch(Path(args.data), args.output)
            return int(failed > 0 or count == 0)
        if args.mode == "wifi":
            # Avoid exposing passwords in command-line arguments and shell history.
            payload = build_wifi_payload(
                args.data,
                args.security,
                os.environ.get("QR_WIFI_PASSWORD", ""),
                str(args.hidden).lower(),
            )
        elif args.mode == "whatsapp":
            payload = build_whatsapp_payload(args.data, args.message)
        elif args.mode == "email":
            payload = build_email_payload(args.data, args.subject, args.message)
        elif args.mode == "github":
            payload = build_github_payload(args.data)[0]
        elif args.mode == "linkedin":
            payload = build_linkedin_payload(args.data)[0]
        elif args.mode == "vcard":
            payload = build_vcard_payload(
                args.data, args.phone, args.email, args.company
            )
        else:
            payload = args.data
        if args.logo and args.no_logo:
            raise ValueError("Choose either --logo or --no-logo.")
        if args.logo and not args.logo.is_file():
            raise ValueError("Custom logo file not found.")
        logo = (
            None
            if args.no_logo
            else (
                resolve_single_logo(args.logo, interactive=False)
                if args.logo or args.mode == "text"
                else build_builtin_icon(args.mode)
            )
        )
        print(f"Saved: {generate_qr(payload, args.output, logo, args.mode)}")
        if args.mode == "wifi":
            print("Privacy warning: This QR contains network credentials.")
        return 0
    except Exception as exc:
        parser.exit(1, f"Error: {type(exc).__name__}: {exc}\n")
