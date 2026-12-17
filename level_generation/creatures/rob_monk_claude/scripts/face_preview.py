"""T2R face graft: quick bind-pose preview of the monk LOD0 (its tier-A base colour) with the grafted face from
work/face_graft.npz (donor base colour through the donor UVs, or clay), head close-ups front / three-quarter /
profile and the whole figure front.
Usage: face_preview.py <out png> [clay]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import softrender as sr  # noqa: E402
from face_donor_np import load_lod0  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parents[2]
clay = 'clay' in sys.argv[2:]
MV, MT, MUV, _, MIMG = load_lod0(HERE / 'base' / 'mm6_mnk1.glb')
_, _, _, _, DIMG = load_lod0(REPO / 'assets_source' / 'worlds' / 'mm6' / 'models' / 'mm6_sor1.glb')
f = np.load(HERE / 'work' / 'face_graft.npz')
tiles = []
for yaw, centre, span in ((0, (0, 1.55, 0.05), 0.13), (35, (0, 1.53, 0.05), 0.32), (90, (0, 1.53, 0.03), 0.36),
                          (20, (0, 1.53, 0.05), 0.32), (0, (0, 0.85, 0), 1.8)):
    c = np.array(centre, float)
    im, zb = sr.render(MV, MT, yaw, c, span, 400, uv=MUV, image=MIMG, pitch=-5 if span < 1 else 0)
    if clay:
        im, zb = sr.render(f['V'], f['T'], yaw, c, span, 400, colour=(0.75, 0.62, 0.52), out=im, zbuf=zb,
                           pitch=-5 if span < 1 else 0)
    else:
        im, zb = sr.render(f['V'], f['T'], yaw, c, span, 400, uv=f['UV'], image=DIMG, out=im, zbuf=zb,
                           pitch=-5 if span < 1 else 0)
    tiles.append(Image.fromarray(sr.to_u8(im)))
sheet = Image.new('RGB', (400 * len(tiles), 420), (0, 0, 0))
for k, t in enumerate(tiles):
    sheet.paste(t, (k * 400, 20))
ImageDraw.Draw(sheet).text((5, 3), f'face {len(f["T"])} tris, scale {float(f["scale"])} back {float(f["back"])} '
                           f'lift {float(f["lift"])}', fill=(255, 255, 255))
sheet.save(sys.argv[1])
print('wrote', sys.argv[1])
