"""Look along the sword handle at a fist (grip names, after fist_try_pw.sh): hand skin vertices projected on the plane
across the handle axis, coloured by finger (thumb red, index orange, middle yellow, ring green, little cyan, palm grey),
only those within 4.5 cm of the handle centre along the axis; the handle's sampled section white; joint chains as
lines. Second panel: looking down the palmar normal. Args: <body glb> <prop glb> <out png> [clip t]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from PIL import Image, ImageDraw
from glb_pose import Glb, Model

unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
g = Glb(sys.argv[1]); m = Model(g); names = [n.get('name') for n in g.json['nodes']]; ni = {n: i for i, n in enumerate(names)}
clip, t = (sys.argv[4], float(sys.argv[5])) if len(sys.argv) > 5 else ('Standing', 0.0)
W = m.world(m.sample(clip, t)); X = np.concatenate([p for p, _ in m.skinned_positions(W)][:sum(1 for p in m.primitives if p["skinned"])])
pg = Glb(sys.argv[2]); P = pg.accessor(pg.json['meshes'][0]['primitives'][0]['attributes']['POSITION']).astype(float)
S = W[ni['Sword']]; Pw = P @ S[:3, :3].T + S[:3, 3]; A = unit(S[:3, :3] @ np.array([0, 1.0, 0])); C = S[:3, 3]
pre = 'Bip01 R '
wr = W[ni[pre + 'Hand']][:3, 3]
mcp = np.array([W[ni[pre + f]][:3, 3] for f in ('Index1', 'Middle1', 'Ring1', 'Pinky1')]); kn = mcp.mean(0)
h = unit(kn - wr); h = unit(h - A * (h @ A)); n = np.cross(A, h)
# dominant joint per vertex
dom = np.concatenate([p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)] for p in m.primitives if p['skinned']])
jn = np.array([names[j] for j in m.joints])[dom]
COL = {'Thumb': (255, 70, 70), 'Index': (255, 160, 40), 'Middle': (255, 230, 60), 'Ring': (80, 220, 90),
       'Pinky': (60, 210, 230), 'Hand': (150, 150, 150)}
SC, SZ = 3000, 420
im = Image.new('RGB', (2 * SZ, SZ), (16, 16, 20)); d = ImageDraw.Draw(im)
for panel, (u, v) in enumerate(((h, n), (A, h))):
    ox, oy = SZ * panel + SZ // 2, SZ // 2
    def pt(p): q = p - C; return (ox + (q @ u) * SC, oy - (q @ v) * SC)
    x, y = pt(wr); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 0, 255))
    if panel == 0:
        rr = 0.0165 * SC; d.ellipse([ox - rr, oy - rr, ox + rr, oy + rr], outline=(240, 240, 240), width=2)
    else:
        for p in Pw: x, y = pt(p); d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(240, 240, 240))
    for key, col in COL.items():
        sel = np.array([f'{pre}{key}' in s for s in jn])
        sel &= np.abs((X - C) @ A) < (0.045 if panel == 0 else 1.0)
        for p in X[sel]: x, y = pt(p); d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=col)
    for f in ('Thumb', 'Index', 'Middle', 'Ring', 'Pinky'):
        pts = [pt(W[ni[f'{pre}{f}{k}']][:3, 3]) for k in (1, 2, 3)]
        d.line(pts, fill=COL[f], width=3)
        for q in pts: d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=(255, 255, 255))
    d.text((ox - SZ // 2 + 4, 4), ('along the handle (x fwd h, y palmar n)', 'down the palm (x handle, y fwd h)')[panel],
           fill=(220, 220, 120))
    d.line([(ox - SZ // 2 + 10, SZ - 12), (ox - SZ // 2 + 10 + 0.01 * SC, SZ - 12)], fill=(255, 255, 255), width=2)
im.save(sys.argv[3]); print('SECTION', sys.argv[3])
