"""Corrupted Elf B and C: project the head masters onto the body's own head (the face L1 refined, the old coif under
the hood: B's dark-red lining, C's blond hair) in the tier's body base colour texture.

Region: body triangles whose three vertices are weighted to B_Head at --min-weight or more (default 0.5), and only
texels no other body triangle also covers (a mirrored or shared chart keeps its old paint). Projection as
shell_paint.py (proj_views.py: front-most body surface, eroded id mask, best-facing view, sets in order). Painted texels
blend into the old texture over --feather texels (default 4) toward the region's edge inside the chart; the gutter
texels next to painted ones take their nearest painted colour. Writes the whole texture (<out png>, RGB at the
texture's size) and <out png>.json, plus <out png>_mask.png (white = painted).

--keep-skin d (default 0 = off): the face, ears and neck keep the old paint: texels whose old colour (5-texel mean) is
within d (Lab) of the skin's median (cheeks, nose and forehead texels), holes filled (eyes, brows, lips). Tried for B
and C (v6) and dropped: the old face is flat beside the masters', and the old braids' brown passes as skin.
--prefer 01_front=0.3: the front master wins where it sees a texel at cos 0.3 or more (proj_views.PREFER; the side
masters' eyes sit off the mesh's sockets and doubled them in profile). --joints B_Head,B_Neck: the region by the summed
weight of these joints (the neck and the old braids hanging on it, which the masters paint as skin, lining or hair).
--front-cut k: proj_views.FRONT_CUT (the nose tip, which the older sets' renders cut away but L1 painted).
--fill3d: head texels that no view paints (the old hair's flat top, seen only edge-on, through C's hood notch) take
the colour of the nearest painted texel in 3D.
The occluders per set are what the render kept (proj_views.render_drops: the quiver for head and bust, the old flat
top where the set dropped it).

Usage: body_head_paint.py <viewer glb> <out png> <views dir>[:<masters dir>] [...] [--min-weight w] [--feather n]
       [--keep-skin d] [--fill3d] [--prefer view=cos,...] [--joints J1,J2] [--front-cut k]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402
import proj_views as pv
if '--prefer' in sys.argv:             # <view>=<cos>[,<view>=<cos>]: see proj_views.PREFER
    _k = sys.argv.index('--prefer')
    pv.PREFER = {v: float(c) for v, c in (x.split('=') for x in sys.argv[_k + 1].split(','))}
    del sys.argv[_k:_k + 2]
JOINTS = ['B_Head']
if '--joints' in sys.argv:             # the region's weight: the sum over these joints (B_Head,B_Neck: the neck too)
    _k = sys.argv.index('--joints')
    JOINTS = sys.argv[_k + 1].split(',')
    del sys.argv[_k:_k + 2]
if '--front-cut' in sys.argv:          # in front of the head the views' round cut reaches k x its radius (the nose tip)
    _k = sys.argv.index('--front-cut')
    pv.FRONT_CUT = float(sys.argv[_k + 1])
    del sys.argv[_k:_k + 2]  # noqa: E402

argv = sys.argv[1:]
opts = {'--min-weight': 0.5, '--feather': 4.0, '--keep-skin': 0.0}
FILL3D = '--fill3d' in argv
if FILL3D:
    argv.remove('--fill3d')
for k in list(opts):
    if k in argv:
        i = argv.index(k)
        opts[k] = float(argv[i + 1])
        del argv[i:i + 2]
GLB, OUT = argv[0], argv[1]
SETS = argv[2:]
g = Glb(GLB)
doc = g.doc
mats = [m['name'] for m in doc['materials']]
names = [n.get('name') for n in doc['nodes']]
skin = doc['skins'][0]
head_j = next(k for k, j in enumerate(skin['joints']) if names[j] == 'B_Head')
body_mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
prims = doc['meshes'][body_mesh]['primitives']
body = next(p for p in prims if mats[p['material']].startswith('M154_'))
mat = doc['materials'][body['material']]
src = doc['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]['source']
base = np.asarray(g.image(src).convert('RGB'), dtype=float) / 255
S = base.shape[0]
assert base.shape[:2] == (S, S)

P = g.accessor(body['attributes']['POSITION']).astype(float)
N = g.accessor(body['attributes']['NORMAL']).astype(float)
UV = g.accessor(body['attributes']['TEXCOORD_0']).astype(float)
T = g.accessor(body['indices']).reshape(-1, 3)
J = g.accessor(body['attributes']['JOINTS_0']).astype(int)
Wt = g.accessor(body['attributes']['WEIGHTS_0']).astype(float)
jsel = [k for k, j in enumerate(skin['joints']) if names[j] in JOINTS]
hw = (Wt * np.isin(J, jsel)).sum(1) / np.maximum(Wt.sum(1), 1e-9)
reg = (hw[T] >= opts['--min-weight']).all(1)
print(mats[body['material']], 'texture', S, 'head-region triangles', int(reg.sum()), 'of', len(T))

have_all, _, _, _ = pv.texels(S, P, T, UV, N)
have_other, _, _, _ = pv.texels(S, P, T[~reg], UV, N)
have_reg, TP, TN, _ = pv.texels(S, P, T[reg], UV, N)
shared = have_other[have_reg]                      # per region texel: another triangle covers it too
print('region texels', int(have_reg.sum()), 'shared with other triangles', int(shared.sum()))

occ_prims = [p for p in prims if not mats[p['material']].startswith('Elf_Hidden')]
occ = [(g.accessor(p['attributes']['POSITION']).astype(float), g.accessor(p['indices']).reshape(-1, 3))
       for p in occ_prims]
own_ids = [k for k, p in enumerate(occ_prims) if p is body]
drop_cache = {}


def occ_for(cams):
    key = (cams.get('mode'), tuple(sorted({k for k, _, _ in cams.get('dropped', [])})))
    if key not in drop_cache:
        out = []
        for p, (Po, To) in zip(occ_prims, occ):
            out.append((Po, To[~pv.render_drops(g, p, cams)]) if p is body else (Po, To))
        drop_cache[key] = out
        print('occluders for', key, 'body triangles', len(out[own_ids[0]][1]), 'of', len(occ[own_ids[0]][1]))
    return drop_cache[key]


colour, got, report = pv.project(SETS, TP, TN, occ, own_ids, pv.head_point(g), occ_for=occ_for)
got &= ~shared
keep = np.zeros(len(TP), bool)
if opts['--keep-skin'] > 0:
    from labcolor import rgb2lab
    lab = rgb2lab(ndimage.uniform_filter(base, size=(5, 5, 1)))
    gx, gz, gy = TP[:, 0], -TP[:, 1], TP[:, 2]          # Blender (x, -z, y) back to glTF x, z, y
    front = (gz > 0.11) & (np.abs(gx) < 0.045) & (gy > 1.41) & (gy < 1.47)
    lab_reg = lab[have_reg]
    ref = np.median(lab_reg[front], axis=0)
    skin_img = np.zeros((S, S), bool)
    skin_img[have_reg] = np.linalg.norm(lab_reg - ref, axis=1) < opts['--keep-skin']
    skin_img = ndimage.binary_opening(skin_img, iterations=2)
    skin_img = ndimage.binary_fill_holes(skin_img) & have_reg
    keep = skin_img[have_reg]
    print('skin kept', int(keep.sum()), 'texels; reference Lab', np.round(ref, 1))
    got &= ~keep
if FILL3D:
    from scipy.spatial import cKDTree
    need = ~got & ~keep & ~shared
    if got.any() and need.any():
        _, nn = cKDTree(TP[got]).query(TP[need])
        colour[np.flatnonzero(need)] = colour[np.flatnonzero(got)[nn]]
        got = got | need
        report['fill3d'] = int(need.sum())

painted = np.zeros((S, S), bool)
paint = np.zeros((S, S, 3))
idx = np.flatnonzero(have_reg.ravel())
painted.ravel()[idx[got]] = True
paint.reshape(-1, 3)[idx[got]] = colour[got]
# feather toward chart texels that keep their old paint
keep = have_all & ~painted
dist = ndimage.distance_transform_edt(~keep)
alpha = np.where(painted, np.clip(dist / max(opts['--feather'], 1e-6), 0, 1), 0.0)
out = base * (1 - alpha[..., None]) + paint * alpha[..., None]
# gutters next to painted texels: the nearest chart texel's colour (painted or not)
d_chart, (iy, ix) = ndimage.distance_transform_edt(~have_all, return_indices=True)
near_painted = ndimage.binary_dilation(painted, iterations=6) & ~have_all
out[near_painted] = out[iy[near_painted], ix[near_painted]]
Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)).save(OUT)
Image.fromarray((painted * 255).astype(np.uint8)).save(OUT[:-4] + '_mask.png')
json.dump({'region_texels': int(have_reg.sum()), 'shared': int(shared.sum()), 'painted': int(painted.sum()),
           'per_set': report, **{k.strip('-'): v for k, v in opts.items()}}, open(OUT + '.json', 'w'), indent=1)
print('WROTE', OUT, 'painted', int(painted.sum()), report)
