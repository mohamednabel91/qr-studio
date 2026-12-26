# =============================================================================
# Project     : QR Studio
# File        : test_roundtrip.py
# Description : Round-trip tests: generated QR codes decode back to their payload.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Round-trip tests: generated QR codes decode back to their payload."""

import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from core.generator import render_qr
from core.svg_export import save_svg
from modules import email, github, linkedin, vcard, whatsapp, wifi


class RoundTripTests(unittest.TestCase):
    def test_payloads(self):
        payloads = [
            "https://example.com",
            wifi.build_wifi_payload("Demo", "WPA", "fictional", "false"),
            whatsapp.build_whatsapp_payload("96550000000", "Hello"),
            email.build_email_payload("demo@example.com", "Hi"),
            github.build_github_payload("example/repo")[0],
            linkedin.build_linkedin_payload("company/example")[0],
            vcard.build_vcard_payload("Demo Person"),
        ]
        for data in payloads:
            with self.subTest(data=data):
                image = render_qr(data, resolution=512)
                self.assertEqual(
                    cv2.QRCodeDetector().detectAndDecode(np.array(image))[0], data
                )

    def test_customization(self):
        for size in (512, 1024, 2048):
            with self.subTest(size=size):
                image = render_qr(
                    "Demo QR",
                    Image.new("RGB", (40, 40), "navy"),
                    foreground="DarkGreen",
                    background="Ivory",
                    resolution=size,
                )
                self.assertEqual(image.size, (size, size))
                self.assertEqual(
                    cv2.QRCodeDetector().detectAndDecode(np.array(image))[0], "Demo QR"
                )

    def test_svg(self):
        import xml.etree.ElementTree as ET
        from base64 import b64decode
        from io import BytesIO

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "qr.svg"
            image = render_qr("Demo")
            save_svg(image, path)
            node = ET.parse(path).getroot()[0]
            decoded = Image.open(
                BytesIO(
                    b64decode(
                        node.attrib["{http://www.w3.org/1999/xlink}href"].split(",")[1]
                    )
                )
            )
            self.assertEqual(decoded.tobytes(), image.tobytes())
