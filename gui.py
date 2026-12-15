# =============================================================================
# Project     : QR Studio
# File        : gui.py
# Description : Compact desktop interface using the existing QR Studio backend.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Compact desktop interface using the existing QR Studio backend."""
import sys
from pathlib import Path
from PIL import Image
from PIL.ImageQt import ImageQt
from PySide6.QtCore import Qt, QSize
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QByteArray
from PySide6.QtGui import QPixmap, QIcon, QPainter, QColor, QFont
from PySide6.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QLineEdit, QComboBox, QCheckBox, QFileDialog, QMessageBox, QFormLayout, QButtonGroup, QPlainTextEdit, QFrame, QScrollArea, QSizePolicy)
from core.generator import render_qr
from core.qr_readback import ReadbackResult, check_qr_readback
from core.svg_export import save_svg
from core.logo_manager import build_builtin_icon, checked_logo
from modules.wifi import build_wifi_payload
from modules.whatsapp import build_whatsapp_payload
from modules.email import build_email_payload
from modules.github import build_github_payload
from modules.linkedin import build_linkedin_payload
from modules.vcard import build_vcard_payload
from modules.batch_excel import generate_batch
from config import APP_VERSION
from about import AboutDialog

FIELDS = {'text':['Text / URL'], 'wifi':['Network name','Password'], 'whatsapp':['Phone','Message'], 'email':['Email','Subject','Message'], 'github':['Profile / repository'], 'linkedin':['Profile / company'], 'vcard':['Full name','Phone','Email','Company']}

HINTS = {'Text / URL':'https://example.com or any text','Network name':'Wi-Fi network name (SSID)','Password':'Wi-Fi password','Phone':'+96512345678','Message':'Enter message (optional)','Email':'name@example.com','Subject':'Email subject (optional)','Full name':'John Smith','Company':'Company name (optional)','Profile / repository':'Username, repository or full URL','Profile / company':'https://linkedin.com/in/username'}
ICONS = {
 'text':'<path d="M10 13l4-4m-6 7-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0m2 1 2-2a4 4 0 0 1 6 6l-5 5a4 4 0 0 1-6 0" transform="translate(1 0)"/>',
 'wifi':'<path d="M2 8q10-9 20 0M5 12q7-6 14 0M9 16q3-3 6 0"/><circle cx="12" cy="20" r="1"/>',
 'whatsapp':'<path d="M4 18l-1 4 5-2a9 9 0 1 0-4-2zM8 7q-2 5 7 9l2-3-3-2-2 1-2-3 1-2z"/>',
 'email':'<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m2 6 10 8 10-8"/>',
 'vcard':'<rect x="2" y="4" width="20" height="16" rx="2"/><circle cx="8" cy="10" r="2"/><path d="M4 17q4-6 8 0m3-7h4m-4 4h4"/>',
 'github':'<path d="M9 19c-4 1-4-2-6-2m12 5v-4q0-2-1-3c5 0 7-2 7-6 0-2-1-3-2-4 0-1 0-3-1-3l-4 2h-4L6 2c-1 0-1 2-1 3-1 1-2 2-2 4 0 4 2 6 7 6-1 1-1 2-1 3v4"/>',
 'linkedin':'<rect x="2" y="2" width="20" height="20" rx="3"/><path d="M7 10v7m0-10v.1m5 10v-7m0 3q0-5 5-3v7"/>',
 'excel':'<rect x="3" y="2" width="18" height="20" rx="2"/><path d="M3 8h18M3 14h18M12 8v14"/>',
 'scan':'<path d="M3 8V3h5m8 0h5v5m0 8v5h-5m-8 0H3v-5M2 12h20"/>'}
def mode_icon(mode,color):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{ICONS[mode]}</svg>'
    pix=QPixmap(48,48); pix.fill(Qt.GlobalColor.transparent)
    painter=QPainter(pix); QSvgRenderer(QByteArray(svg.encode())).render(painter); painter.end()
    return QIcon(pix)

