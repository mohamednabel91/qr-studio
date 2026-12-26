# =============================================================================
# Project     : QR Studio
# File        : test_about.py
# Description : Test the About window, developer logo and bundled logo file.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test the About window, developer logo and bundled logo file."""

import hashlib
import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "assets" / "mn-logo-dark.svg"
# SHA-256 of mn-mark-inverse.svg in brand kit v1.2 with LF line endings, so the
# check gives the same result on a Windows (CRLF) or Linux (LF) checkout.
LOGO_SHA256 = "4cb33ae6998d29b85b7ee05f18c596185808abfd68b70e314262ed92d4ab7f13"
LINKS = (
    ("GitHub", "https://github.com/mohamednabel91"),
    ("LinkedIn", "https://www.linkedin.com/in/mohamed-nabel-abdeldayem-b80174a5/"),
    ("Website", "https://mohamed-nabel.pages.dev/"),
)

if importlib.util.find_spec("PySide6") is None:
    gui = None
else:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    import about
    import gui


class LogoFileTests(unittest.TestCase):
    def test_logo_matches_brand_kit(self):
        data = LOGO.read_bytes().replace(b"\r\n", b"\n")
        self.assertEqual(hashlib.sha256(data).hexdigest(), LOGO_SHA256)

    def test_windows_build_bundles_assets(self):
        script = (ROOT / "build_windows.bat").read_text(encoding="utf-8")
        self.assertIn('--add-data "assets;assets"', script)


@unittest.skipIf(gui is None, "PySide6 is not installed")
class AboutWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = gui.QApplication.instance() or gui.QApplication([])

    def setUp(self):
        self.studio = gui.Studio()
        self.addCleanup(self.studio.close)

    def test_footer_button_opens_about(self):
        with patch.object(about.AboutDialog, "exec", return_value=0) as run:
            self.studio.about.click()
        run.assert_called_once()
        self.assertEqual(self.studio.about.accessibleName(), "About QR Studio")

    def test_about_shows_version_updates_and_links(self):
        dialog = about.AboutDialog(self.studio)
        self.addCleanup(dialog.close)
        texts = [label.text() for label in dialog.findChildren(gui.QLabel)]
        self.assertIn(f"Version {gui.APP_VERSION}", texts)
        self.assertIn("•  Code cleanup, no feature changes", texts)
        self.assertIn("Developed by Mohamed Nabel", texts)
        self.assertIn(about.ROLE, texts)
        self.assertIn("© 2026 Mohamed Nabel", texts)
        self.assertTrue(4 <= len(about.FEATURES) <= 6)
        self.assertEqual(about.LINKS, LINKS)
        self.assertNotIn("WhatsApp", dialog.link_buttons)
        opened = []
        with patch.object(
            about.QDesktopServices, "openUrl", lambda url: opened.append(url.toString())
        ):
            for name, url in about.LINKS:
                dialog.link_buttons[name].click()
                self.assertEqual(opened[-1], url)

    def test_developer_logo_size_and_placement(self):
        from PySide6.QtSvgWidgets import QSvgWidget

        dialog = about.AboutDialog(self.studio)
        self.addCleanup(dialog.close)
        dialog.show()
        self.app.processEvents()
        logo = dialog.findChild(QSvgWidget, "aboutLogo")
        self.assertIsNotNone(logo)
        self.assertTrue(logo.isVisible())
        self.assertTrue(logo.renderer().isValid())
        self.assertEqual(logo.accessibleName(), "Mohamed Nabel logo")
        self.assertEqual((logo.width(), logo.height()), (40, 40))
        name = next(
            label
            for label in dialog.findChildren(gui.QLabel)
            if label.text() == "Developed by Mohamed Nabel"
        )
        logo_x = logo.mapTo(dialog, logo.rect().topLeft()).x()
        self.assertLess(logo_x, name.mapTo(dialog, name.rect().topLeft()).x())


if __name__ == "__main__":
    unittest.main()
