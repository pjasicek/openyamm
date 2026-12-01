#!/usr/bin/env python3
"""Rigid attachment (the shaman's horned skull helm, xeen_orc_helm.glb) reduced with mpqem.py's Prim on one pose (the
rest), so every corner stays a source glTF vertex (position, UV, normal exact) and the painted atlas stays valid:
chart guard (MP_CHART), the UV audit's own chart test (MP_AUDIT), shading-normal guard (MP_NRM), texture guard on the
base colour, distance guard MP_DMAX_MM. Kept exactly: pieces of up to SMALL faces (teeth, feathers, studs), spike tips
(interior vertices whose corner angles sum below TIP degrees: horn points, tooth points) and the bounding extremes
along 13 directions (LOD bounds, picking height).
LOD0 = the main shell at RATIO; LOD1 = the creature project's route (Blender Decimate 0.5 of LOD0, helm_lod1_blend.py); LOD2/LOD3 stay the installed meshes (550 / 169, already lean).
Props (spear, sword, staff, shield) use the same script: GRIP=<m> also keeps every face whose corners all lie within
GRIP of the grip centre along the prop's +Y axis (prop space: origin at the grip centre), so the fitted fist band is exact.
Usage: helm_qem.py <in.glb> <out.glb> <ratio>   (env MP_DMAX_MM, SMALL=180, TIP=200, GRIP=0)"""
import io
import json
import os
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
os.environ.setdefault('MP_NODE', 'Helm')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1] / 'claude_shared'))
import mpqem as M  # noqa: E402
import glbpack as GP  # noqa: E402
import bglbio  # noqa: E402
import common_sets as C  # noqa: E402
import reduction_uv_audit as RA  # noqa: E402

src, out, ratio = sys.argv[1], sys.argv[2], float(sys.argv[3])
SMALL = int(os.environ.get('SMALL', '180')); TIP = float(os.environ.get('TIP', '200'))
doc, binary = GP.read(src)
pr = bglbio.prims(doc, bytes(binary), 0)[0]
P, UV, T = pr['POSITION'].astype(np.float64), pr['TEXCOORD_0'].astype(np.float64), pr['T']
n = len(P); name = doc['materials'][doc['meshes'][0]['primitives'][0]['material']]['name']
im = doc['images'][doc['textures'][doc['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]
v = doc['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0)
base = Image.open(io.BytesIO(bytes(binary[o:o + v['byteLength']]))).convert('RGB')
tex = [ndimage.gaussian_filter(np.asarray(base, np.float32), (1.5, 1.5, 0))]
M.AUDIT[name] = RA.Charts([(UV, T)], base.size, 2)
M.CHART[name] = M.chart_masks([{'material': name, 'TEXCOORD_0': UV, 'T': T}])[name]
nn = pr['NORMAL'].astype(np.float64); M.NRM[name] = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
J = np.zeros((n, 4), np.int64); W = np.zeros((n, 4)); W[:, 0] = 1
# pieces and small-piece keep
key = np.round(P, 6); _, tp = np.unique(key, axis=0, return_inverse=True); tp = tp.reshape(-1)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
tt = tp[T]; e = np.r_[tt[:, [0, 1]], tt[:, [1, 2]], tt[:, [2, 0]]]
_, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(tp.max() + 1,) * 2), directed=False)
fl = lab[tt[:, 0]]; cnt = np.bincount(fl); small = cnt[fl] <= SMALL
# spike tips: interior topological vertices with a small corner-angle sum
ang = np.zeros(tp.max() + 1)
for k in range(3):
    a, b, c = P[T[:, k]], P[T[:, (k + 1) % 3]], P[T[:, (k + 2) % 3]]
    u_, w_ = b - a, c - a
    cosv = (u_ * w_).sum(1) / np.maximum(np.linalg.norm(u_, axis=1) * np.linalg.norm(w_, axis=1), 1e-20)
    np.add.at(ang, tt[:, k], np.degrees(np.arccos(np.clip(cosv, -1, 1))))
tipv = ang < TIP
dirs = [np.array(d, float) for d in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, -1, 0), (1, 0, 1), (1, 0, -1), (0, 1, 1),
                                     (0, 1, -1), (1, 1, 1), (1, 1, -1), (1, -1, 1), (-1, 1, 1))]
