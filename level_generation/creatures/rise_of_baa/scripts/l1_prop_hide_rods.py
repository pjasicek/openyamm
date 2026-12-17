#!/usr/bin/env python3
"""Lane L1, 2026-12-10 (winged priests round 2, coordinator decision 4): the banner-crescent prop's rods and mounting
block sit on the crescent's BACK face only, so in 01_front (the prop's front) they must not show over the crescent.
An edit, not a new generation: inside polygons around the two rods and the block (drawn by Claude on
rise_of_baa/work_l1/wprop01b.png), pixels that belong to the crescent's body (the opaque shape without the rods,
closed over the rods' width) are repainted by texture copy from the crescent itself (conform_to_base.texture_fill),
and the rods stay wherever no crescent is in front of them (above it and across the bowl). Source kept in
raw/prerodmask/<view>.

    l1_prop_hide_rods.py <prop view png> "poly" ...
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import conform_to_base as ctb  # noqa: E402


BOWL = ("330,300;348,394;362,471;389,525;425,566;462,587;512,592;553,589;598,566;644,516;671,462;680,398;"
        "690,300")


def main() -> int:
    view = Path(sys.argv[1])
    polys = sys.argv[2:]
    pre = view.parent / "raw" / "prerodmask" / view.name
    pre.parent.mkdir(parents=True, exist_ok=True)
    if not pre.exists():
        shutil.copy2(view, pre)
    im = np.array(Image.open(pre).convert("RGBA"))
    rgb, a = im[..., :3].copy(), im[..., 3].copy()
    rods = np.zeros(a.shape, bool)
    for p in polys:
        rods |= ctb.poly_mask(a.shape, p)[0]
    opaque = a >= 128
    rest = opaque & ~rods
    yy, xx = np.mgrid[-22:23, -22:23]
    disk = xx * xx + yy * yy <= 22 * 22
    body = ndimage.binary_closing(rest, structure=disk) & rods
    # under the block the bowl is wider than the closing: the bowl polygon (the empty area inside the crescent's
    # inner rim, traced by Claude) is never body, and the rod pixels below the bowl's lowest row are body
    bowl = ctb.poly_mask(a.shape, BOWL)[0]
    yy2 = np.mgrid[0:a.shape[0], 0:a.shape[1]][0]
    low = int(np.nonzero(bowl.any(axis=1))[0].max()) - 45
    body = (body | (rods & (yy2 > low))) & ~bowl
    known = rest & ndimage.binary_dilation(body, iterations=60)
    out_rgb, tex_px, fall_px = ctb.texture_fill(rgb, known, body)
    out_a = a.copy()
    # rod pixels over the empty bowl stay: the rods run behind the crescent and show through the bowl
    out_a[body] = 255
    out_rgb = np.asarray(out_rgb).astype(np.uint8)
    out_rgb[out_a == 0] = 0
    Image.fromarray(np.dstack([out_rgb, out_a]), "RGBA").save(view)
    rec_path = view.parent / "rod_mask.json"
    rec = json.loads(rec_path.read_text()) if rec_path.exists() else {}
    rec[view.name] = {"source": f"raw/prerodmask/{view.name}", "polygons": polys, "crescent_px_repainted": int(body.sum()),
                      "texture_px": int(tex_px), "fallback_px": int(fall_px),
                      "rod_px_kept_over_bowl": int((rods & ~body & opaque).sum()),
                      "rule": "coordinator decision 4 (round 2): rods and block on the crescent's back face only"}
    rec_path.write_text(json.dumps(rec, indent=1) + "\n")
    print(view, rec[view.name])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
