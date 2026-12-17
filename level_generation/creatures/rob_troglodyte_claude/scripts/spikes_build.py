#!/usr/bin/env python3
"""Dorsal spikes for tiers B and C (coordinator 2026-12-11: "Maestro's B has a row of tan horn spikes along the spine
and the top of the head, and C has green spines along the back plus a head crest ... tapered cones, about 6 on B and
about 8 on C ... Weight each spike rigidly to its spine or head bone. Show them per tier (B and C only; A has none)
through a transparent material on A, as the dwarf's horns").

Built by script (scripts/spikes.json), not by hand: each spike is a collar sleeve (closed cylinder, its lower part sunk
"embed" into the body, per spike or the file's default) and a horn (closed tapered cone, radius rb (1 - f)^0.85, bending backward by `curve` degrees over
its length), both closed and outward-wound. Placement in the Standing pose at 0 s: the root on the dorsal line at
x = 0 (a ray down onto the LOD0 body and head), the axis the surface normal there (area-weighted face normals within
4 cm, lateral part removed) turned `tilt` degrees backward. All vertices of a spike share one weight set: the skin's own blend at the root (the axial
joints only: head, neck, spine, pelvis), so the spike moves as one piece with the body under it (a single joint left
the lower-back collars 1.6-1.8 cm off the skin); positions go into the bind pose through that blend's matrix at the
placement pose, so the spike sits exactly where placed in Standing.

Per tier one primitive in every mesh (LOD0-3 at spikes.json "lods" resolutions, and each shadow mesh at its LOD's),
material Spike_<T> on that tier's variant and Spike_Hidden (Spike_B with alphaMode MASK and base colour alpha 0) on
the others and as the default, so tier A shows none. Paint: a 32 x 256 strip per tier (v: collar 0-0.2, horn
0.22-1 from root to tip) from Maestro's colours (xm1215/xm1216 spike and collar pixels): B bone-tan, its tip darker, on
a red-brown collar; C green to a lighter yellow-green tip on an orange collar.
Usage: spikes_build.py <in glb> <out glb> [--spec scripts/spikes.json]"""
import argparse
import copy
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / 'claude_shared' / 'floor'))
from glb import Glb, png  # noqa: E402
import glb_pose  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('out')
ap.add_argument('--spec', default=str(HERE / 'spikes.json'))
ap.add_argument('--profile', action='store_true', help='print the dorsal line (z, y, normal, joint) and stop')
o = ap.parse_args()
SPEC = json.loads(Path(o.spec).read_text())
EMBED = SPEC['embed']

g = Glb(o.src)
doc = g.doc
variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]

# --- placement pose -------------------------------------------------------------------------------------------
pg = glb_pose.Glb(Path(o.src))
pm = glb_pose.Model(pg)
names = [n.get('name') for n in pg.json['nodes']]
clip, t0 = SPEC['pose']
world = pm.world(pm.sample(clip, t0))
palette = world[pm.joints] @ pm.inverse_binds
posed = pm.skinned_positions(world)
X = np.concatenate([p for p, _ in posed[:2]])
T, J, Wt, off = [], [], [], 0
for (p, tri), pr in zip(posed[:2], pm.primitives[:2]):
    T.append(tri + off)
    J.append(pr['joints'])
    Wt.append(pr['weights'])
    off += len(p)
T = np.concatenate(T)
J = np.concatenate(J)
Wt = np.concatenate(Wt)
A, B, C = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
FN = np.cross(B - A, C - A)
FA = np.linalg.norm(FN, axis=1)
FN = FN / np.maximum(FA[:, None], 1e-12)
FC = (A + B + C) / 3


AXIAL = {'Bip01 Head', 'Bip02 Neck', 'Bip02 Spine3', 'Bip02 Spine2', 'Bip01 Spine1', 'Bip02 Spine', 'Bip01 Pelvis'}


