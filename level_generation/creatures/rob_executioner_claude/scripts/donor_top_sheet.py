"""Stick-figure sheet of donor attack clips (no Blender; after rob_soldier_claude donor_stick_sheet.py): per clip two
rows of 8 frames, the front view (x right, y up) and the top view (x right, z down = toward the viewer), bones as
lines (right side red, left blue), the right hand's local axes (x red, y green, z blue) so a held weapon's sweep can
be read. Usage: donor_top_sheet.py <glb> <hand node> <out png> <clip> [<clip> ...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/audit_mm678_20261111/fixes/attack_tools')
import donor_attack as DA  # noqa: E402

path, hand, out = sys.argv[1:4]; clips = sys.argv[4:]
D = DA.Skeleton(Path(path))
names = [n.get('name') for n in D.nodes]
clip_times = D.clip_times if hasattr(D, 'clip_times') else D.model.clip_times
PELVIS = 'Bip01 Pelvis' if 'Bip01 Pelvis' in D.idx else 'B_Pelvis'
bones = [n for n in names if n and (n.startswith('Bip01') or n.startswith('B_')) and 'Finger' not in n]
N, cell = 8, 220
img = Image.new('RGB', (N * cell, len(clips) * (2 * cell + 24)), (40, 42, 46)); d = ImageDraw.Draw(img)
W0 = D.world(clips[0], clip_times(clips[0])[0])[1]
pts = np.array([D.pos(W0, b) for b in bones]); height = pts[:, 1].max() - pts[:, 1].min(); scale = cell * 0.36 / height
for r, clip in enumerate(clips):
    times = clip_times(clip)
    for c, t in enumerate(np.linspace(times[0], times[-1], N)):
        W = D.world(clip, t)[1]; base = D.pos(W, PELVIS)
        for view in (0, 1):
            ox = c * cell + cell // 2; oy = r * (2 * cell + 24) + 20 + view * cell + int(cell * (0.6 if view == 0 else 0.5))
            def P(p):
                q = (p - base) * scale
                return (ox + q[0], oy - q[1]) if view == 0 else (ox + q[0], oy + q[2])
            for b in bones:
                i = D.idx[b]; pi = D.parent[i] if hasattr(D, 'parent') else -1
                if pi is not None and pi >= 0 and names[pi] in bones:
                    col = (255, 140, 140) if '_R_' in b or ' R ' in b else (140, 170, 255) if '_L_' in b or ' L ' in b else (220, 220, 220)
                    d.line([P(W[pi, :3, 3]), P(W[i, :3, 3])], fill=col, width=2)
            M = W[D.idx[hand]]; o = M[:3, 3]
            for k, col in enumerate(((255, 60, 60), (60, 255, 60), (80, 120, 255))):
                ax = M[:3, k] / max(np.linalg.norm(M[:3, k]), 1e-9)
                d.line([P(o), P(o + ax * height * 0.3)], fill=col, width=1)
        d.text((c * cell + 4, r * (2 * cell + 24) + 4), f'{clip} {t:.2f}s', fill=(255, 255, 200))
img.save(out); print('WROTE', out)
