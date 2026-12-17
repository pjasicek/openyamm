#!/usr/bin/env python3
"""Skin-coloured hair repainted (2026-12-11, head set review): Meshy painted the hair's inner faces round the face (the
veil's rim beside the cheeks and temples) with skin and a few dark flecks, which read as pink strips once the head set
gave the face its own paint. Per tier, on the hair part's texels within RIM of the face (UVMap, rest positions from
work/head_tris.npz): a texel more than HUE_OFF from the hair's hue, or nearer the head set's skin colour than the tier's hair colour (sRGB distance), or darker than DARK x the hair's
median luminance (on the veil's inner side: outside INNER_DARK..INNER_BRIGHT x it, or under INNER_SAT x its saturation), takes the colour of the nearest (3D) hair texel that is neither and at least FILL_LO x as light. Run after compose_wi.py --stage final and
before gutter_fill.py. Writes the tier textures in place.
Args: none"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
D = np.load(HERE / 'work' / 'head_tris.npz')
P, BU, PT = D['p'], D['bu'], D['part']
HAIR = 2
DARK = 0.62         # darker than this x the hair's median luminance: a fleck, not a strand
INNER_DARK, INNER_BRIGHT = 0.85, 1.15   # on the veil's inner side (normal toward the face's mid plane) the bounds are
                    # tighter: B's purple-brown temple blotches and A's flat pale strips lie there, no strands do
INNER_SAT = 0.8     # ... and less saturated than this x the hair's saturation there is brown, not a strand
HUE_OFF = 20.0      # deg from the hair's hue (saturated texels): a purple or pink fleck
RIM = 0.035         # only hair within this of the face (head set faces in front, y < 0.06, below the brow line
                    # z 1.84): the veil round the face; the crown's strands stay
FILL_LO = 0.8       # the colour comes from hair texels at least this x the median luminance (not the shadowed roots)
sel = np.nonzero(PT == HAIR)[0]
NT = D['n'].reshape(len(PT), -1, 3).mean(1); NT /= np.maximum(np.linalg.norm(NT, axis=1, keepdims=True), 1e-9)
# the head set's skin (sRGB median of its face texels, measured once: the head set's hairline texels now carry hair)
SKIN = {'a': np.array([172.0, 116.0, 96.0]), 'b': np.array([183.0, 125.0, 105.0])}
for tier in ('a', 'b'):
    path = HERE / 'textures' / f'wi_{tier}_basecolor.png'
    img = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    S = img.shape[0]
    ys, xs, pos, tri = [], [], [], []
    q = np.stack([BU[sel][..., 0], 1 - BU[sel][..., 1]], -1) * S
    for k in range(len(sel)):
        a, b, c = q[k]; T = P[sel[k]]
        x0, y0 = np.maximum(np.floor(q[k].min(0)).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(q[k].max(0)).astype(int), S - 1)
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12: continue
        l0 = ((b[1] - c[1]) * (gx - c[0]) + (c[0] - b[0]) * (gy - c[1])) / den
        l1 = ((c[1] - a[1]) * (gx - c[0]) + (a[0] - c[0]) * (gy - c[1])) / den
        l2 = 1 - l0 - l1; m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        ys.append(gy[m].astype(int)); xs.append(gx[m].astype(int))
        pos.append(l0[m, None] * T[0] + l1[m, None] * T[1] + l2[m, None] * T[2]); tri.append(np.full(int(m.sum()), sel[k]))
    ys, xs, pos, tri = np.concatenate(ys), np.concatenate(xs), np.concatenate(pos), np.concatenate(tri)
    key = ys * S + xs; _, u = np.unique(key, return_index=True); ys, xs, pos, tri = ys[u], xs[u], pos[u], tri[u]
    nrm = NT[tri]
    inner = (nrm[:, 0] * -np.sign(pos[:, 0]) > 0.3) & (np.abs(pos[:, 0]) > 0.01)
    col = img[ys, xs]
    hair_med = np.median(col, 0)
    skin_med = SKIN[tier]
    lum = col.mean(1)
    def hue(c):
        return np.degrees(np.arctan2(np.sqrt(3) * (c[..., 1] - c[..., 2]), 2 * c[..., 0] - c[..., 1] - c[..., 2])) % 360
    mx, mn = col.max(1), col.min(1); sat = (mx - mn) / np.maximum(mx, 1)
    dh = np.abs((hue(col) - hue(hair_med) + 180) % 360 - 180)
    _c = P[D['head'].astype(bool)].mean(1); _c = _c[(_c[:, 1] < 0.06) & (_c[:, 2] < 1.84)]
    rim = cKDTree(_c).query(pos)[0] < RIM
    bad = rim & ((np.linalg.norm(col - skin_med, axis=1) < np.linalg.norm(col - hair_med, axis=1))
                 | (lum < DARK * hair_med.mean()) | ((dh > HUE_OFF) & (sat > 0.15))
                 | (inner & ((lum < INNER_DARK * hair_med.mean()) | (lum > INNER_BRIGHT * hair_med.mean())
                             | (sat < INNER_SAT * (hair_med.max() - hair_med.min()) / hair_med.max()))))
    good = ~bad & (lum > FILL_LO * hair_med.mean()) & (lum < INNER_BRIGHT * hair_med.mean()) \
        & (sat >= INNER_SAT * (hair_med.max() - hair_med.min()) / hair_med.max())
    _, nn = cKDTree(pos[good]).query(pos[bad])
    out = img.copy()
    out[ys[bad], xs[bad]] = col[good][nn]
    Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(path)
    print('HAIRRIM', tier, 'hair texels', len(col), 'repainted', int(bad.sum()), 'hair', hair_med.round(0), 'skin', skin_med.round(0))