class Studio(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f'QR Studio | V{APP_VERSION}')
        self.resize(1040, 760); self.setMinimumSize(780, 560)
        self.image = None; self.logo_path = None; self.source_pixmap = None
        self._export_payload = None
        root = QVBoxLayout(self); root.setContentsMargins(18, 16, 18, 12); root.setSpacing(14)
        body = QHBoxLayout(); body.setSpacing(14); root.addLayout(body, 1)
        left = QFrame(); left.setObjectName('panel'); body.addWidget(left, 55)
        outer = QVBoxLayout(left); outer.setContentsMargins(16,16,16,16)
        brand = QVBoxLayout(); brand.setSpacing(2); outer.addLayout(brand)
        title = QLabel('QR STUDIO'); title.setObjectName('brand'); brand.addWidget(title)
        subtitle = QLabel('Create. Customize. Scan.'); subtitle.setObjectName('muted'); brand.addWidget(subtitle)
        outer.setSpacing(8)
        grid = QGridLayout(); grid.setSpacing(6); outer.addLayout(grid)
        self.group = QButtonGroup(self); self.group.setExclusive(True)
        modes = [('text','URL / Text','↗','#60a5fa'),('wifi','Wi-Fi','≋','#22d3ee'),('whatsapp','WhatsApp','W','#4ade80'),('email','Email','@','#fb923c'),('vcard','vCard','ID','#c084fc'),('github','GitHub','GH','#e2e8f0'),('linkedin','LinkedIn','in','#60a5fa'),('excel','Batch Excel','X','#34d399'),('scan','Scan QR','⌗','#fbbf24')]
        for i,(mode,label,glyph,color) in enumerate(modes):
            b=QPushButton(label); b.setObjectName('mode'); b.setCheckable(True); b.setMinimumHeight(39)
            b.setIcon(mode_icon(mode,color)); b.setIconSize(QSize(19,19)); self.group.addButton(b); grid.addWidget(b,i//3,i%3); b.clicked.connect(lambda checked=False,m=mode:self.select_mode(m))
            if i==0: b.setChecked(True)
        scroll = QScrollArea(); scroll.setWidgetResizable(True); scroll.setFrameShape(QFrame.Shape.NoFrame); outer.addWidget(scroll,1)
        content = QWidget(); scroll.setWidget(content); layout = QVBoxLayout(content); layout.setContentsMargins(0,0,2,0); layout.setSpacing(6)
        self.heading=QLabel(); self.heading.setObjectName('section'); layout.addWidget(self.heading)
        self.form=QFormLayout(); self.form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow); self.form.setVerticalSpacing(5); layout.addLayout(self.form)
        self.hint=QLabel(); self.hint.setObjectName("muted"); self.hint.setWordWrap(True); layout.addWidget(self.hint)
        self.options=QFrame(); self.options.setObjectName('options'); layout.addWidget(self.options)
        options=QFormLayout(self.options); options.setContentsMargins(0,4,0,0); options.setVerticalSpacing(5)
        self.fg=QComboBox(); self.fg.addItems(['Black','Navy','DarkGreen','Purple','DarkRed']); options.addRow('QR color',self.fg)
        self.bg=QComboBox(); self.bg.addItems(['White','Ivory','LightCyan','LightYellow']); options.addRow('Background',self.bg)
        for combo in (self.fg,self.bg):
            for i in range(combo.count()):
                swatch=QPixmap(18,18); swatch.fill(QColor(combo.itemText(i))); combo.setItemIcon(i,QIcon(swatch))
        self.res=QComboBox(); self.res.addItems(['512','1024','2048']); self.res.setCurrentText('1024'); options.addRow('Resolution (px)',self.res)
        self.logo=QCheckBox('Center logo'); options.addRow(self.logo)
        layout.addStretch(1)
        self.generate=QPushButton('Generate QR'); self.generate.setObjectName('generate'); self.generate.clicked.connect(self.run); outer.addWidget(self.generate)
        right=QFrame(); right.setObjectName('panel'); body.addWidget(right,45)
        preview_layout=QVBoxLayout(right); preview_layout.setContentsMargins(16,16,16,16); preview_layout.setSpacing(12)
        section=QLabel('QR Preview'); section.setObjectName('section'); preview_layout.addWidget(section)
        self.preview=QLabel('Your QR code will appear here'); self.preview.setAlignment(Qt.AlignmentFlag.AlignCenter); self.preview.setMinimumSize(230,230); self.preview.setSizePolicy(QSizePolicy.Policy.Ignored,QSizePolicy.Policy.Expanding); self.preview.setObjectName('preview'); preview_layout.addWidget(self.preview,1)
        self.details=QLabel('Ready for preview'); self.details.setAlignment(Qt.AlignmentFlag.AlignCenter); self.details.setObjectName('muted'); preview_layout.addWidget(self.details)
        self.result=QPlainTextEdit(); self.result.setReadOnly(True); self.result.setMaximumHeight(100); preview_layout.addWidget(self.result); self.result.hide()
        actions=QHBoxLayout(); preview_layout.addLayout(actions)
        self.custom=QPushButton('+ Add Logo'); self.custom.clicked.connect(self.choose_logo); actions.addWidget(self.custom)
        self.copy=QPushButton('Copy Image'); self.copy.clicked.connect(self.copy_image); actions.addWidget(self.copy)
        self.export=QPushButton('Export QR Code · PNG / SVG'); self.export.setObjectName('export'); self.export.clicked.connect(self.save); preview_layout.addWidget(self.export)
        footer=QHBoxLayout(); root.addLayout(footer); self.status=QLabel('Ready'); self.status.setObjectName('status'); footer.addWidget(self.status,1); credits=QLabel(f'V{APP_VERSION} | © 2026 Mohamed Nabel'); credits.setObjectName('muted'); footer.addWidget(credits)
        self.about=QPushButton('About'); self.about.setObjectName('aboutButton'); self.about.setAccessibleName('About QR Studio'); self.about.setCursor(Qt.CursorShape.PointingHandCursor); self.about.clicked.connect(self.show_about); footer.addWidget(self.about)
        for w in (self.fg,self.bg,self.res): w.currentTextChanged.connect(self.invalidate)
        self.logo.toggled.connect(self.invalidate)
        self.select_mode('text')
    def show_about(self):
        AboutDialog(self).exec()
    def update_preview(self):
        if self.source_pixmap is not None:
            size=self.preview.contentsRect().size()-QSize(24,24)
            if size.width()>0 and size.height()>0:
                self.preview.setPixmap(self.source_pixmap.scaled(size,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.FastTransformation))
    def resizeEvent(self,event):
        super().resizeEvent(event)
        if hasattr(self,'preview'): self.update_preview()
    def copy_image(self):
        if self.image is not None:
            QApplication.clipboard().setImage(ImageQt(self.image)); self.status.setText('Image copied to clipboard')
    def invalidate(self,*args):
        self._export_payload = None
        self.image=None; self.source_pixmap=None; self.preview.clear(); self.preview.setText('Your QR code will appear here'); self.export.setEnabled(False); self.copy.setEnabled(False); self.details.setText('Ready for preview')
    def select_mode(self,mode):
        self.mode=mode; self.invalidate(); self.result.clear(); self.result.setVisible(mode=='scan'); self.status.setText('Ready')
        while self.form.rowCount(): self.form.removeRow(0)
        self.inputs=[]; self.heading.setText({'excel':'Batch Excel','scan':'Scan QR from image'}.get(mode,{'text':'URL / Text','wifi':'Wi-Fi','whatsapp':'WhatsApp','email':'Email','github':'GitHub','linkedin':'LinkedIn','vcard':'vCard'}.get(mode,mode)+' Generator'))
        hints={"github":"Examples: octocat · octocat/Hello-World · https://github.com/octocat", "excel":"Select an Excel workbook (.xlsx), then choose an output folder.", "scan":"Select an image containing a QR code."}
        self.hint.setText(hints.get(mode,"")); self.hint.setVisible(mode in hints)
        for label in FIELDS.get(mode,[]):
            w=QLineEdit(); w.setPlaceholderText(HINTS.get(label,"")); w.textChanged.connect(self.invalidate)
            if label=='Password': w.setEchoMode(QLineEdit.EchoMode.Password)
            self.form.addRow(label,w); self.inputs.append(w)
        if mode=='wifi':
            self.security=QComboBox(); self.security.addItems(['WPA','WEP','nopass']); self.form.addRow('Security',self.security); self.security.currentTextChanged.connect(self.invalidate)
            self.hidden=QCheckBox('Hidden network'); self.form.addRow(self.hidden); self.hidden.toggled.connect(self.invalidate)
        single=mode not in ('excel','scan')
        for w in (self.fg,self.bg,self.res,self.logo,self.custom): w.setEnabled(single)
        self.options.setVisible(single); self.custom.setVisible(single); self.copy.setVisible(single); self.export.setVisible(single)
        self.generate.setText({'excel':'Select Excel & generate','scan':'Open image & scan'}.get(mode,'Generate QR'))
    def choose_logo(self):
        path,_=QFileDialog.getOpenFileName(self,'Choose logo','','Images (*.png *.jpg *.jpeg *.webp)')
        if path: self.logo_path=path; self.logo.setChecked(True); self.invalidate(); self.status.setText('Custom logo selected')
    def run(self):
        try:
            m=self.mode
            if m=='excel':
                path,_=QFileDialog.getOpenFileName(self,'Excel workbook','','Excel (*.xlsx)')
                if not path:return
                out=QFileDialog.getExistingDirectory(self,'Output folder')
                if out:
                    a,b,c=generate_batch(Path(path),Path(out)); self.status.setText(f'{a} generated · {b} failed · {c} skipped')
                return
            if m=='scan':
                import cv2, numpy as np
                path,_=QFileDialog.getOpenFileName(self,'Scan image','','Images (*.png *.jpg *.jpeg *.webp *.bmp)')
                if not path:return
                self.result.clear(); im=cv2.imdecode(np.fromfile(path,dtype=np.uint8),cv2.IMREAD_COLOR)
                if im is None: raise ValueError('Cannot read image.')
                data,_,_=cv2.QRCodeDetector().detectAndDecode(im)
                self.result.setPlainText(data); self.source_pixmap=QPixmap(path); self.update_preview(); self.details.setText("Source image"); self.status.setText('Decoded' if data else 'No readable QR found'); return
            self.invalidate(); v=[w.text() for w in self.inputs]
            builders={'text':lambda:v[0],'wifi':lambda:build_wifi_payload(v[0],self.security.currentText(),v[1],str(self.hidden.isChecked()).lower()),'whatsapp':lambda:build_whatsapp_payload(*v),'email':lambda:build_email_payload(*v),'github':lambda:build_github_payload(*v)[0],'linkedin':lambda:build_linkedin_payload(*v)[0],'vcard':lambda:build_vcard_payload(*v)}
            logo=None
            if self.logo.isChecked():
                if self.logo_path:
                    with Image.open(self.logo_path) as im: logo=checked_logo(im)
                else:
                    if m=='text': raise ValueError('Choose a custom logo using Add Logo.')
                    logo=build_builtin_icon(m)
            payload = builders[m]()
            self.image = render_qr(
                payload,
                logo,
                foreground=self.fg.currentText(),
                background=self.bg.currentText(),
                resolution=int(self.res.currentText()),
            )
            self._export_payload = payload
            self.source_pixmap=QPixmap.fromImage(ImageQt(self.image)); self.update_preview(); self.details.setText(f"{self.image.width} × {self.image.height} px"); self.copy.setEnabled(True); self.export.setEnabled(True); self.status.setText('Generated — Wi-Fi QR contains credentials' if m=='wifi' else 'Generated — ready to export')
        except Exception as error:
            self.status.setText("Error — check your input")
            QMessageBox.warning(self, "QR Studio", str(error))

    def _confirm_unverified_export(self, result):
        warning = QMessageBox(self)
        warning.setIcon(QMessageBox.Icon.Warning)
        warning.setWindowTitle("QR read-back check")
        if result is ReadbackResult.UNREADABLE:
            warning.setText("The QR code could not be read.")
            warning.setInformativeText(
                "Try a different resolution, removing the logo, or shortening the text."
            )
        else:
            warning.setText("The QR read-back check is unavailable.")
        cancel = warning.addButton(QMessageBox.StandardButton.Cancel)
        export = warning.addButton("Export Anyway", QMessageBox.ButtonRole.AcceptRole)
        warning.setDefaultButton(cancel)
        warning.setEscapeButton(cancel)
        warning.exec()
        return warning.clickedButton() is export

    def save(self):
        image, payload = self.image, self._export_payload
        if image is None or payload is None:
            return

        QApplication.setOverrideCursor(Qt.CursorShape.WaitCursor)
        try:
            result = check_qr_readback(image, payload)
        finally:
            QApplication.restoreOverrideCursor()

        if result is ReadbackResult.MISMATCH:
            QMessageBox.warning(
                self,
                "Export blocked",
                "The QR code read back as different content. Generate it again before exporting.",
            )
            return
        if result in (
            ReadbackResult.UNREADABLE,
            ReadbackResult.UNAVAILABLE,
        ) and not self._confirm_unverified_export(result):
            return

        path, selected = QFileDialog.getSaveFileName(
            self, "Export QR", "qr_code", "PNG (*.png);;SVG (*.svg)"
        )
        if not path or image is not self.image:
            return
        try:
            target = Path(path)
            suffix = ".svg" if selected.startswith("SVG") else ".png"
            if target.suffix.lower() != suffix:
                target = target.with_suffix(suffix)
            if suffix == ".svg":
                save_svg(image, target)
            else:
                image.save(target, format="PNG")
            self.status.setText(f"{suffix[1:].upper()} saved")
        except Exception:
            QMessageBox.warning(
                self,
                "Export failed",
                "Could not save the QR image. Check the destination and try again.",
            )

