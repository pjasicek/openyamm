#!/usr/bin/env python3
"""Find creature projects whose GLB files match an installed base by sha256.

    python3 l1_match_base.py mm6 mm6_gua [mm6 mm6_cle ...]
"""
import hashlib
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
CREATURES = REPO / "level_generation" / "creatures"


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


args = sys.argv[1:]
for world, stem in zip(args[0::2], args[1::2]):
    installed = REPO / "assets_source" / "worlds" / world / "models" / f"{stem}.glb"
    target = sha(installed)
    print(f"== {stem}: {installed} sha256 {target}")
    size = installed.stat().st_size
    for glb in sorted(CREATURES.glob("**/*.glb")):
        try:
            if glb.stat().st_size != size:
                continue
        except OSError:
            continue
        if sha(glb) == target:
            print("   MATCH", glb.relative_to(REPO))
    for d in sorted(CREATURES.glob(f"{stem}*")):
        rh = d / "references_hd"
        if rh.is_dir():
            masters = sorted(p.name for p in rh.glob("0[0-4]_*.png"))
            print("   project", d.name, "references_hd:", masters)
