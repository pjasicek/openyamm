#!/usr/bin/env python3
"""shad.py <ref.glb> <new.glb> [...] : shadow meshes, outline only (both faces). For the seven poses and six light directions at the largest number of shadow texels at which each level is used (512, 256, 192, 64):
overlap with LOD0 of the reference, and which share of the shadow lies outside the colour mesh of the same level (that part would show as a dark rim on lit ground), in per cent and in millimetres at most."""
import sys; from pathlib import Path; import numpy as np; from scipy.ndimage import distance_transform_edt
H = Path(__file__).resolve().parents[3] / 'mm6_lch_opus/scripts/reduce'; sys.path.insert(0, str(H)); src = (H / 'quick.py').read_text(); cut = src.index('names = []'); files = sys.argv[1:]; sys.argv = ['quick.py', files[0]]; __file__ = str(H / 'quick.py'); exec(src[:cut], globals()); OUTR = {}; T.pop('cast'); T.update(stand=('Standing', .5), attack=('Attack', .35), death=('Death', .7))
def mask(X, F, az, el, size, cen, s):
    z, e = np.radians(az), np.radians(el); D = -np.array([np.sin(z) * np.cos(e), np.sin(e), np.cos(z) * np.cos(e)]); r = np.cross(D, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, D); p = np.stack([(X - cen) @ r, -(X - cen) @ u], 1) * s + size / 2
    from PIL import ImageDraw; im = Image.new('1', (size, size)); d = ImageDraw.Draw(im); [d.polygon([tuple(q) for q in t], fill=1) for t in p[F].tolist()]; return np.asarray(im)
def level(f, name, clip):
    d, B = load(f); M = next(m for m in d['meshes'] if m['name'] == name); Q = posed(d, B, M, pose(d, B, *T[clip])); off = np.cumsum([0] + [len(q[0]) for q in Q]); return np.concatenate([q[0] for q in Q]), np.concatenate([q[3] + o for q, o in zip(Q, off)])
for L, tex_ in ((0, 512), (1, 256), (2, 192), (3, 64)):
    K = 4 if L > 1 else 2; n = 'Pirate' + (f'_LOD{L}' if L else ''); s = tex_ * K / DIAM; ref = {}
    for f in files:
        iou, out, far = [], [], 0; cnt = 0
        for c in T:
            X0, F0 = level(files[0], 'Pirate', c); cen = (X0.min(0) + X0.max(0)) / 2; Xc, Fc = level(f, n, c); Xs, Fs = level(f, n + '_Shadow', c); cnt = len(Fs); size = int(tex_ * K * 1.5)
            for az in range(0, 360, 60):
                a, b, m = mask(X0, F0, az, 45, size, cen, s), mask(Xc, Fc, az, 45, size, cen, s), mask(Xs, Fs, az, 45, size, cen, s); iou.append((a & m).sum() / (a | m).sum()); o = m & ~b; out.append(o.sum() / m.sum()); far = max(far, (distance_transform_edt(~b)[m].max()) / s * 1000)
        print(f"shadow {L} at {tex_:3d} texels {'/'.join(Path(f).parts[-2:]):30s} {cnt:6d} triangles  IoU with LOD0 {np.mean(iou):.4f} (worst {min(iou):.4f})  outside own colour mesh {100 * np.mean(out):.2f} %, at most {far:.0f} mm", flush=True)