def main():
    app=QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet("""
    QWidget { background:#0b1220; color:#e2e8f0; font-family:'Segoe UI'; font-size:13px; }
    QFrame#panel { background:#142033; border:1px solid #29384f; border-radius:12px; }
    QFrame#panel QWidget { background:transparent; }
    QLabel#brand { font-size:27px; font-weight:700; color:#f8fafc; }
    QLabel#section { font-size:16px; font-weight:700; color:#f1f5f9; padding-bottom:5px; }
    QLabel#muted { color:#94a3b8; font-size:12px; }
    QLabel#status { color:#6ee7b7; }
    QPushButton#aboutButton { background:transparent; border:none; color:#60a5fa; font-size:12px; padding:0 2px; }
    QPushButton#aboutButton:hover { color:#93c5fd; text-decoration:underline; }
    QFrame#panel QLabel#preview { background:#ffffff; color:#526176; border-radius:10px; padding:12px; }
    QFrame#panel QPushButton, QFrame#panel QLineEdit, QFrame#panel QComboBox, QFrame#panel QPlainTextEdit { background:#1d2c41; border:1px solid #35475e; border-radius:7px; padding:6px; }
    QFrame#panel QLineEdit:focus, QFrame#panel QComboBox:focus { border:1px solid #60a5fa; }
    QFrame#panel QPushButton:hover { background:#294563; border-color:#60a5fa; }
    QFrame#panel QPushButton:checked { background:#2563eb; border-color:#93c5fd; color:white; font-weight:600; }
    QFrame#panel QPushButton#generate { background:#2563eb; font-weight:700; padding:12px; }
    QFrame#panel QPushButton#generate:hover { background:#3b82f6; }
    QFrame#panel QPushButton#export { background:#047857; font-weight:700; padding:12px; }
    QFrame#panel QPushButton#export:hover { background:#059669; }
    QFrame#panel QPushButton:disabled, QFrame#panel QPushButton#export:disabled { background:#1d2c41; color:#64748b; border-color:#29384f; }
    QCheckBox::indicator { width:15px; height:15px; border:1px solid #64748b; border-radius:3px; background:#0b1220; }
    QCheckBox::indicator:checked { background:#2563eb; border:3px solid #93c5fd; }
    QComboBox QAbstractItemView { background:#1d2c41; color:#e2e8f0; selection-background-color:#2563eb; }
    QScrollBar:vertical { background:#142033; width:8px; }
    QScrollBar::handle:vertical { background:#35475e; border-radius:4px; min-height:25px; }
    QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0px; }
    """)
    window=Studio()
    icon_path = Path(__file__).resolve().parent / "assets" / "icon.png"
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))
        window.setWindowIcon(QIcon(str(icon_path)))
    window.show(); return app.exec()

if __name__=='__main__': sys.exit(main())