def dorsal(z):
    """highest hit of a vertical ray at x = 0, z; returns point, smoothed normal and the spike's weights (skin indices,
    weights): the skin's blend at the root over the axial joints (head, neck, spine, pelvis)"""
    orig = np.array([0.0, 3.0, z])
    d = np.array([0.0, -1.0, 0.0])
    e1, e2 = B - A, C - A
    h = np.cross(d, e2)
    a = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(a) > 1e-12
    f = np.where(ok, 1.0 / np.where(ok, a, 1), 0)
    s = orig - A
    u = f * np.einsum('ij,ij->i', s, h)
    q = np.cross(s, e1)
    v = f * (q @ d)
    t = f * np.einsum('ij,ij->i', e2, q)
    hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
    if not hit.any():
        raise SystemExit(f'no dorsal surface at z={z}')
    k = np.flatnonzero(hit)[np.argmin(t[hit])]
    p = orig + d * t[k]
    n0 = FN[k] if FN[k][1] > 0 else -FN[k]
    # neighbours on the same outer sheet: within 4 cm and facing the hit face's way (the open mouth's palate and
    # teeth lie close under the head's top)
    near = (np.linalg.norm(FC - p, axis=1) < 0.04) & (FN @ n0 > 0.3)
    n = (FN[near] * FA[near, None]).sum(0)
    n[0] = 0.0
    n /= np.linalg.norm(n)
    # one weight set for the whole spike: the skin's own blend at the root point (barycentric over the hit face),
    # kept to the axial joints and their four largest; a single joint left the collars of B5 and C8 1.6-1.8 cm off
    # the lower back in Walking and Search (spike_roots.py), where the skin blends Spine1, Spine and the pelvis
    bary = np.array([1 - u[k] - v[k], u[k], v[k]])
    wsum = np.zeros(len(pm.joints))
    for bw, vtx in zip(bary, T[k]):
        np.add.at(wsum, J[vtx], bw * Wt[vtx])
    allowed = np.array([names[pm.joints[i]] in AXIAL for i in range(len(pm.joints))])
    wsum = np.where(allowed, wsum, 0.0)
    top = np.argsort(-wsum)[:4]
    top = top[wsum[top] > 0.02]
    return p, n, (top, wsum[top] / wsum[top].sum())


def rot_toward_back(n, deg):
    """turn n backward (toward -z) by deg about the lateral (x) axis"""
    back = np.array([0.0, 0.0, -1.0]) - n * n[2] * -1.0
    back = np.array([0.0, 0.0, -1.0]) - n * np.dot(n, [0.0, 0.0, -1.0])
    if np.linalg.norm(back) < 1e-6:
        return n
    back /= np.linalg.norm(back)
    th = np.radians(deg)
    return np.cos(th) * n + np.sin(th) * back


def ring_frame(t):
    e1 = np.array([1.0, 0.0, 0.0]) - t * t[0]
    e1 /= np.linalg.norm(e1)
    return e1, np.cross(t, e1)


