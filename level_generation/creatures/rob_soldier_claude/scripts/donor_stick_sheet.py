"""Stick-figure sheet of donor attack clips (no Blender): per clip a row of 8 frames, side view (forward +Z to the
right, up +Y), bones as lines, the right-hand socket (ABC socket / Xbase) as a long line along each of its three local
axes (red x, green y, blue z) so the held weapon's direction can be read. Writes review/donors/<name>.png.
Usage: donor_stick_sheet.py <abc|glb> <socket node> <out name> <clip> [<clip> ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'audit_mm678_20261111' / 'fixes' / 'attack_tools'))
import donor_attack as DA  # noqa: E402

path, socket, name = sys.argv[1], sys.argv[2], sys.argv[3]
clips = sys.argv[4:]
D = DA.AbcSkeleton(path) if path.lower().endswith('.abc') else DA.Skeleton(Path(path))
parent = D.parent if hasattr(D, 'parent') else None
names = [n.get('name') for n in D.nodes]
clip_times = D.clip_times if hasattr(D, 'clip_times') else D.model.clip_times
PELVIS = 'Bip01 Pelvis' if 'Bip01 Pelvis' in D.idx else 'B_Pelvis'
bones = [n for n in names if n and (n.startswith('Bip01') or n.startswith('B_'))]
N, cell = 8, 260
img = Image.new('RGB', (N * cell, len(clips) * (cell + 20)), (40, 42, 46))
d = ImageDraw.Draw(img)
W0 = D.world(clips[0], clip_times(clips[0])[0])[1]
pts = np.array([D.pos(W0, b) for b in bones])
height = pts[:, 1].max() - pts[:, 1].min()
scale = cell * 0.38 / height
for r, clip in enumerate(clips):
    times = clip_times(clip)
    for c, t in enumerate(np.linspace(times[0], times[-1], N)):
        W = D.world(clip, t)[1]
        ox, oy = c * cell + cell // 2, r * (cell + 20) + 20 + int(cell * 0.62)
        base = D.pos(W, PELVIS)

        def P(p):
            q = (p - base) * scale
            return (ox + q[2], oy - q[1])
        for b in bones:
            i = D.idx[b]
            pi = D.parent[i] if hasattr(D, 'parent') else -1
            if pi is not None and pi >= 0 and names[pi] in bones:
                col = (255, 140, 140) if (' R ' in b or '_R_' in b) else (140, 170, 255) if (' L ' in b or '_L_' in b) else (220, 220, 220)
                d.line([P(W[pi, :3, 3]), P(W[i, :3, 3])], fill=col, width=2)
        if socket in D.idx:
            M = W[D.idx[socket]]
            o = M[:3, 3]
            for k, col in enumerate(((255, 60, 60), (60, 255, 60), (80, 120, 255))):
                ax = M[:3, k] / max(np.linalg.norm(M[:3, k]), 1e-9)
                d.line([P(o - ax * height * 0.25), P(o + ax * height * 0.6)], fill=col, width=1)
        d.text((c * cell + 4, r * (cell + 20) + 4), f'{clip} {t:.2f}s', fill=(255, 255, 200))
out = HERE / 'review' / 'donors' / f'{name}.png'
out.parent.mkdir(parents=True, exist_ok=True)
img.save(out)
print('WROTE', out)