ext = set()
for d in dirs:
    s = P @ d; ext |= {int(tp[s.argmax()]), int(tp[s.argmin()])}
GRIP = float(os.environ.get('GRIP', '0'))
if GRIP > 0:
    small = small | (np.abs(P[T][..., 1]) < GRIP).all(1)
    print('GRIP band faces kept', int((np.abs(P[T][..., 1]) < GRIP).all(1).sum()), flush=True)
lockt = tipv.copy(); lockt[list(ext)] = True
lockv = lockt[tp]
print('HELM', name, 'faces', len(T), 'small pieces faces', int(small.sum()), 'tip vertices', int(tipv.sum()), 'extremes', len(ext), flush=True)


def cut(faces, keep, r, label):
    log = []
    prim = M.Prim(f'{name}/0', P, UV, faces.copy(), J, W, P[None], keep, lockv, tex)
    t_, _ = prim.run(r, log)
    for line in log:
        print(' ', label, line, flush=True)
    return t_


lod0 = cut(T, small, ratio, 'LOD0')
r1 = max(0.05, (0.5 * len(lod0)) / len(lod0))
# LOD1: the creature project's route (Blender Decimate collapse 0.5 of LOD0, UVs kept; helm_lod1_blend.py), run on the
# reduced LOD0 (positions in the helm's own glTF space, no axis change: the script only reads and writes arrays)
import subprocess
u0 = np.unique(lod0); r0 = -np.ones(n, np.int64); r0[u0] = np.arange(len(u0))
tmp = HERE.parent / 'work' / 'helm' / f'{Path(out).stem}_lod0.npz'; tmp1 = tmp.with_name(tmp.stem + '_lod1.npz')
np.savez(tmp, P=P[u0], N=pr['NORMAL'][u0], UV=UV[u0], F=r0[lod0])
subprocess.run(['flock', str(HERE.parent / 'work' / 'blender.lock'), '/snap/bin/blender', '--background', '--factory-startup', '--threads', '4',
                '--python-exit-code', '1', '--python', str(HERE / 'helm_lod1_blend.py'), '--', str(tmp), str(tmp1), '0.5'],
               check=True, capture_output=True)
L1 = np.load(tmp1)
print('COUNTS LOD0', len(T), '->', len(lod0), 'LOD1', len(L1['F']), flush=True)
np.savez(HERE.parent / 'work' / 'helm' / f'{Path(out).stem}_faces.npz', lod0=lod0, lod1=L1['F'])
# write: LOD0 indexes the compacted source vertices (every attribute byte for byte); LOD1 gets its own accessors
used = np.unique(lod0); remap = -np.ones(n, np.int64); remap[used] = np.arange(len(used))
p0 = doc['meshes'][0]['primitives'][0]; attrs = {}
for sem, i in p0['attributes'].items():
    attrs[sem] = GP.append(doc, binary, doc['accessors'][i], GP.raw_rows(doc, binary, i)[used]); GP.set_minmax(doc, binary, attrs[sem])


def put_indices(p, faces, nv):
    ct = 5123 if nv < 65536 else 5125
    p['indices'] = GP.append(doc, binary, {'componentType': ct, 'type': 'SCALAR'},
                             faces.reshape(-1).astype(np.uint16 if ct == 5123 else np.uint32).reshape(-1, 1))


for p in doc['meshes'][0]['primitives']:
    p['attributes'] = dict(attrs); put_indices(p, remap[lod0], len(used))
lod1_mesh = doc['meshes'][0]['extras']['openyamm_lods'][0]
a1 = {}
for sem, key in (('POSITION', 'P'), ('NORMAL', 'N'), ('TEXCOORD_0', 'UV')):
    tmpl = doc['accessors'][p0['attributes'][sem]]
    a1[sem] = GP.append(doc, binary, {'componentType': 5126, 'type': tmpl['type']}, np.asarray(L1[key], np.float32)); GP.set_minmax(doc, binary, a1[sem])
for p in doc['meshes'][lod1_mesh]['primitives']:
    assert set(p['attributes']) == set(a1), p['attributes']
    p['attributes'] = dict(a1); put_indices(p, L1['F'], len(L1['P']))
doc, binary = GP.compact(doc, binary)
GP.write(out, doc, binary)
print('WROTE', out)
