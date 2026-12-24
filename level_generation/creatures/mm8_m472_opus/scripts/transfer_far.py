"""lod_repair_claude/scripts/transfer_textures.py (same arguments), but a far texel reads only its own part of LOD0 (no skull on the robe, no lining on a finger; labels from lods.py: work/lod/label_<level>_<primitive>.npy), and
the eyes are drawn larger than life: EYE times at LOD2 and LOD3. Where a level has no eyeballs left, the face over them is painted with their light."""
import inspect, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import transfer_textures as t
EYE = {2: 1.3, 3: 1.5}; g = np.load(P / 'work/frozen/rig.npz'); N = [str(x) for x in g['parts']]; J = [str(x) for x in g['names']]; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); EC = [C @ g['pos'][J.index(k)] for k in ('Socket_Eye_Left', 'Socket_Eye_Right')]; LAB = []; NOW = {}
for w in ('Body', 'Head'): q = np.load(P / f'work/frozen/geo_{w}.npz'); LAB.append(q['part'].astype(int) + 100 * (q['lin'] & (q['part'] != N.index('SkirtIn'))))
MAT = [str(x) for x in g['mats']]; PIT = [np.load(P / f'work/frozen/geo_{w}.npz')['mat'] == MAT.index('sole') for w in ('Body', 'Head')]; FLAT = {2: .6, 3: .4}; TOP = 150.
def pieces(positions, faces):
    i = [len(x) for x in LAB].index(len(faces)); lab = LAB[i].copy()
    if NOW['head']: lab[PIT[i]] = 999                      # the nostrils: a coarse nose tip lies nearest to them and turned black
    if NOW['level'] == 3: lab[np.isin(lab, [N.index('Eye.L'), N.index('Eye.R')])] = N.index('Skin')
    return lab, None
def label(corners):
    k = [np.load(P / f'work/lod/label_{NOW["level"]}_{i}.npy') for i in range(2)]; return next(x for x in k if len(x) == len(corners))
def warp(p):
    p = p.copy()
    if NOW['head']:
        for e in EC: d = p - e; r = np.sqrt((d[:, 0] / .0135) ** 2 + (d[:, 1] / .0070) ** 2); s = EYE[NOW['level']]; f = np.clip((r - s) / (2.2 * s - s), 0, 1); f = 1 / s + (1 - 1 / s) * f * f * (3 - 2 * f); near = np.abs(d[:, 2]) < .035; p[near, :2] = (e + d * f[:, None])[near, :2]
    return p
def flat(n, lab):
    """the face's far normals drawn towards the coarse surface: LOD0's own ones on big facets made a white wedge of the chin and a hard edge of the jaw"""
    k = (lab == N.index('Skin')) & NOW['head']; f = np.where(k, FLAT[NOW['level']], 1.)[:, None]; n = n * [1, 1, 0] * f + n * [0, 0, 1]; return n / np.linalg.norm(n, axis=1, keepdims=True)
def cap(kind, c, lab):
    """no far skin texel brighter than TOP (chin and nose tip)"""
    if kind != 'basecolor' or not NOW['head']: return c
    v = c.max(1); s = np.where((lab == N.index('Skin')) & (v > TOP), (TOP + (v - TOP) * .35) / np.maximum(v, 1), 1.); return c * s[:, None]
def query(mid, lab0, lab, p, k):
    """the nearest LOD0 faces of the point's own part (the shared tool looks among the nearest of all parts, and a skull close to the robe hides the robe)"""
    out = np.zeros((len(p), k), int)
    for x in np.unique(lab): m = lab == x; f = np.flatnonzero(lab0 == x); f = f if len(f) else np.arange(len(lab0)); i = cKDTree(mid[f]).query(p[m], k=min(k, len(f)))[1].reshape(m.sum(), -1); out[m] = f[i[:, np.minimum(np.arange(k), i.shape[1] - 1)]]
    return None, out
src = inspect.getsource(t.transfer)
for a, b in (("nearest=kind == 'mask'", 'nearest=False'), ("        if kind == 'mask':\n", '        if False:      # one region: the mask is filtered like the colours\n'), ('lod_piece = piece_of_point[unique_index[nearest]]', 'lod_piece = LABEL(corners)'), ('_, candidates = centroid_tree.query(point,', 'point = WARP(point); _, candidates = QUERY(p0[f0].mean(1), piece_of_face, lod_piece[t], point,'), ('piece_of_face, piece_of_point = pieces(p0, f0)', "NOW['head'] = len(f0) == HEAD; piece_of_face, piece_of_point = pieces(p0, f0)")): assert src.count(a) == 1, a; src = src.replace(a, b)
for a, b in (('        mapped = normalize(coefficients)\n', '        mapped = FLATTEN(normalize(coefficients), lod_piece[t])\n'), ("out[kind][y, x] = sample(texture, uv, nearest=False)", "out[kind][y, x] = CAP(kind, sample(texture, uv), lod_piece[t])")): assert src.count(a) == 1, a; src = src.replace(a, b)
t.FLATTEN, t.CAP = flat, cap
t.QUERY = query; t.LABEL, t.WARP, t.NOW, t.HEAD, t.pieces = label, warp, NOW, len(LAB[1]), pieces; exec(src, t.__dict__); base = sys.argv[:]
for level in (2, 3): NOW['level'] = level; sys.argv = [*base[:4], str(level)]; t.main()