def spike_mesh(base, axis, sp, n_rad, n_len):
    """positions, normals, uvs, triangles of one spike (collar + horn), outward wound"""
    P, N, UV, TR = [], [], [], []

    def add(p, n, uv):
        P.append(p); N.append(n); UV.append(uv)
        return len(P) - 1

    rc, hc, rb, L = sp['rc'], sp['hc'], sp['rb'], sp['len']
    e1, e2 = ring_frame(axis)
    ang = np.linspace(0, 2 * np.pi, n_rad + 1)
    # collar: side
    bot = base - axis * sp.get('embed', EMBED)
    top = base + axis * hc
    ring_b, ring_t = [], []
    for k, a in enumerate(ang):
        r = np.cos(a) * e1 + np.sin(a) * e2
        ring_b.append(add(bot + rc * r, r, (k / n_rad, 0.0)))
        ring_t.append(add(top + rc * r, r, (k / n_rad, 0.2)))
    for k in range(n_rad):
        TR += [(ring_b[k], ring_b[k + 1], ring_t[k + 1]), (ring_b[k], ring_t[k + 1], ring_t[k])]
    # collar caps
    cb = add(bot, -axis, (0.5, 0.0))
    ct = add(top, axis, (0.5, 0.2))
    capb = [add(bot + rc * (np.cos(a) * e1 + np.sin(a) * e2), -axis, (k / n_rad, 0.0)) for k, a in enumerate(ang)]
    capt = [add(top + rc * (np.cos(a) * e1 + np.sin(a) * e2), axis, (k / n_rad, 0.2)) for k, a in enumerate(ang)]
    for k in range(n_rad):
        TR += [(cb, capb[k + 1], capb[k]), (ct, capt[k], capt[k + 1])]
    # horn: centreline bending backward
    start = base + axis * (hc - 0.006)
    back = np.array([0.0, 0.0, -1.0]) - axis * np.dot(axis, [0.0, 0.0, -1.0])
    back = back / np.linalg.norm(back) if np.linalg.norm(back) > 1e-6 else ring_frame(axis)[1]
    phi = np.radians(sp['curve'])
    fs = np.linspace(0, 1, n_len + 1)
    sub = np.linspace(0, 1, 200)
    dirs = np.cos(phi * sub)[:, None] * axis + np.sin(phi * sub)[:, None] * back
    cum = np.vstack([np.zeros(3), np.cumsum((dirs[1:] + dirs[:-1]) / 2 * (sub[1] - sub[0]) * L, axis=0)])
    rings = []
    for f in fs[:-1]:
        c = start + np.array([np.interp(f, sub, cum[:, i]) for i in range(3)])
        t = np.cos(phi * f) * axis + np.sin(phi * f) * back
        t /= np.linalg.norm(t)
        f1, f2 = ring_frame(t)
        r = rb * (1 - f) ** 0.85
        slope = 0.85 * rb * (1 - f) ** -0.15 / L if f < 1 else 0
        ring = []
        for k, a in enumerate(ang):
            rad = np.cos(a) * f1 + np.sin(a) * f2
            nn = rad + slope * t
            ring.append(add(c + r * rad, nn / np.linalg.norm(nn), (k / n_rad, 0.22 + 0.78 * f)))
        rings.append(ring)
    tip_c = start + cum[-1]
    t_end = np.cos(phi) * axis + np.sin(phi) * back
    tip = [add(tip_c, t_end, ((k + 0.5) / n_rad, 1.0)) for k in range(n_rad)]
    for j in range(len(rings) - 1):
        for k in range(n_rad):
            a0, a1, b0, b1 = rings[j][k], rings[j][k + 1], rings[j + 1][k], rings[j + 1][k + 1]
            TR += [(a0, a1, b1), (a0, b1, b0)]
    for k in range(n_rad):
        TR.append((rings[-1][k], rings[-1][k + 1], tip[k]))
    hb = add(start, -axis, (0.5, 0.22))
    hcap = [add(start + rb * (np.cos(a) * e1 + np.sin(a) * e2), -axis, (k / n_rad, 0.22)) for k, a in enumerate(ang)]
    # the horn's base ring frame uses the start tangent (= axis), the same as e1/e2
    for k in range(n_rad):
        TR.append((hb, hcap[k + 1], hcap[k]))
    P, N, UV, TR = np.array(P), np.array(N), np.array(UV), np.array(TR)
    vol = np.einsum('ij,ij->i', P[TR[:, 0]], np.cross(P[TR[:, 1]], P[TR[:, 2]])).sum() / 6
    assert vol > 0, f'spike wound inward (volume {vol})'
    return P, N, UV, TR


def strip(colors):
    """32 x 256 RGBA strip: collar rows v 0-0.2, horn v 0.22-1 (root to tip); light streaks along the horn"""
    H, Wd = 256, 32
    img = np.zeros((H, Wd, 3))
    rng = np.random.default_rng(7)
    col = np.array(colors['collar'], float)
    horn = np.array(colors['horn'], float)
    for y in range(H):
        v = (y + 0.5) / H                          # glTF uv (0, 0) is the image's top-left: row 0 is v = 0
        if v <= 0.21:
            f = v / 0.21
            c = col[0] * (1 - f) + col[1] * f if f < 0.5 else col[1] * (1 - (f - 0.5) * 2) + col[2] * (f - 0.5) * 2
        else:
            f = (v - 0.22) / 0.78
            stops = np.linspace(0, 1, len(horn))
            c = np.array([np.interp(f, stops, horn[:, i]) for i in range(3)])
        img[y] = c
    streak = rng.normal(0, 1, (1, Wd))
    streak = np.repeat(streak, H, 0)
    img *= (1 + 0.05 * streak[..., None] + 0.03 * rng.normal(0, 1, (H, Wd, 1)))
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB')


