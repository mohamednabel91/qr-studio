# =============================================================================
# Project     : QR Studio
# File        : tests/test_presets.py
# Description : Test style presets: storage, validation and the window row.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Test style presets: storage, validation and the window row."""

import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from core import presets
from core.presets import MAX_PRESETS, PresetError, PresetStore

if importlib.util.find_spec("PySide6") is None:
    gui = None
else:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    import gui

MARKER = "MARKER-7f3c-do-not-store"


def make_logo(folder, name="logo.png", color=(200, 30, 30, 255)):
    path = Path(folder) / name
    Image.new("RGBA", (40, 40), color).save(path)
    return path


class PresetStoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "data"
        self.store = PresetStore(self.folder)

    def reload(self):
        return PresetStore(self.folder)

    def test_missing_file_starts_empty(self):
        self.assertEqual(self.store.presets, [])
        self.assertIsNone(self.store.load_error)
        self.assertFalse(self.folder.exists())

    def test_save_and_load(self):
        self.store.save("  Company  ", "Navy", "Ivory", 2048, True)
        data = json.loads((self.folder / "presets.json").read_text(encoding="utf-8"))
        self.assertEqual(data["version"], 1)
        self.assertEqual(
            data["presets"],
            [
                {
                    "name": "Company",
                    "foreground": "Navy",
                    "background": "Ivory",
                    "resolution": 2048,
                    "center_logo": True,
                    "logo_file": None,
                }
            ],
        )
        loaded = self.reload().presets
        self.assertEqual(len(loaded), 1)
        self.assertEqual(
            loaded[0], presets.Preset("Company", "Navy", "Ivory", 2048, True, None)
        )

    def test_replace_needs_flag(self):
        self.store.save("Company", "Navy", "White", 1024, False)
        with self.assertRaises(PresetError):
            self.store.save("COMPANY", "Purple", "White", 1024, False)
        self.store.save("COMPANY", "Purple", "White", 512, False, replace=True)
        loaded = self.reload().presets
        self.assertEqual(
            [(p.name, p.foreground, p.resolution) for p in loaded],
            [("COMPANY", "Purple", 512)],
        )

    def test_delete(self):
        self.store.save("One", "Navy", "White", 1024, False)
        self.store.save("Two", "Black", "White", 1024, False)
        self.store.delete("one")
        self.assertEqual([p.name for p in self.reload().presets], ["Two"])

    def test_limit_of_twenty(self):
        for number in range(MAX_PRESETS):
            self.store.save(f"P{number}", "Black", "White", 1024, False)
        with self.assertRaises(PresetError):
            self.store.save("One more", "Black", "White", 1024, False)
        # Replacing an existing preset is still allowed at the limit.
        self.store.save("P0", "Navy", "White", 1024, False, replace=True)
        self.assertEqual(len(self.reload().presets), MAX_PRESETS)

    def test_name_rules(self):
        for bad in ("", "   ", "x" * 41, "Default", " default ", "tab\there"):
            with self.subTest(name=bad), self.assertRaises(PresetError):
                self.store.save(bad, "Black", "White", 1024, False)
        self.store.save("x" * 40, "Black", "White", 1024, False)
        self.store.save("شركة", "Black", "White", 1024, False)
        self.assertEqual(len(self.reload().presets), 2)

    def test_invalid_style_rejected(self):
        for args in (
            ("Red", "White", 1024, False),
            ("Black", "Black", 1024, False),
            ("Black", "White", 1000, False),
            ("Black", "White", "1024", False),
            ("Black", "White", 1024, 1),
        ):
            with self.subTest(args=args), self.assertRaises(PresetError):
                self.store.save("Bad", *args)
        self.assertFalse((self.folder / "presets.json").exists())

    def write_raw(self, text):
        self.folder.mkdir(parents=True, exist_ok=True)
        (self.folder / "presets.json").write_text(text, encoding="utf-8")

    def test_corrupt_file_renamed_to_bad(self):
        valid = {
            "name": "A",
            "foreground": "Black",
            "background": "White",
            "resolution": 1024,
            "center_logo": False,
            "logo_file": None,
        }
        cases = {
            "not json": "{nope",
            "wrong version": json.dumps({"version": 2, "presets": []}),
            "bad color": json.dumps(
                {"version": 1, "presets": [dict(valid, foreground="Red")]}
            ),
            "bad resolution": json.dumps(
                {"version": 1, "presets": [dict(valid, resolution=999)]}
            ),
            "duplicate": json.dumps(
                {"version": 1, "presets": [valid, dict(valid, name="a")]}
            ),
            "path logo": json.dumps(
                {"version": 1, "presets": [dict(valid, logo_file="../x.png")]}
            ),
            "extra key": json.dumps(
                {"version": 1, "presets": [dict(valid, text="secret")]}
            ),
            "too many": json.dumps(
                {
                    "version": 1,
                    "presets": [dict(valid, name=f"P{i}") for i in range(21)],
                }
            ),
        }
        for label, text in cases.items():
            with self.subTest(label):
                (self.folder / "presets.json.bad").unlink(missing_ok=True)
                self.write_raw(text)
                store = self.reload()
                self.assertEqual(store.presets, [])
                self.assertIn("presets.json.bad", store.load_error)
                self.assertFalse((self.folder / "presets.json").exists())
                self.assertEqual(
                    (self.folder / "presets.json.bad").read_text(encoding="utf-8"), text
                )

    def test_safe_write_keeps_old_file_on_failure(self):
        self.store.save("Keep", "Navy", "White", 1024, False)
        before = (self.folder / "presets.json").read_bytes()
        with (
            patch("core.presets.os.replace", side_effect=OSError("disk full")),
            self.assertRaises(OSError),
        ):
            self.store.save("New", "Black", "White", 1024, False)
        self.assertEqual((self.folder / "presets.json").read_bytes(), before)
        self.assertEqual([p.name for p in self.store.presets], ["Keep"])
        self.assertEqual(
            [f.name for f in self.folder.iterdir() if f.is_file()], ["presets.json"]
        )

    def test_logo_copied_and_deleted_with_preset(self):
        source = make_logo(self.root)
        preset = self.store.save("My Company!", "Navy", "White", 1024, True, source)
        self.assertEqual(preset.logo_file, "my_company.png")
        stored = self.folder / "logos" / "my_company.png"
        self.assertTrue(stored.is_file())
        with Image.open(stored) as image:
            self.assertEqual(image.format, "PNG")
        text = (self.folder / "presets.json").read_text(encoding="utf-8")
        self.assertNotIn(str(self.root), text)
        self.assertNotIn("logo.png", text)
        self.assertEqual(self.reload().logo_path(preset), stored)
        source.unlink()
        self.assertTrue(stored.is_file())
        self.store.delete("My Company!")
        self.assertFalse(stored.exists())

    def test_logo_saved_only_when_center_logo_on(self):
        preset = self.store.save(
            "No logo", "Black", "White", 1024, False, make_logo(self.root)
        )
        self.assertIsNone(preset.logo_file)
        self.assertFalse((self.folder / "logos").exists())

    def test_logo_names_do_not_collide(self):
        source = make_logo(self.root)
        first = self.store.save("A B", "Black", "White", 1024, True, source)
        second = self.store.save("A_B", "Black", "White", 1024, True, source)
        self.assertNotEqual(first.logo_file, second.logo_file)
        self.store.save("A B", "Black", "White", 1024, False, replace=True)
        self.assertFalse((self.folder / "logos" / first.logo_file).exists())
        self.assertTrue((self.folder / "logos" / second.logo_file).exists())

    def test_oversized_or_unreadable_logo_rejected(self):
        broken = self.root / "broken.png"
        broken.write_bytes(b"not an image")
        with self.assertRaises(PresetError):
            self.store.save("Broken", "Black", "White", 1024, True, broken)
        with (
            patch("core.logo_manager.MAX_LOGO_PIXELS", 10),
            self.assertRaises(PresetError),
        ):
            self.store.save("Large", "Black", "White", 1024, True, make_logo(self.root))
        self.assertEqual(self.store.presets, [])

    def test_missing_logo_returns_none(self):
        preset = self.store.save(
            "Logo", "Black", "White", 1024, True, make_logo(self.root)
        )
        (self.folder / "logos" / preset.logo_file).unlink()
        store = self.reload()
        self.assertIsNone(store.load_error)
        self.assertIsNone(store.logo_path(store.get("Logo")))


