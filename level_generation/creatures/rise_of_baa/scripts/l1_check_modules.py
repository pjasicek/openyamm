#!/usr/bin/env python3
"""Lane L1, 2026-12-11: which optional image modules this Python has (for choosing an inpainting method)."""
import importlib

for name in ("cv2", "skimage", "skimage.restoration", "pyamg"):
    try:
        mod = importlib.import_module(name)
        print(name, getattr(mod, "__version__", "ok"))
    except Exception as exc:  # noqa: BLE001
        print(name, "missing:", type(exc).__name__)
