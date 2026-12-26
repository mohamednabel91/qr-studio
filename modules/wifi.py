# =============================================================================
# Project     : QR Studio
# File        : modules/wifi.py
# Description : Wifi payload construction and CLI handler.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Wifi payload construction and CLI handler."""

from getpass import getpass
from pathlib import Path

from core.generator import generate_qr
from core.logo_manager import build_builtin_icon
from core.validators import require_text


def _escape_wifi_field(value: str) -> str:
    """escape wifi field."""
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace(":", "\\:")
    )


def build_wifi_payload(
    ssid: str, security: str, password: str, hidden_flag: str
) -> str:
    """Build the QR payload independently of the command line."""
    require_text(ssid)
    if security not in {"WPA", "WEP", "nopass"}:
        raise ValueError("Unsupported Wi-Fi security type.")
    if hidden_flag not in {"true", "false"}:
        raise ValueError("Invalid hidden network flag.")
    if security != "nopass" and not password:
        raise ValueError("Password is required for secured networks.")
    if security == "nopass":
        password = ""
    wifi_payload = (
        f"WIFI:T:{security};"
        f"S:{_escape_wifi_field(ssid)};"
        f"P:{_escape_wifi_field(password)};"
        f"H:{hidden_flag};;"
    )
    return wifi_payload


def handle_wifi_qr(output_dir: Path) -> None:
    """Handle wifi qr."""
    ssid = input("WiFi Network Name (SSID): ").strip()
    if not ssid:
        print("SSID cannot be empty.")
        return
    security = (
        input("Security type [WPA / WEP / nopass] (default: WPA): ").strip().upper()
        or "WPA"
    )
    if security not in {"WPA", "WEP", "NOPASS"}:
        raise ValueError("Unsupported Wi-Fi security type.")
    if security == "NOPASS":
        security = "nopass"

    password = ""
    if security != "nopass":
        password = getpass("WiFi Password: ")

    hidden_raw = input("Hidden network? [y/N]: ").strip().lower()
    hidden_flag = "true" if hidden_raw == "y" else "false"

    wifi_payload = build_wifi_payload(ssid, security, password, hidden_flag)
    wifi_logo = build_builtin_icon("wifi")
    saved = generate_qr(
        wifi_payload,
        output_dir,
        logo_img=wifi_logo,
        filename_prefix="wifi",
    )
    print(f"Saved: {saved}")
    print("Privacy warning: This QR contains network credentials. Share carefully.")
