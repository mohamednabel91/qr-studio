# =============================================================================
# Project     : QR Studio
# File        : test_qr_readback.py
# Description : Test exact QR read-back and desktop export decisions.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test exact QR read-back and desktop export decisions."""

import base64
import importlib.util
import io
import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import cv2
from PIL import Image

from core.generator import render_qr
from core.qr_readback import ReadbackResult, check_qr_readback
from modules.vcard import build_vcard_payload
from modules.wifi import build_wifi_payload

if importlib.util.find_spec("PySide6") is None:
    gui = None
else:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    import gui


class ReadbackTests(unittest.TestCase):
    def test_reader_precedence(self):
        failure = cv2.error("synthetic failure")
        cases = (
            ("wanted", failure, ReadbackResult.PRIMARY_MATCH),
            ("wrong", "wanted", ReadbackResult.FALLBACK_MATCH),
            (failure, "wanted", ReadbackResult.FALLBACK_MATCH),
            ("wrong", "", ReadbackResult.MISMATCH),
            ("", "wrong", ReadbackResult.MISMATCH),
            ("wrong", failure, ReadbackResult.MISMATCH),
            (failure, "", ReadbackResult.UNREADABLE),
            ("", failure, ReadbackResult.UNREADABLE),
            (failure, failure, ReadbackResult.UNAVAILABLE),
        )
        for primary, fallback, expected in cases:
            with (
                self.subTest(
                    result=expected, primary_is_error=isinstance(primary, Exception)
                ),
                patch.object(cv2, "QRCodeDetector") as first,
                patch.object(cv2, "QRCodeDetectorAruco", create=True) as second,
            ):
                for reader, outcome in ((first, primary), (second, fallback)):
                    decode = reader.return_value.detectAndDecode
                    if isinstance(outcome, Exception):
                        decode.side_effect = outcome
                    else:
                        decode.return_value = (outcome, None, None)
                self.assertIs(
                    check_qr_readback(Image.new("RGB", (4, 4)), "wanted"), expected
                )
                first.assert_called_once()
                if expected is ReadbackResult.PRIMARY_MATCH:
                    second.assert_not_called()
                else:
                    second.assert_called_once()

    def test_missing_dependencies_and_reader(self):
        for name in ("cv2", "numpy"):
            with self.subTest(name=name), patch.dict("sys.modules", {name: None}):
                self.assertIs(
                    check_qr_readback(Image.new("RGB", (4, 4)), "wanted"),
                    ReadbackResult.UNAVAILABLE,
                )
        with patch.object(
            cv2, "QRCodeDetectorAruco", side_effect=AttributeError, create=True
        ):
            self.assertIs(
                check_qr_readback(Image.new("RGB", (40, 40)), "wanted"),
                ReadbackResult.UNREADABLE,
            )

    def test_exact_rendered_payloads(self):
        payloads = (
            "  \u0645\u0631\u062d\u0628\u0627 caf\u00e9 \U0001f642  ",
            build_wifi_payload("Demo;Net", "WPA", "fictional:demo", "false"),
            build_vcard_payload("Demo; Person", company="Example, Inc."),
        )
        for index, payload in enumerate(payloads):
            with self.subTest(fixture=index):
                image = render_qr(
                    payload, foreground="Navy", background="Ivory", resolution=512
                )
                self.assertIn(
                    check_qr_readback(image, payload),
                    (ReadbackResult.PRIMARY_MATCH, ReadbackResult.FALLBACK_MATCH),
                )
                self.assertIs(
                    check_qr_readback(image, payload + " "), ReadbackResult.MISMATCH
                )


@unittest.skipIf(gui is None, "PySide6 is not installed")
class DesktopExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = gui.QApplication.instance() or gui.QApplication([])

    def setUp(self):
        self.studio = gui.Studio()
        self.addCleanup(self.studio.close)
        self.studio.inputs[0].setText("  Demo  ")
        self.studio.run()

    def test_export_checks_original_pixels_before_dialog_for_both_formats(self):
        def select(*args):
            check.assert_called_once_with(image, "  Demo  ")
            return str(base), filters[suffix]

        filters = {".png": "PNG (*.png)", ".svg": "SVG (*.svg)"}
        image = self.studio.image
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder) / "qr"
            for suffix in filters:
                with (
                    self.subTest(suffix=suffix),
                    patch.object(
                        gui,
                        "check_qr_readback",
                        return_value=ReadbackResult.FALLBACK_MATCH,
                    ) as check,
                    patch.object(
                        gui.QFileDialog, "getSaveFileName", side_effect=select
                    ),
                ):
                    self.studio.save()
                    path = base.with_suffix(suffix)
                    if suffix == ".svg":
                        node = ET.parse(path).getroot()[0]
                        uri = node.attrib["{http://www.w3.org/1999/xlink}href"]
                        source = io.BytesIO(base64.b64decode(uri.partition(",")[2]))
                    else:
                        source = path
                    with Image.open(source) as exported:
                        self.assertEqual(exported.size, image.size)
                        self.assertEqual(exported.tobytes(), image.tobytes())

    def test_mismatch_blocks_save_and_override(self):
        with (
            patch.object(
                gui, "check_qr_readback", return_value=ReadbackResult.MISMATCH
            ),
            patch.object(gui.QMessageBox, "warning") as warning,
            patch.object(self.studio, "_confirm_unverified_export") as confirm,
            patch.object(gui.QFileDialog, "getSaveFileName") as save,
        ):
            self.studio.save()
        warning.assert_called_once()
        confirm.assert_not_called()
        save.assert_not_called()

    def test_warning_cancel_and_override_are_per_attempt(self):
        for result in (ReadbackResult.UNREADABLE, ReadbackResult.UNAVAILABLE):
            with (
                self.subTest(result=result),
                patch.object(gui, "check_qr_readback", return_value=result) as check,
                patch.object(gui, "QMessageBox") as warning,
                patch.object(
                    gui.QFileDialog, "getSaveFileName", return_value=("", "")
                ) as save,
            ):
                box = warning.return_value
                cancel, export = object(), object()
                box.addButton.side_effect = (cancel, export) * 3
                box.clickedButton.side_effect = (cancel, export, None)
                self.studio.save()
                save.assert_not_called()
                self.studio.save()
                self.studio.save()
                save.assert_called_once()
                self.assertEqual(check.call_count, 3)
                box.setDefaultButton.assert_called_with(cancel)
                box.setEscapeButton.assert_called_with(cancel)

    def test_invalidation_clears_image_and_payload(self):
        self.studio.res.setCurrentText("512")
        self.assertIsNone(self.studio.image)
        self.assertIsNone(self.studio._export_payload)
        self.assertFalse(self.studio.export.isEnabled())

    def test_generation_preserves_specific_validation_messages(self):
        cases = (
            ("email", "invalid-email", False, "Invalid email address."),
            ("whatsapp", "abc", False, "Invalid phone number format."),
            ("text", "Demo", True, "Choose a custom logo using Add Logo."),
        )
        for mode, value, use_logo, message in cases:
            with (
                self.subTest(mode=mode),
                patch.object(gui.QMessageBox, "warning") as warning,
            ):
                self.studio.select_mode(mode)
                self.studio.inputs[0].setText(value)
                self.studio.logo.setChecked(use_logo)
                self.studio.run()
                warning.assert_called_once_with(self.studio, "QR Studio", message)
                self.assertIsNone(self.studio.image)
                self.assertIsNone(self.studio._export_payload)
                self.assertFalse(self.studio.export.isEnabled())
