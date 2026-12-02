@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt -r requirements-gui.txt -r requirements-build.txt || exit /b 1
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "QR Studio" --icon assets\icon.ico --add-data "assets;assets" gui.py || exit /b 1
echo Build complete: dist\QR Studio.exe
