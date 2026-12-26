# =============================================================================
# Project     : QR Studio
# File        : main.py
# Description : Application entry point and command-line routing.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Application entry point and command-line routing."""

import argparse
import sys
from pathlib import Path

from cli import run_cli
from config import DEFAULT_OUTPUT_DIR
from core.generator import generate_qr
from core.logo_manager import resolve_single_logo
from modules.batch_excel import handle_batch_excel
from modules.email import handle_email_qr
from modules.github import handle_github_qr
from modules.linkedin import handle_linkedin_qr
from modules.url_text import handle_single_qr
from modules.vcard import handle_vcard_qr
from modules.whatsapp import handle_whatsapp_qr
from modules.wifi import handle_wifi_qr


def parse_args() -> argparse.Namespace:
    """Parse args."""
    parser = argparse.ArgumentParser(
        description="Multi-mode QR Code Generator with built-in & custom logos."
    )
    parser.add_argument(
        "-l",
        "--link",
        type=str,
        default=None,
        help="Quick single-link QR generation without interactive menu.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for generated QR images (default: ./output_qrs).",
    )
    parser.add_argument(
        "-i",
        "--logo",
        type=Path,
        default=None,
        help="Custom logo path for Single QR mode (default: logo.png next to script).",
    )
    return parser.parse_args()


def print_menu() -> None:
    """Print menu."""
    print("\n=== QR Code Suite ===")
    print("[1] Single QR     (Local logo.png or Logo URL)")
    print("[2] Batch Excel   (Built-in Excel logo)")
    print("[3] WiFi QR       (Built-in WiFi logo)")
    print("[4] WhatsApp QR   (Built-in WhatsApp logo)")
    print("[5] Email QR      (Built-in Email logo)")
    print("[6] GitHub QR     (Built-in GitHub logo)")
    print("[7] LinkedIn QR   (Built-in LinkedIn logo)")
    print("[8] vCard QR      (Built-in Contact logo)")
    print("[0] Exit")


def main() -> int | None:
    """Main."""
    if any(arg == "--mode" or arg.startswith("--mode=") for arg in sys.argv[1:]):
        return run_cli(sys.argv[1:])
    args = parse_args()

    if args.link is not None:
        cleaned = args.link.strip()
        if not cleaned:
            print("Please enter a valid link.")
            return
        logo = resolve_single_logo(args.logo, interactive=False)
        saved = generate_qr(
            cleaned, args.output, logo_img=logo, filename_prefix="single_qr"
        )
        print(f"Saved: {saved}")
        return

    while True:
        print_menu()
        choice = input("Select an option: ").strip()

        if choice in {"0", "exit", "quit", "q"}:
            print("Done.")
            break

        try:
            if choice == "1":
                handle_single_qr(args.output, args.logo)
            elif choice == "2":
                handle_batch_excel(args.output)
            elif choice == "3":
                handle_wifi_qr(args.output)
            elif choice == "4":
                handle_whatsapp_qr(args.output)
            elif choice == "5":
                handle_email_qr(args.output)
            elif choice == "6":
                handle_github_qr(args.output)
            elif choice == "7":
                handle_linkedin_qr(args.output)
            elif choice == "8":
                handle_vcard_qr(args.output)
            else:
                print("Invalid choice. Please select from 0 to 8.")
        except Exception as exc:
            print(f"Error: {exc}")


if __name__ == "__main__":
    sys.exit(main())
