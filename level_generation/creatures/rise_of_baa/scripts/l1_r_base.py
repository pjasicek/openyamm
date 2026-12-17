#!/usr/bin/env python3
"""Print the base masters directory of an R family (l1_r_finish.base_dir), for the shell scripts.

    l1_r_base.py <family>
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from l1_r_finish import base_dir  # noqa: E402

d = base_dir(sys.argv[1])
if not (d / "00_three_quarter.png").exists():
    sys.exit(f"no base masters for {sys.argv[1]} in {d}")
print(d)
