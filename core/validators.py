# =============================================================================
# Project     : QR Studio
# File        : core/validators.py
# Description : Shared input validation.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Validate user input before constructing QR payloads."""

import re
from urllib.parse import urlsplit


def require_text(value: str) -> str:
    """Reject empty or whitespace-only input."""
    if not value.strip():
        raise ValueError("Input cannot be empty.")
    return value


def validate_phone(value: str) -> str:
    """Normalize an international number and check its basic format."""
    if not re.fullmatch(r"\+?[0-9 ()-]+", value.strip()):
        raise ValueError("Invalid phone number format.")
    digits = re.sub(r"[^0-9]", "", value)
    if not re.fullmatch(r"[1-9][0-9]{6,14}", digits):
        raise ValueError("Use a country code and 7 to 15 digits.")
    return digits


def validate_email(value: str) -> str:
    """Check basic email syntax, not mailbox existence."""
    value = value.strip()
    if not re.fullmatch(
        r"[A-Za-z0-9.!#$%&'*+/=_`{|}~^-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", value
    ):
        raise ValueError("Invalid email address.")
    return value


def validate_social(value: str, domain: str) -> str:
    """Accept a platform URL or a simple profile/repository path."""
    value = require_text(value).strip()
    if "://" in value:
        parsed = urlsplit(value)
        if (
            parsed.scheme not in {"http", "https"}
            or parsed.hostname not in {domain, "www." + domain}
            or parsed.username
            or parsed.password
            or not parsed.path.strip("/")
            or any(c.isspace() for c in value)
        ):
            raise ValueError("Enter a valid platform URL.")
    elif not re.fullmatch(r"@?[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*/?", value):
        raise ValueError("Invalid profile or repository path.")
    return value