def new_view(data, target=None):
    view = {'buffer': 0, 'byteLength': len(data)}
    if target:
        view['target'] = target
    doc['bufferViews'].append(view)
    vi = len(doc['bufferViews']) - 1
    g.views[vi] = data
    return vi


def new_accessor(arr, ctype, kind, target=34962, minmax=False):
    arr = np.ascontiguousarray(arr.astype({5126: np.float32, 5125: np.uint32, 5123: np.uint16}[ctype]))
    acc = {'bufferView': new_view(arr.tobytes(), target), 'componentType': ctype, 'count': int(len(arr)),
           'type': kind}
    if minmax:
        flat = arr.reshape(len(arr), -1)
        acc['min'] = flat.min(0).tolist()
        acc['max'] = flat.max(0).tolist()
    doc['accessors'].append(acc)
    return len(doc['accessors']) - 1


# --- materials and textures --------------------------------------------------------------------------------------
mat_of = {}
for tier, ts in SPEC['tiers'].items():
    im = strip(ts['colors'])
    im.save(HERE.parent / 'textures' / f'spikes_{tier}.png')
    doc['images'].append({'name': f'spikes_{tier}', 'mimeType': 'image/png', 'bufferView': new_view(png(im))})
    doc['textures'].append({'source': len(doc['images']) - 1})
    doc['materials'].append({'name': f'Spike_{tier.upper()}',
                             'pbrMetallicRoughness': {'baseColorFactor': [1.0, 1.0, 1.0, 1.0], 'metallicFactor': 0,
                                                      'roughnessFactor': 0.55,
                                                      'baseColorTexture': {'index': len(doc['textures']) - 1}},
                             'alphaMode': 'OPAQUE', 'doubleSided': False, 'extras': {'openyamm_specular': 0.2}})
    mat_of[tier] = len(doc['materials']) - 1
hidden = copy.deepcopy(doc['materials'][mat_of['b']])
hidden['name'] = 'Spike_Hidden'
hidden['alphaMode'] = 'MASK'
hidden['alphaCutoff'] = 0.5
hidden['pbrMetallicRoughness']['baseColorFactor'] = [1.0, 1.0, 1.0, 0.0]
doc['materials'].append(hidden)
HID = len(doc['materials']) - 1

if o.profile:
    for z in np.arange(0.2, -0.62, -0.01):
        try:
            p, n, j = dorsal(z)
        except SystemExit:
            continue
        print(f'z {z:+.2f} y {p[1]:.3f} normal {np.degrees(np.arctan2(-n[2], n[1])):+4.0f} deg back, joints '
              + ', '.join(f'{names[pm.joints[a]]} {b:.2f}' for a, b in zip(*j)))
    raise SystemExit(0)

