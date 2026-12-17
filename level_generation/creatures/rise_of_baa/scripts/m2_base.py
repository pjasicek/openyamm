#!/usr/bin/env python3
"""Lane M2: print the absolute base masters directory of a family (m2_families.py), for the shell scripts.

    m2_base.py <family>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m2_families import FAMILIES  # noqa: E402

d = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures") / FAMILIES[sys.argv[1]]["masters"]
if not (d / "00_three_quarter.png").exists():
    sys.exit(f"no base masters for {sys.argv[1]} in {d}")
print(d)