@unittest.skipIf(gui is None, "PySide6 is not installed")
class PresetWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = gui.QApplication.instance() or gui.QApplication([])

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "data"
        self.studio = gui.Studio(data_dir=self.folder)
        self.addCleanup(self.studio.close)

    def options(self):
        s = self.studio
        return (
            s.fg.currentText(),
            s.bg.currentText(),
            s.res.currentText(),
            s.logo.isChecked(),
        )

    def save_as(self, name, replace=True):
        answer = (
            gui.QMessageBox.StandardButton.Yes
            if replace
            else gui.QMessageBox.StandardButton.No
        )
        with (
            patch.object(
                gui.QInputDialog, "exec", return_value=gui.QDialog.DialogCode.Accepted
            ),
            patch.object(gui.QInputDialog, "textValue", return_value=name),
            patch.object(gui.QMessageBox, "question", return_value=answer),
            patch.object(gui.QMessageBox, "warning") as warning,
        ):
            self.studio.save_preset.click()
        warning.assert_not_called()

    def pick(self, text):
        index = self.studio.preset.findData(text) if text != "Default" else 0
        # A real selection changes the index first, then emits activated.
        self.studio.preset.setCurrentIndex(index)
        self.studio.preset.activated.emit(index)

    def test_picking_preset_sets_four_options(self):
        s = self.studio
        s.fg.setCurrentText("DarkRed")
        s.bg.setCurrentText("LightCyan")
        s.res.setCurrentText("2048")
        s.logo.setChecked(True)
        self.save_as("Brand")
        self.assertEqual(s.preset.currentText(), "Brand")
        self.pick("Default")
        self.assertEqual(self.options(), ("Black", "White", "1024", False))
        s.inputs[0].setText("keep me")
        self.pick("Brand")
        self.assertEqual(self.options(), ("DarkRed", "LightCyan", "2048", True))
        self.assertEqual(s.inputs[0].text(), "keep me")
        self.assertIsNone(s.image)

    def test_changed_marker(self):
        s = self.studio
        s.fg.setCurrentText("Navy")
        self.save_as("Brand")
        s.res.setCurrentText("512")
        self.assertEqual(s.preset.currentText(), "Brand (changed)")
        self.pick("Default")
        self.assertEqual(s.preset.currentText(), "Default")
        self.assertEqual(s.preset.itemText(s.preset.findData("Brand")), "Brand")

    def test_row_hidden_in_batch_and_scan(self):
        s = self.studio
        for mode in ("excel", "scan"):
            s.select_mode(mode)
            self.assertFalse(s.preset.isVisibleTo(s))
            self.assertFalse(s.save_preset.isVisibleTo(s))
        s.select_mode("text")
        self.assertTrue(s.preset.isVisibleTo(s))

    def test_delete_disabled_on_default(self):
        s = self.studio
        self.assertFalse(s.delete_preset.isEnabled())
        self.save_as("Brand")
        self.assertTrue(s.delete_preset.isEnabled())
        with patch.object(
            gui.QMessageBox, "question", return_value=gui.QMessageBox.StandardButton.Yes
        ):
            s.delete_preset.click()
        self.assertEqual(s.preset.count(), 1)
        self.assertFalse(s.delete_preset.isEnabled())

    def test_accessible_names(self):
        s = self.studio
        for widget in (s.preset, s.save_preset, s.delete_preset):
            self.assertTrue(widget.accessibleName())
            self.assertNotEqual(widget.focusPolicy(), gui.Qt.FocusPolicy.NoFocus)

    def test_missing_logo_turns_center_logo_off(self):
        s = self.studio
        s.logo_path = str(make_logo(self.root))
        s.logo.setChecked(True)
        self.save_as("Logo")
        for file in (self.folder / "logos").iterdir():
            file.unlink()
        self.pick("Default")
        self.pick("Logo")
        self.assertFalse(s.logo.isChecked())
        self.assertIsNone(s.logo_path)
        self.assertIn("missing", s.status.text())

    def test_preset_file_never_contains_field_content(self):
        s = self.studio
        s.logo_path = str(make_logo(self.root))
        s.logo.setChecked(True)
        for number, mode in enumerate(gui.FIELDS):
            s.select_mode(mode)
            for field in s.inputs:
                field.setText(MARKER)
            self.save_as(f"Mode {number}")
        stored = [p.read_bytes() for p in self.folder.rglob("*") if p.is_file()]
        self.assertEqual(len(s.presets.presets), len(gui.FIELDS))
        for data in stored:
            self.assertNotIn(MARKER.encode(), data)


if __name__ == "__main__":
    unittest.main()
