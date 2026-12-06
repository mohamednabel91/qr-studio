# =============================================================================
# Project     : QR Studio
# File        : qr_readback.py
# Description : Verify that a rendered QR image decodes to its original payload.
# Author      : Mohamed Nabel
# GitHub      : https://github.com/mohamednabel91
# Copyright   : (c) 2026 Mohamed Nabel
# =============================================================================

"""Verify that a rendered QR image decodes to its original payload."""

from enum import Enum, auto

from PIL import Image


class ReadbackResult(Enum):
    PRIMARY_MATCH = auto()
    FALLBACK_MATCH = auto()
    MISMATCH = auto()
    UNREADABLE = auto()
    UNAVAILABLE = auto()


def check_qr_readback(image: Image.Image, payload: str) -> ReadbackResult:
    """Compare the exact payload without exposing decoded content or errors."""
    try:
        import cv2
        import numpy as np
    except (ImportError, OSError, RuntimeError):
        return ReadbackResult.UNAVAILABLE

    decoded = []
    for detector_name, mode, match in (
        ("QRCodeDetector", "RGB", ReadbackResult.PRIMARY_MATCH),
        ("QRCodeDetectorAruco", "L", ReadbackResult.FALLBACK_MATCH),
    ):
        try:
            pixels = np.array(image.convert(mode))
            if mode == "RGB":
                pixels = cv2.cvtColor(pixels, cv2.COLOR_RGB2BGR)
            detector = getattr(cv2, detector_name)()
            text, _, _ = detector.detectAndDecode(pixels)
        except (AttributeError, cv2.error, OSError, RuntimeError, ValueError):
            continue
        if text and text == payload:
            return match
        decoded.append(text)

    if any(decoded):
        return ReadbackResult.MISMATCH
    if decoded:
        return ReadbackResult.UNREADABLE
    return ReadbackResult.UNAVAILABLE
