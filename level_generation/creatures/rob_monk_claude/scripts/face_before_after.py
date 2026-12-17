"""T2R face graft: before/after sheet of the hood. Before = base/mm6_mnk1.glb, after = work/source_mm6_mnk1.glb, both
posed at Standing t=0 (as the viewer shots), LOD0 with the base's tier-A base colour (no ramps); the grafted face is
unpainted (clay; its paint comes from the head retexture). Columns: game distance front and three-quarter (whole
figure), close-up head front, three-quarter, profile. Rows: before, after.
Usage: face_before_after.py <out png> [clip Standing] [t 0]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import softrender as sr  # noqa: E402
import facelib as fl  # noqa: E402
from face_donor_np import load_lod0  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
out = sys.argv[1]
clip = sys.argv[2] if len(sys.argv) > 2 else 'Standing'
t = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
_, _, UV0, _, IMG = load_lod0(HERE / 'base' / 'mm6_mnk1.glb')
n_base = len(np.load(HERE / 'work' / 'face_piece_labels.npy'))
TILE = 420
rows = []
for label, path in (('before (base)', HERE / 'base' / 'mm6_mnk1.glb'),
                    ('after (face graft, unpainted)', HERE / 'work' / 'source_mm6_mnk1.glb')):
    mon = fl.Posed(path)
    X, world = mon.pose(clip, t)
    T = mon.T
    body, face = T[:n_base], T[n_base:]
    UV = mon.g.accessor(mon.g.doc['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']).astype(float)
    hk = mon.names.index('B_Head')
    head = world[mon.model.joints[hk]][:3, 3]
    ground = np.array([X[:, 0].mean(), X[:, 1].min() + (X[:, 1].max() - X[:, 1].min()) / 2, X[:, 2].mean()])
    hc = head + np.array([0, 0.05, 0.03])
    views = [('game distance front', 0, 0, ground, 2.0, False), ('game distance 3/4', 35, 0, ground, 2.0, False),
             ('head front', 0, -5, hc, 0.36, True), ('head 3/4', 35, -5, hc, 0.36, True),
             ('head profile', 90, -5, hc, 0.36, True)]
    tiles = []
    for name, yaw, pitch, c, span, smooth in views:
        S = TILE * 2
        im, zb = sr.render(X, body, yaw, c, span, S, uv=UV, image=IMG, pitch=pitch, smooth=smooth)
        if len(face):
            sr.render(X, face, yaw, c, span, S, colour=(0.78, 0.68, 0.6), pitch=pitch, out=im, zbuf=zb,
                      smooth=True)
        tile = Image.fromarray(sr.to_u8(im)).resize((TILE, TILE), Image.LANCZOS)
        ImageDraw.Draw(tile).text((6, 4), f'{label}: {name}', fill=(255, 255, 255))
        tiles.append(tile)
    rows.append(tiles)
    print(label, 'done', flush=True)
sheet = Image.new('RGB', (TILE * 5, TILE * 2 + 24), (20, 20, 22))
for r, tiles in enumerate(rows):
    for k, tile in enumerate(tiles):
        sheet.paste(tile, (k * TILE, 24 + r * TILE))
ImageDraw.Draw(sheet).text((6, 6), f'rob_monk T2R face graft: hood before / after, {clip} t={t}, LOD0, base tier-A '
                           'base colour (no ramps), face unpainted', fill=(255, 255, 255))
sheet.save(out)
print('wrote', out)
