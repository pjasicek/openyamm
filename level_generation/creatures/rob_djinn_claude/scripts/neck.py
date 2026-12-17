"""Grade the bare chin without the hidden goatee's AO and blend each neck into its own body paint.
Run after l6_head_paint.sh and body build, then re-run l6_finalize_head.py and finish_t2r.py prepare.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

project = Path(__file__).resolve().parents[1]
textures = project / "textures"
sys.path.insert(0, str(project.parent / "rise_of_baa/scripts"))
from l6_headlib import Head
from l6_head_split import dump_pieces

head = Head("djinn")
tri, bary = head.raster(1024)
piece = dump_pieces(head.dump)[head.src][tri]
face = (piece == 0) & (tri >= 0)
xyz = np.einsum("...ij,...i->...j", head.layout["xyz"][tri], bary)
x, y, z = np.moveaxis(xyz, 2, 0)
chin = face & (abs(x) < 0.065) & (y < 1.799) & (z > 0.104)
neck = face & (z < 0.121) & (y < 1.842)
fade = np.clip((1.842 - y) / 0.063, 0, 1)
fade *= np.clip((0.121 - z) / 0.018, 0, 1)
fade = fade * fade * (3 - 2 * fade)

for tier in "abc":
    stem = f"rob_head_{tier}"
    paint = np.asarray(Image.open(textures / f"{stem}_raw_graded.png").convert("RGB"), float)
    if tier == "a":
        raw = np.asarray(Image.open(textures / f"{stem}_raw.png").convert("RGB"), float)
        path = textures / f"{stem}_metal_rough_1k.png"
        mr = np.array(Image.open(path).convert("RGB"))
        occluded = chin & (mr[:, :, 0] < 235)
        # Compare clean pixels adjacent to the cap. Match their grading on the raw bare skin.
        sample = chin & (mr[:, :, 0] >= 235)
        assert sample.sum() > 60 and occluded.sum() > 1000
        delta = np.median(paint[sample] - raw[sample], axis=0)
        paint[occluded] = raw[occluded] + delta
        mr[:, :, 0][occluded] = 245
        Image.fromarray(mr).save(path)
        print("Chin corrected", occluded.sum(), "nearby", sample.sum(), delta)
    atlas = np.asarray(Image.open(textures / f"rob_{tier}_final_basecolor.png").convert("RGB"), np.float32)
    reference = head.carry(atlas, 1024)
    paint[neck] += (reference[neck] - paint[neck]) * fade[neck, None]
    Image.fromarray(np.rint(paint).clip(0, 255).astype(np.uint8)).save(textures / f"{stem}_raw_touched.png")
    print("Neck", tier, neck.sum())
