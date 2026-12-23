"""sheet.py <film folder> <lod> <old> <new> <out.png> [zoom 3] [skin] [poses]: per frame old left, new right, at the shown size on top and enlarged below; three views per row."""
import json, sys; from pathlib import Path; sys.argv, A = sys.argv[:2], sys.argv; import metric as M, numpy as np; from PIL import Image, ImageDraw
l, old, new, out = int(A[2]), A[3], A[4], A[5]; z = int(A[6]) if len(A) > 6 else 3; skins = A[7].split(',') if len(A) > 7 and A[7] != '-' else None; poses = A[8].split(',') if len(A) > 8 else None; rows = {}
for (L, p, v, s, view), i in M.im.items():
    if L == l and v == old and (l, p, new, s, view) in M.im and (not skins or s in skins) and (not poses or p in poses): rows.setdefault((p, s), []).append((view, i, M.im[l, p, new, s, view]))
cells = []
for (p, s), r in rows.items():
    px = next(x['px'] for x in M.I if x['lod'] == l and x['pose'] == p); row = []
    for view, i, j in r:
        a, b, e = M.load(i), M.load(j), M.load(M.empty[str(l), p]); m = M.mask(a, e, px) | M.mask(b, e, px); y, x = np.nonzero(m); y0, y1, x0, x1 = max(y.min() - 6, 0), min(y.max() + 7, 900), x.min() - 6, x.max() + 7; q = [Image.fromarray(k[y0:y1, x0:x1].astype('u1')) for k in (a, b)]; w, h = q[0].size; c = Image.new('RGB', (2 * w * z + 6, h + h * z + 20), (30, 30, 30)); d = ImageDraw.Draw(c); d.text((2, 2), f'{p} {view} {s}   {old} | {new}   shown size, x{z}', fill=(255, 255, 0))
        for k, t in enumerate(q): c.paste(t, (k * (w + 6), 14)); c.paste(t.resize((w * z, h * z), Image.LANCZOS if z < 3 else Image.BICUBIC), (k * (w * z + 6), h + 18))
        row.append(c)
    cells.append(row)
W = max(sum(c.width + 10 for c in r) for r in cells); H = sum(max(c.height for c in r) + 8 for r in cells); S = Image.new('RGB', (W, H)); y = 0
for r in cells:
    x = 0
    for c in r: S.paste(c, (x, y)); x += c.width + 10
    y += max(c.height for c in r) + 8
S.save(out); print(out, S.size)
