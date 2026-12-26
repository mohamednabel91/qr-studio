# =============================================================================
# Project     : QR Studio
# File        : modules/batch_excel.py
# Description : Excel batch QR workflow.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Excel batch QR workflow."""

from pathlib import Path

import openpyxl

from config import BASE_DIR
from core.exporter import sanitize_filename
from core.generator import generate_qr
from core.logo_manager import build_builtin_icon


def handle_batch_excel(output_dir: Path) -> None:
    """Handle batch excel."""
    raw_path = input("Enter Excel file path (.xlsx): ").strip().strip('"').strip("'")
    if not raw_path:
        print("File path cannot be empty.")
        return

    generate_batch(Path(raw_path), output_dir)


def generate_batch(excel_path: Path, output_dir: Path) -> tuple[int, int, int]:
    """Generate QR images from a workbook and return generated, failed, skipped counts."""
    if not excel_path.is_absolute():
        candidate = BASE_DIR / excel_path
        if candidate.exists():
            excel_path = candidate

    if not excel_path.exists():
        raise FileNotFoundError(excel_path)

    if excel_path.suffix.lower() != ".xlsx":
        raise ValueError("Select an .xlsx workbook.")
    wb = openpyxl.load_workbook(excel_path, data_only=True, read_only=True)
    count = failed = skipped = 0
    batch_dir = output_dir / f"batch_{sanitize_filename(excel_path.stem)}"
    try:
        logo = build_builtin_icon("excel")
        for idx, row in enumerate(wb.active.iter_rows(values_only=True), start=1):
            data = str(row[0]).strip() if row and row[0] is not None else ""
            if idx == 1 and data.lower() in {
                "link",
                "url",
                "data",
                "text",
                "qr",
                "value",
            }:
                continue
            if not data:
                skipped += 1
                continue
            name = (
                str(row[1]).strip()
                if len(row) > 1 and row[1] is not None
                else f"row_{idx}"
            )
            try:
                saved = generate_qr(
                    data, batch_dir, logo_img=logo, filename_prefix=name
                )
            except Exception as exc:
                failed += 1
                print(f"Row {idx}: {type(exc).__name__}")
                continue
            count += 1
            print(f"[{count}] Saved: {saved}")
    finally:
        wb.close()
    print(f"Batch complete: {count} generated, {failed} failed, {skipped} skipped.")
    return count, failed, skipped
