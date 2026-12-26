# =============================================================================
# Project     : QR Studio
# File        : tests/test_workflows.py
# Description : Regression smoke tests for original QR workflows.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Regression smoke tests for original QR workflows."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import openpyxl
from PIL import Image

from modules import (
    batch_excel,
    email,
    github,
    linkedin,
    url_text,
    vcard,
    whatsapp,
    wifi,
)


class WorkflowTests(unittest.TestCase):
    """Exercise each original workflow using fictional inputs."""

    def run_mode(self, handler, inputs, count=1):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            with patch("builtins.input", side_effect=inputs):
                handler(path)
            files = list(path.rglob("*.png"))
            self.assertEqual(len(files), count)
            for file in files:
                with Image.open(file) as image:
                    image.verify()

    def test_wifi(self):
        with patch("modules.wifi.getpass", return_value="fictional"):
            self.run_mode(wifi.handle_wifi_qr, ["Demo", "WPA", "n"])
        self.assertEqual(
            wifi.build_wifi_payload("a;b", "WPA", "p", "false"),
            "WIFI:T:WPA;S:a\\;b;P:p;H:false;;",
        )

    def test_whatsapp(self):
        self.run_mode(whatsapp.handle_whatsapp_qr, ["96550000000", "Hello world"])
        self.assertEqual(
            whatsapp.build_whatsapp_payload("96550000000", "a b"),
            "https://wa.me/96550000000?text=a%20b",
        )

    def test_email(self):
        self.run_mode(email.handle_email_qr, ["demo@example.com", "Hi", "Test"])
        self.assertEqual(
            email.build_email_payload("a@example.com", "Hi"),
            "mailto:a@example.com?subject=Hi",
        )

    def test_github(self):
        self.run_mode(github.handle_github_qr, ["example/repo"])
        self.assertEqual(
            github.build_github_payload("example/repo")[0],
            "https://github.com/example/repo",
        )

    def test_linkedin(self):
        self.run_mode(linkedin.handle_linkedin_qr, ["company/example"])
        self.assertEqual(
            linkedin.build_linkedin_payload("company/example")[0],
            "https://www.linkedin.com/company/example",
        )

    def test_vcard(self):
        self.run_mode(vcard.handle_vcard_qr, ["Demo Person", "", "", ""])
        self.assertIn("FN:Demo Person", vcard.build_vcard_payload("Demo Person"))

    def test_single(self):
        with patch("modules.url_text.resolve_single_logo", return_value=None):
            self.run_mode(url_text.handle_single_qr, ["https://example.com"])

    def test_excel(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "demo.xlsx"
            workbook = openpyxl.Workbook()
            workbook.active.append(["URL", "Name"])
            workbook.active.append(["https://example.com", "one"])
            workbook.active.append(["https://example.org", "two"])
            workbook.save(file)
            workbook.close()
            self.run_mode(batch_excel.handle_batch_excel, [str(file)], 2)


if __name__ == "__main__":
    unittest.main()
