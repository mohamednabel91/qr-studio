# =============================================================================
# Project     : QR Studio
# File        : about.py
# Description : Compact About window with features, updates and developer card.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Compact About window with features, updates and developer card."""

from pathlib import Path

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from config import APP_VERSION

ASSETS = Path(__file__).resolve().parent / "assets"
APP_ICON = ASSETS / "icon.png"
# The author's mn mark (brand kit v1.2, mn-mark-inverse.svg), copied unchanged.
# QR Studio has one dark theme, so only the inverse (dark) file is used.
DEVELOPER_LOGO = ASSETS / "mn-logo-dark.svg"
DEVELOPER_LOGO_SIZE = QSize(40, 40)

AUTHOR = "Mohamed Nabel"
ROLE = "Procurement & Operations Professional | Python Automation"
COPYRIGHT = f"© 2026 {AUTHOR}"
FEATURES = (
    "Text/URL, Wi-Fi, WhatsApp, email, vCard, GitHub and LinkedIn QR codes.",
    "Custom colors, resolution and center logo with live preview.",
    "PNG and SVG export, checked against the original content first.",
    "Scan QR codes from image files.",
    "Batch generation from an Excel workbook.",
    "Save and reuse style presets.",
)
UPDATES = (
    "New mn logo from brand kit v1.2",
    "Added the LinkedIn link",
    "Added style presets",
)
LINKS = (
    ("GitHub", "https://github.com/mohamednabel91"),
    ("LinkedIn", "https://www.linkedin.com/in/mohamed-nabel-abdeldayem-b80174a5/"),
    ("Website", "https://mohamed-nabel.pages.dev/"),
)

STYLE = """
QDialog#about { background:#0b1220; }
QLabel#aboutTitle { font-size:20px; font-weight:700; color:#f8fafc; }
QLabel#aboutVersion { color:#93c5fd; font-size:12px; font-weight:600; }
QLabel#aboutHeading { color:#f1f5f9; font-size:13px; font-weight:700; }
QLabel#aboutItem { color:#cbd5e1; font-size:12px; }
QLabel#aboutDeveloper { color:#f8fafc; font-size:14px; font-weight:700; }
QLabel#muted { color:#94a3b8; font-size:12px; }
QPushButton#aboutLink { background:transparent; border:none; color:#60a5fa; padding:2px 0; }
QPushButton#aboutLink:hover { color:#93c5fd; text-decoration:underline; }
QPushButton#aboutClose { background:#2563eb; border:none; border-radius:7px; color:white; font-weight:600; padding:6px 18px; }
QPushButton#aboutClose:hover { background:#3b82f6; }
"""


def _label(text, name, wrap=False):
    label = QLabel(text)
    label.setObjectName(name)
    label.setWordWrap(wrap)
    return label


def _section(title, lines):
    frame = QFrame()
    frame.setObjectName("panel")
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(14, 10, 14, 12)
    layout.setSpacing(3)
    layout.addWidget(_label(title, "aboutHeading"))
    for line in lines:
        layout.addWidget(_label(f"•  {line}", "aboutItem", wrap=True))
    return frame


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("about")
        self.setWindowTitle("About QR Studio")
        self.setMinimumWidth(430)
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 14)
        layout.setSpacing(10)

        head = QHBoxLayout()
        head.setSpacing(12)
        icon = QLabel()
        icon.setPixmap(
            QPixmap(str(APP_ICON)).scaled(
                44,
                44,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
        )
        head.addWidget(icon)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        titles.addWidget(_label("QR Studio", "aboutTitle"))
        titles.addWidget(_label(f"Version {APP_VERSION}", "aboutVersion"))
        head.addLayout(titles, 1)
        layout.addLayout(head)

        layout.addWidget(_section("Key features", FEATURES))
        layout.addWidget(_section(f"Latest updates (v{APP_VERSION})", UPDATES))

        card = QFrame()
        card.setObjectName("panel")
        developer = QHBoxLayout(card)
        developer.setContentsMargins(14, 10, 14, 10)
        developer.setSpacing(12)
        self.developer_logo = QSvgWidget(str(DEVELOPER_LOGO))
        self.developer_logo.setObjectName("aboutLogo")
        self.developer_logo.setAccessibleName(f"{AUTHOR} logo")
        self.developer_logo.setFixedSize(DEVELOPER_LOGO_SIZE)
        self.developer_logo.renderer().setAspectRatioMode(
            Qt.AspectRatioMode.KeepAspectRatio
        )
        developer.addWidget(self.developer_logo, 0, Qt.AlignmentFlag.AlignVCenter)
        text = QVBoxLayout()
        text.setSpacing(1)
        text.addWidget(_label(f"Developed by {AUTHOR}", "aboutDeveloper"))
        text.addWidget(_label(ROLE, "muted", wrap=True))
        links = QHBoxLayout()
        links.setSpacing(14)
        self.link_buttons = {}
        for name, url in LINKS:
            link = QPushButton(name)
            link.setObjectName("aboutLink")
            link.setAccessibleName(f"Open {name}")
            link.setToolTip(url)
            link.setCursor(Qt.CursorShape.PointingHandCursor)
            link.clicked.connect(
                lambda _=False, target=url: QDesktopServices.openUrl(QUrl(target))
            )
            links.addWidget(link)
            self.link_buttons[name] = link
        links.addStretch(1)
        text.addLayout(links)
        developer.addLayout(text, 1)
        layout.addWidget(card)

        foot = QHBoxLayout()
        foot.addWidget(_label(COPYRIGHT, "muted"))
        foot.addStretch(1)
        close = QPushButton("Close")
        close.setObjectName("aboutClose")
        close.setDefault(True)
        close.clicked.connect(self.accept)
        foot.addWidget(close)
        layout.addLayout(foot)
