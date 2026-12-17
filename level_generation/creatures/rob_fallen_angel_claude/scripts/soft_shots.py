"""Forearm sweep (rob_fix_fa, 2026-12-12): a small numpy rasteriser for forearm close-ups without Blender (the shared
Blender slots were held by long UV jobs). LOD0 colour primitives only (no LOD1-3, no shadow meshes), posed by
glb_pose (the floor tools' skinning), orthographic, z-buffered, base colour sampled bilinearly at the default material
(variant 0), Lambert + ambient light; 'clay' draws one grey. Same view names and file names as forearm_shots.py:
<out>_<pose>_<arm>_<view>_<tex|clay>.png, and <out>_head_<view>_<mode>.png for the pose 'head'.
Usage: soft_shots.py <glb> <out prefix> <pose> [<pose> ...]   pose: rest | head | Clip@seconds
Env FA_MODES=tex,clay (also parts: one colour per mesh part), FA_VIEWS=front,quarter,side,back, FA_SCALE=0.5 (m across),
FA_SIZE=900, FA_NORMALS=stored
(the GLB's normals, skinned) or welded (recomputed from the posed faces)."""
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402
from forearm_probe import kind_of, side_of  # noqa: E402

path, out, poses = sys.argv[1], sys.argv[2], sys.argv[3:]
modes = os.environ.get('FA_MODES', 'tex,clay').split(',')
all_views = {'front': 0.0, 'quarter': 35.0, 'side': 90.0, 'back': 180.0}
views = [(v, all_views[v]) for v in os.environ.get('FA_VIEWS', 'front,quarter,side,back').split(',')]
SCALE = float(os.environ.get('FA_SCALE', '0.5'))
SIZE = int(os.environ.get('FA_SIZE', '900'))
PICK = [tuple(int(v) for v in p.split(',')) for p in os.environ.get('FA_PICK', '').split(';') if p]
STORED = os.environ.get('FA_NORMALS', 'stored') == 'stored'      # the GLB's own normals (as the engine)
os.makedirs(os.path.dirname(out), exist_ok=True)
g = glb_pose.Glb(path)
model = glb_pose.Model(g)
doc = g.json
nodes = doc['nodes']
# colour primitives of LOD0 with UVs and base colour images, in skinning order
prims = []
for index in model.order:
    node = nodes[index]
    if 'mesh' not in node:
        continue
    mesh = doc['meshes'][node['mesh']]
    nm = (mesh.get('name') or '') + (node.get('name') or '')
    found = re.search(r'LOD(\d)', nm, re.I)
    if (found and found.group(1) != '0') or 'shadow' in nm.lower():
        continue
    for p in mesh['primitives']:
        if p.get('mode', 4) != 4 or 'TEXCOORD_0' not in p['attributes']:
            continue
        a = p['attributes']
        img = None
        if 'material' in p:
            mat = doc['materials'][p['material']]
            bt = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            if bt:
                src = doc['textures'][bt['index']]['source']
                view = doc['bufferViews'][doc['images'][src]['bufferView']]
                import io
                raw = g.bin[view.get('byteOffset', 0):view.get('byteOffset', 0) + view['byteLength']]
                img = np.asarray(Image.open(io.BytesIO(raw)).convert('RGB'), np.float32) / 255
            ex = mat.get('extras', {})
            if 'openyamm_region_mask' in ex and img is not None:
                # tier colour as the engine's fs_model: per mask channel, the ramp at the linear luminance
                msrc = doc['textures'][ex['openyamm_region_mask']['index']]['source']      # a texture index
                mview = doc['bufferViews'][doc['images'][msrc]['bufferView']]
                mraw = g.bin[mview.get('byteOffset', 0):mview.get('byteOffset', 0) + mview['byteLength']]
                mask = np.asarray(Image.open(io.BytesIO(mraw)).convert('RGBA'), np.float32) / 255
                lin = img ** 2.2
                lum = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
                for ch, ramp in enumerate(ex.get('openyamm_region_ramps', [])[:4]):
                    lo, hi = ramp['range']
                    cols = np.array(ramp['colors'], np.float32)
                    pos_ = np.clip((lum - lo) / max(hi - lo, 1e-4), 0, 1) * (len(cols) - 1)
                    i0 = np.floor(pos_).astype(int)
                    i1 = np.minimum(i0 + 1, len(cols) - 1)
                    f = (pos_ - i0)[..., None]
                    rc = cols[i0] * (1 - f) + cols[i1] * f
                    lin = lin * (1 - mask[..., ch:ch + 1]) + rc * mask[..., ch:ch + 1]
                img = np.clip(lin, 0, 1) ** (1 / 2.2)
        e = {'node': index, 'pos': g.accessor(a['POSITION']).astype(np.float64),
             'uv': g.accessor(a['TEXCOORD_0']).astype(np.float64),
             'tri': g.accessor(p['indices']).astype(np.int64).reshape(-1, 3), 'img': img,
             'skinned': 'skin' in node and 'JOINTS_0' in a,
             'nrm': g.accessor(a['NORMAL']).astype(np.float64) if 'NORMAL' in a else None}
        if e['skinned']:
            e['j'] = g.accessor(a['JOINTS_0']).astype(np.int64)
            w = g.accessor(a['WEIGHTS_0']).astype(np.float64)
            e['w'] = w / np.maximum(w.sum(1, keepdims=True), 1e-12)
        prims.append(e)
