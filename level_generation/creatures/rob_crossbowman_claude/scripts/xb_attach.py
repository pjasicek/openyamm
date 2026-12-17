#!/usr/bin/env python3
"""Crossbowman (lane L6b): the fitted helmet and plate shells (xb_parts.py, UVs from xb_parts_blender.py's
uv_atlas pass in work/l6b/parts/<part>_uv.glb) as rigid attachments in their joint's space (ORCHESTRATOR 4.3): the
bind-pose positions times the joint's inverse bind matrix of export/rob_crossbowman.glb.

Paint: with references_hd/helmets/<part>_basecolor.png (L1's masters projected onto the UVs) that map; until then a
stand-in from the part's groups (xb_parts.py), each triangle filled in UV space with its group's colour plus a soft
noise: steel crowns, darker bands and rims, gold bands and finial on C (Maestro xm1006). Metallic-roughness per
group too. 1024 px maps.
Writes export/rob_crossbowman_<out name>.glb: helm_a, helm_b, helm_c, pltop_l_c, pltop_r_c.
Usage: xb_attach.py [part ...]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(HERE.parent / 'claude_shared' / 'floor'))
import xb_mesh as xm  # noqa: E402
from glb_pose import Glb  # noqa: E402

PARTS = {'helm_a': 'helm_a', 'helm_b': 'helm_b', 'helm_c': 'helm_c',
         'pltop_l': 'pltop_l_c', 'pltop_r': 'pltop_r_c'}
STEEL, DARK, GOLD = (178, 180, 184), (120, 122, 126), (196, 152, 64)
COL = {'crown': STEEL, 'crown_rim': DARK, 'band': DARK, 'brim': STEEL, 'brim_roll': DARK, 'comb': DARK,
       'ridge': DARK, 'nasal': STEEL, 'finial': GOLD, 'plate': (200, 202, 206), 'plate_rim': DARK}
GOLD_C = {'band', 'finial', 'crown_rim'}   # C: gold bands (xm1006)
ROUGH = {'crown': 0.38, 'brim': 0.40, 'nasal': 0.38, 'plate': 0.34}
# metallic per part: B's and C's masters paint dark steel (median value 0.36), which at metallic 1 lit only by the
# surroundings' reflection read black in the review shots; half metal keeps their paint in sight
METAL = {'helm_b': 0.55, 'helm_c': 0.55}
SIZE = 1024
D = HERE / 'work' / 'l6b' / 'parts'
body = Glb(HERE / 'export' / 'rob_crossbowman.glb')
names = [n.get('name') for n in body.json['nodes']]
skin = body.json['skins'][0]
jn = [names[j] for j in skin['joints']]
IBM = np.asarray(body.accessor(skin['inverseBindMatrices']), np.float64).reshape(-1, 4, 4).transpose(0, 2, 1)

for part in (sys.argv[1:] or list(PARTS)):
    z = np.load(D / f'{part}.npz')
    joint = str(z['joint'])
    g = Glb(D / f'{part}_uv.glb')
    pr = g.json['meshes'][0]['primitives'][0]
    P = np.asarray(g.accessor(pr['attributes']['POSITION']), np.float64)
    UV = np.asarray(g.accessor(pr['attributes']['TEXCOORD_0']), np.float64)
    T = np.asarray(g.accessor(pr['indices'])).astype(np.int64).reshape(-1, 3)
    # group per triangle: nearest source triangle centroid
    src_c = z['pos'][z['tri']].mean(1)
    dist, near = cKDTree(src_c).query(P[T].mean(1))
    grp = z['grp'][near]
    master = HERE / 'references_hd' / 'helmets' / f'{part}_basecolor.png'
    gold = part == 'helm_c'
    rough = Image.new('L', (SIZE, SIZE), 140)
    metal = Image.new('L', (SIZE, SIZE), int(255 * METAL.get(part, 1.0)))
    base = Image.new('RGB', (SIZE, SIZE), STEEL)
    db, dr = ImageDraw.Draw(base), ImageDraw.Draw(rough)
    for t, gname in zip(T, grp):
        poly = [(float(u) * SIZE, float(v) * SIZE) for u, v in UV[t]]
        c = GOLD if gold and gname in GOLD_C else COL.get(str(gname), STEEL)
        db.polygon(poly, fill=c, outline=c)
        r = int(255 * ROUGH.get(str(gname), 0.5))
        dr.polygon(poly, fill=r, outline=r)
    if master.exists():
        base = Image.open(master).convert('RGB').resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    else:
        noise = np.random.default_rng(7).normal(0, 1, (SIZE // 8, SIZE // 8))
        n = np.asarray(Image.fromarray(((noise * 20) + 128).clip(0, 255).astype(np.uint8)).resize(
            (SIZE, SIZE), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(3)), np.float32) - 128
        base = Image.fromarray((np.asarray(base, np.float32) + n[..., None] * 0.35).clip(0, 255).astype(np.uint8))
    mr = Image.merge('RGB', (Image.new('L', (SIZE, SIZE), 0), rough, metal))
    k = jn.index(joint)
    Pj = (np.c_[P, np.ones(len(P))] @ IBM[k].T)[:, :3]
    p = xm.Part(part, Pj, T, UV, str(part))
    N = np.asarray(g.accessor(pr['attributes']['NORMAL']), np.float64) @ IBM[k][:3, :3].T
    p.nrm = N / np.linalg.norm(N, axis=1, keepdims=True)   # Blender's (smooth across UV seams)
    out = HERE / 'export' / f'rob_crossbowman_{PARTS[part]}.glb'
    ntri = xm.write_glb(out, PARTS[part], [p], {'base': base, 'mr': mr}, f'Crossbowman_{PARTS[part]}')
    print('ATTACH', out.name, 'on', joint, ntri, 'triangles; group match max', round(float(dist.max()) * 1000, 2),
          'mm; paint', 'master' if master.exists() else 'stand-in')
