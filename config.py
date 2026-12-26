# =============================================================================
# Project     : QR Studio
# File        : config.py
# Description : Central paths and default settings.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Central paths and default settings."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_OUTPUT_DIR = BASE_DIR / "output_qrs"
DEFAULT_LOGO_PATH = BASE_DIR / "logo.png"

# Resource limits for custom logos.
MAX_LOGO_BYTES = 5 * 1024 * 1024
MAX_LOGO_PIXELS = 16_000_000

# Version shown in the window title, footer and About window.
APP_VERSION = "1.2.2"