# --- spikes per tier, per LOD ---------------------------------------------------------------------------------
body_mesh = next(n['mesh'] for n in doc['nodes'] if 'mesh' in n and 'skin' in n)
lod_meshes = [body_mesh] + doc['meshes'][body_mesh]['extras']['openyamm_lods']
shadow_meshes = doc['meshes'][body_mesh]['extras']['openyamm_shadow_lods']
placed = {}
report = []
for tier, ts in SPEC['tiers'].items():
    placed[tier] = []
    for i, sp in enumerate(ts['spikes']):
        p, n, j = dorsal(sp['z'])
        if 'weights' in sp:                       # a per-spike weight set (joint name: weight) instead of the skin's
            jw = [(names.index(k), v) for k, v in sp['weights'].items()]
            j = (np.array([pm.joints.index(a) for a, _ in jw]), np.array([v for _, v in jw]) / sum(v for _, v in jw))
        axis = rot_toward_back(n, sp['tilt'])
        placed[tier].append((p, axis, j))
        report.append(f"{tier.upper()}{i + 1} z {sp['z']:+.2f} root y {p[1]:.3f} normal {np.degrees(np.arctan2(-n[2], n[1])):+.0f} "
                      f"deg back, axis {np.degrees(np.arctan2(-axis[2], axis[1])):+.0f}, joints "
                      + ', '.join(f'{names[pm.joints[a]]} {b:.2f}' for a, b in zip(*j)))
print('\n'.join(report))

added = {}
for li, mi in enumerate(lod_meshes + shadow_meshes):
    lod = li if li < len(lod_meshes) else li - len(lod_meshes)
    n_rad, n_len = SPEC['lods'][str(lod)]
    mesh = doc['meshes'][mi]
    proto = mesh['primitives'][0]
    idx_type = doc['accessors'][proto['indices']]['componentType']
    for tier, ts in SPEC['tiers'].items():
        Ps, Ns, UVs, Js, TRs, off = [], [], [], [], [], 0
        for sp, (p, axis, j) in zip(ts['spikes'], placed[tier]):
            P, N, UV, TR = spike_mesh(p, axis, sp, n_rad, n_len)
            # outward by construction (rings counter-clockwise about the axis, caps facing out); checked below
            # into the bind pose of the spike's blend (its matrix at the placement pose), so it sits where placed
            S = np.einsum('k,kij->ij', j[1], palette[j[0]])
            Si = np.linalg.inv(S)
            Pb = (np.c_[P, np.ones(len(P))] @ Si.T)[:, :3]
            Nb = N @ Si[:3, :3].T
            Nb /= np.linalg.norm(Nb, axis=1, keepdims=True)
            jw = np.zeros((len(P), 2, 4))
            jw[:, 0, :len(j[0])] = j[0]
            jw[:, 1, :len(j[1])] = j[1]
            Ps.append(Pb); Ns.append(Nb); UVs.append(UV); Js.append(jw); TRs.append(TR + off)
            off += len(P)
        P = np.concatenate(Ps); N = np.concatenate(Ns); UV = np.concatenate(UVs); JJ = np.concatenate(Js)
        TR = np.concatenate(TRs)
        joints = JJ[:, 0].astype(np.uint16)
        weights = JJ[:, 1].astype(np.float32)
        attrs = {}
        for key in proto['attributes']:
            if key == 'POSITION':
                attrs[key] = new_accessor(P, 5126, 'VEC3', minmax=True)
            elif key == 'NORMAL':
                attrs[key] = new_accessor(N, 5126, 'VEC3')
            elif key == 'TEXCOORD_0':
                attrs[key] = new_accessor(UV, 5126, 'VEC2')
            elif key == 'JOINTS_0':
                attrs[key] = new_accessor(joints, 5123, 'VEC4')
            elif key == 'WEIGHTS_0':
                attrs[key] = new_accessor(weights, 5126, 'VEC4')
            else:
                raise SystemExit(f'unexpected attribute {key}')
        ind = new_accessor(TR.reshape(-1), idx_type if len(P) < 65535 or idx_type == 5125 else 5125, 'SCALAR',
                           target=34963)
        vt = variants.index(ts['variant'])
        prim = {'attributes': attrs, 'indices': ind, 'material': HID, 'mode': 4,
                'extensions': {'KHR_materials_variants': {'mappings': [
                    {'material': mat_of[tier], 'variants': [vt]},
                    {'material': HID, 'variants': [k for k in range(len(variants)) if k != vt]}]}}}
        mesh['primitives'].append(prim)
        added.setdefault(mesh['name'], []).append(f'{tier}:{len(TR)}')
g.save(o.out)
print('SPIKES added (triangles per tier primitive):', added)
print('WROTE', o.out)
