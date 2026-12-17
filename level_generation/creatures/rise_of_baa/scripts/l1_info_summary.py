#!/usr/bin/env python3
"""Summarise native/<set>/info.json for lane L1: monsters, tints, palettes, frame counts."""
import json
import sys
from pathlib import Path

NATIVE = Path(__file__).resolve().parent.parent / "native"

for name in sys.argv[1:]:
    info = json.loads((NATIVE / name / "info.json").read_text())
    print(f"== {name}")
    for k in info:
        if k not in ("frames",):
            if k == "monsters":
                for m in info[k]:
                    print("   monster", m)
            else:
                print("  ", k, info[k])
    for group, frames in info.get("frames", {}).items():
        pals = sorted({f.get("palette") for f in frames})
        sizes = [tuple(f["size"]) for f in frames[:5]]
        print(f"   {group}: {len(frames)} files, palettes {pals}, first sizes {sizes}")