jnames = [nodes[j].get('name', '') for j in model.joints]


def posed(world):
    pal = world[model.joints] @ model.inverse_binds
    outp = []
    for e in prims:
        h = np.concatenate([e['pos'], np.ones((len(e['pos']), 1))], 1)
        if e['skinned']:
            m = np.einsum('vk,vkij->vij', e['w'], pal[e['j']])
            outp.append(np.einsum('vij,vj->vi', m, h)[:, :3])
            if e['nrm'] is not None:
                e['pn'] = np.einsum('vij,vj->vi', m[:, :3, :3], e['nrm'])
        else:
            outp.append((h @ world[e['node']].T)[:, :3])
            if e['nrm'] is not None:
                e['pn'] = e['nrm'] @ world[e['node']][:3, :3].T
    return outp


def vertex_normals(P, T):
    key = np.round(P / 1e-4).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    acc = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        np.add.at(acc, inv[T[:, k]], fn)
    n = acc[inv]
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def sample(img, uv):
    h, w = img.shape[:2]
    x = np.clip((uv[:, 0] % 1.0) * w - 0.5, 0, w - 1.001)
    y = np.clip((uv[:, 1] % 1.0) * h - 0.5, 0, h - 1.001)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy) + img[y0 + 1, x0] * (1 - fx) * fy
            + img[y0 + 1, x0 + 1] * fx * fy)


PALETTE = np.array([[0.9, 0.3, 0.3], [0.3, 0.8, 0.3], [0.3, 0.4, 0.95], [0.9, 0.8, 0.2], [0.8, 0.3, 0.9],
                    [0.2, 0.85, 0.85], [0.95, 0.55, 0.2], [0.6, 0.6, 0.6], [0.5, 0.25, 0.1], [0.1, 0.4, 0.2]])


def part_ids(e):
    """Connected part per vertex (welded by rest position), for the 'parts' mode."""
    if 'comp' not in e:
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        key = np.round(e['pos'] / 1e-4).astype(np.int64)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        tw = inv[e['tri']]
        rows = np.concatenate([tw[:, 0], tw[:, 1], tw[:, 2]])
        cols = np.concatenate([tw[:, 1], tw[:, 2], tw[:, 0]])
        n = inv.max() + 1
        _, comp = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(n, n)), directed=False)
        e['comp'] = comp[inv]
    return e['comp']


