# =============================================================================
# Project     : QR Studio
# File        : tests/test_cli.py
# Description : CLI and QR decoding regression tests.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""End-to-end CLI and QR decoding regression tests."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import openpyxl


class CLITests(unittest.TestCase):
    def run_cli(self, mode, data, *extra, expected=None, success=True):
        with tempfile.TemporaryDirectory() as directory:
            env = dict(os.environ, QR_WIFI_PASSWORD="fictional")
            result = subprocess.run(
                [
                    sys.executable,
                    "main.py",
                    "--mode",
                    mode,
                    "--data",
                    data,
                    "--output",
                    directory,
                    *extra,
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                env=env,
                timeout=20,
                check=False,
            )
            self.assertEqual(result.returncode == 0, success, result.stderr)
            files = list(Path(directory).rglob("*.png"))
            if expected is not None:
                decoded = [
                    cv2.QRCodeDetector().detectAndDecode(cv2.imread(str(p)))[0]
                    for p in files
                ]
                self.assertCountEqual(decoded, expected)
            if not success:
                self.assertFalse(files)

    def test_text(self):
        self.run_cli("text", "https://example.com", expected=["https://example.com"])

    def test_wifi(self):
        self.run_cli(
            "wifi", "Demo", expected=["WIFI:T:WPA;S:Demo;P:fictional;H:false;;"]
        )

    def test_whatsapp(self):
        self.run_cli("whatsapp", "96550000000", expected=["https://wa.me/96550000000"])

    def test_email(self):
        self.run_cli("email", "a@example.com", expected=["mailto:a@example.com"])

    def test_github(self):
        self.run_cli("github", "example", expected=["https://github.com/example"])

    def test_linkedin(self):
        self.run_cli(
            "linkedin", "example", expected=["https://www.linkedin.com/in/example"]
        )

    def test_vcard(self):
        from modules.vcard import build_vcard_payload

        self.run_cli(
            "vcard", "Demo Person", expected=[build_vcard_payload("Demo Person")]
        )

    def test_excel(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "demo.xlsx"
            wb = openpyxl.Workbook()
            wb.active.append(["URL", "Name"])
            wb.active.append(["https://example.com", "one"])
            wb.active.append(["https://example.org", "two"])
            wb.save(path)
            wb.close()
            self.run_cli(
                "excel",
                str(path),
                expected=["https://example.com", "https://example.org"],
            )

    def test_invalid_email(self):
        self.run_cli("email", "invalid", success=False)

    def test_missing_workbook(self):
        self.run_cli("excel", "missing.xlsx", success=False)
