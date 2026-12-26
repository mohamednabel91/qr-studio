# =============================================================================
# Project     : QR Studio
# File        : tests/test_validation.py
# Description : Validation and reliability regression tests.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Exercise invalid inputs and output reliability."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from core.generator import generate_qr
from core.logo_manager import checked_logo, fetch_logo_from_url
from core.validators import validate_email, validate_phone, validate_social
from modules.vcard import build_vcard_payload
from modules.wifi import build_wifi_payload


class ValidationTests(unittest.TestCase):
    def test_phone(self):
        self.assertEqual(validate_phone("+965 5000 0000"), "96550000000")
        for value in ("abc1234567", "123", "0123456789"):
            with self.assertRaises(ValueError):
                validate_phone(value)

    def test_email(self):
        with self.assertRaises(ValueError):
            validate_email("a@b")

    def test_social(self):
        with self.assertRaises(ValueError):
            validate_social("https://github.com.example.org/user", "github.com")

    def test_wifi(self):
        with self.assertRaises(ValueError):
            build_wifi_payload("Demo", "WPA", "", "false")
        self.assertIn("P:;", build_wifi_payload("Demo", "nopass", "secret", "false"))

    def test_vcard(self):
        with self.assertRaises(ValueError):
            build_vcard_payload(" ")
        self.assertIn("Demo\\nPerson", build_vcard_payload("Demo\rPerson"))

    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as directory:
            a = generate_qr("demo", Path(directory))
            b = generate_qr("demo", Path(directory))
            self.assertNotEqual(a, b)
            self.assertTrue(a.exists() and b.exists())

    def test_empty(self):
        with tempfile.TemporaryDirectory() as directory, self.assertRaises(ValueError):
            generate_qr(" ", Path(directory))

    def test_logo_scheme(self):
        with self.assertRaises(ValueError):
            fetch_logo_from_url("file:///example.png")

    def test_logo_limit(self):
        with (
            patch("core.logo_manager.MAX_LOGO_PIXELS", 10),
            self.assertRaises(ValueError),
        ):
            checked_logo(Image.new("RGB", (4, 4)))

    def test_download_limit(self):
        with (
            patch("core.logo_manager.MAX_LOGO_BYTES", 4),
            patch("core.logo_manager.urlopen") as request,
        ):
            request.return_value.__enter__.return_value.read.return_value = b"12345"
            with self.assertRaises(ValueError):
                fetch_logo_from_url("https://example.com/logo.png")
