"""Installs the study's runtime_x2 tabs into assets_dev/engine/icons_x2 (0644, a temp file and a rename each, so a
hard-linked older file is replaced rather than written through).

python3 -I install_runtime.py
"""
import os
import shutil
from pathlib import Path

STUDY = Path(__file__).resolve().parents[1]
ICONS = STUDY.parents[2] / "assets_dev/engine/icons_x2"
NAMES = ["stard_l", "staru_l", "stsmd_l", "stsmu_l", "stsmd", "stsmu"]

for name in NAMES:
    source = STUDY / "runtime_x2" / f"{name}.png"
    target = ICONS / f"{name}.png"
    temp = ICONS / f".{name}.png.tmp"
    shutil.copyfile(source, temp)
    os.chmod(temp, 0o644)
    os.replace(temp, target)
    print("installed", target)
