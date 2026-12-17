#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (crossbowman helmet paint masters, item 4): conforms Codex's painted views of one render folder
to L6's renders. Shell pixels (any ID colour: helm_a red, helm_b green, helm_c blue, pldr_l yellow, pldr_r cyan; black
is the body) take Codex's paint; every other pixel is the render's; alpha is the render's. Codex's selected returns
are kept once as raw/codex_<view>.png. Prints per view the shell size, how far Codex changed non-shell pixels (it
should not) and the share of shell pixels Codex left as the grey render (unpainted).

    l1_xbow_helm_finish.py <helmets/<folder> dir>
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

D = Path(sys.argv[1])
VIEWS = ("00_three_quarter", "01_front", "02_back", "03_left", "04_right")
for v in VIEWS:
    keep = D / "raw" / f"codex_{v}.png"
    if not keep.exists():
        shutil.copy(D / f"{v}.png", keep)
    base = np.asarray(Image.open(D / "base_views" / f"{v}.png").convert("RGBA")).astype(np.float32)
    idm = np.asarray(Image.open(D / "base_views" / f"{v}_id.png").convert("RGBA"))
    ret = Image.open(keep).convert("RGB")
    if ret.size != (base.shape[1], base.shape[0]):
        ret = ret.resize((base.shape[1], base.shape[0]), Image.LANCZOS)
    r = np.asarray(ret).astype(np.float32)
    shell = (idm[..., :3].max(-1) > 128) & (idm[..., 3] > 0)
    # a 1 px collar into the body takes the paint too, so the shell's anti-aliased edge is the painted steel
    shell = ndimage.binary_dilation(shell, iterations=1) & (base[..., 3] > 0)
    grey = np.full_like(base[..., :3], 128.0)
    a = base[..., 3:4] / 255.0
    flat = base[..., :3] * a + grey * (1 - a)
    body = (base[..., 3] > 0) & ~ndimage.binary_dilation(shell, iterations=3)
    drift = np.abs(r - flat).max(-1)[body]
    unpainted = (np.abs(r - flat).max(-1) < 6)[shell].mean()
    out = base.copy()
    out[shell, :3] = r[shell]
    out[base[..., 3] == 0] = 0
    Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8)).save(D / f"{v}.png")
    print(f"{D.name}/{v}: shell {int(shell.sum())} px, unpainted {unpainted:.1%}, "
          f"non-shell drift mean {drift.mean():.2f} max {drift.max():.0f}")