def render(Ps, centre, d, mode):
    d = d / np.linalg.norm(d)
    up = np.array([0.0, 1.0, 0.0])
    right = np.cross(d, up)
    right /= np.linalg.norm(right)
    up = np.cross(right, d)
    light = -d * 0.6 + up * 0.6 + right * 0.3
    light /= np.linalg.norm(light)
    px = SIZE / SCALE
    zbuf = np.full((SIZE, SIZE), np.inf)
    col = np.zeros((SIZE, SIZE, 3))
    col[:] = (0.45, 0.47, 0.52)
    pick = np.full((SIZE, SIZE, 3), np.nan)          # u, v, triangle per pixel (FA_PICK)
    for e, P in zip(prims, Ps):
        T = e['tri']
        N = e['pn'] if STORED and e.get('pn') is not None else vertex_normals(P, T)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        q = P - centre
        sx = q @ right * px + SIZE / 2
        sy = SIZE / 2 - q @ up * px
        sz = q @ d
        tri_x, tri_y = sx[T], sy[T]
        keep = (tri_x.max(1) >= 0) & (tri_x.min(1) < SIZE) & (tri_y.max(1) >= 0) & (tri_y.min(1) < SIZE)
        for k in np.nonzero(keep)[0]:
            t = T[k]
            ax_, ay_ = sx[t], sy[t]
            x0, x1 = max(int(np.floor(ax_.min())), 0), min(int(np.ceil(ax_.max())), SIZE - 1)
            y0, y1 = max(int(np.floor(ay_.min())), 0), min(int(np.ceil(ay_.max())), SIZE - 1)
            if x1 < x0 or y1 < y0:
                continue
            xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (ay_[1] - ay_[2]) * (ax_[0] - ax_[2]) + (ax_[2] - ax_[1]) * (ay_[0] - ay_[2])
            if abs(den) < 1e-12:
                continue
            l0 = ((ay_[1] - ay_[2]) * (xs - ax_[2]) + (ax_[2] - ax_[1]) * (ys - ay_[2])) / den
            l1 = ((ay_[2] - ay_[0]) * (xs - ax_[2]) + (ax_[0] - ax_[2]) * (ys - ay_[2])) / den
            l2 = 1 - l0 - l1
            m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not m.any():
                continue
            z = l0 * sz[t[0]] + l1 * sz[t[1]] + l2 * sz[t[2]]
            yy, xx = (ys[m] - 0.5).astype(int), (xs[m] - 0.5).astype(int)
            zm = z[m]
            closer = zm < zbuf[yy, xx]
            if not closer.any():
                continue
            yy, xx, zm = yy[closer], xx[closer], zm[closer]
            b = np.stack([l0[m][closer], l1[m][closer], l2[m][closer]], 1)
            n = b @ N[t]
            n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
            n = np.where((n @ d)[:, None] > 0, -n, n)          # two-sided: face the camera
            shade = 0.42 + 0.7 * np.clip(n @ light, 0, 1)
            if mode == 'tex' and e['img'] is not None:
                c = sample(e['img'], b @ e['uv'][t])
            elif mode == 'parts':
                c = np.tile(PALETTE[part_ids(e)[t[0]] % len(PALETTE)], (len(yy), 1))
            else:
                c = np.tile([0.66, 0.64, 0.62], (len(yy), 1))
            zbuf[yy, xx] = zm
            if PICK:
                pick[yy, xx, :2] = b @ e['uv'][t]
                pick[yy, xx, 2] = k
            col[yy, xx] = np.clip(c * shade[:, None], 0, 1)
    for px_, py_ in PICK:
        u_, v_, k_ = pick[py_, px_]
        print(f'PICK {px_},{py_}: uv {u_:.4f},{v_:.4f} triangle {k_:.0f} rgb {(col[py_, px_] * 255).round()}')
    return Image.fromarray((col * 255 + 0.5).astype(np.uint8))


def bone_pos(world, side, kind):
    best = sorted([j for j, n in zip(model.joints, jnames) if side_of(n) == side and kind_of(n) == kind],
                  key=lambda j: len(nodes[j].get('name', '')))
    return world[best[0]][:3, 3]


for pose in poses:
    if pose in ('rest', 'head'):
        world = model.world({})
    else:
        clip, sec = pose.split('@')
        t0 = model.clip_times(clip)[0]
        world = model.world(model.sample(clip, t0 + float(sec)))
    Ps = posed(world)
    if pose == 'head':
        hj = next(j for j, n in zip(model.joints, jnames) if re.search(r'(^|[_ ])head$', n.lower()))
        centre = world[hj][:3, 3] + np.array([0.0, 0.08, 0.0])
        old = SCALE
        SCALE = 0.32
        for vname, az in (('front', 0.0), ('quarter', 40.0), ('profile', 90.0)):
            a = math.radians(az)
            d = np.array([-math.sin(a), -0.05, -math.cos(a)])   # glTF: the creature faces +Z
            for mode in ('tex', 'clay'):
                render(Ps, centre, d, mode).save(f'{out}_head_{vname}_{mode}.png')
        SCALE = old
        continue
    for side in ('R', 'L'):
        e = bone_pos(world, side, 'forearm')
        h = bone_pos(world, side, 'hand')
        centre = e * 0.55 + h * 0.45
        sign = 1.0 if centre[0] > 0 else -1.0
        for vname, az in views:
            a = math.radians(az) * sign
            d = np.array([-math.sin(a), -0.12, -math.cos(a)])
            for mode in modes:
                render(Ps, centre, d, mode).save(f'{out}_{pose.replace("@", "_")}_{side}_{vname}_{mode}.png')
    print('SOFT RENDERED', out, pose, flush=True)
