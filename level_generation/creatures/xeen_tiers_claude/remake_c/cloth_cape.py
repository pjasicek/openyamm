#!/usr/bin/env python3
"""A skinned cloth cape built into a copy of the body (remake_c polish pass, 2026-12-01): the Mad Dwarf's cloak and
Skeleton A's cape.

    cloth_cape.py <cloth spec.json> [--report report.json]

The rigid capes of the first pass (make_cape.py attachments) could not get out of the way of arms swinging behind the
back, kicking feet or a corpse lying on its face, because the engine's attachments are unskinned. Here the cape is a
primitive of the body itself, skinned to a grid of cloth bones:

- Particles on a grid (`columns` x `rows`) over the cape (make_cape.Cape's surface, u across, v down). Row 0 is the
  collar: it rides the carrier bone (`bone`, the upper spine), blending to the clavicles towards the sides
  (`side_bones`), so the cloak sits on the shoulders and moves with them.
- Every clip of the model is simulated (verlet, 240 Hz): gravity; stiff distance constraints down each column and
  across each row; a weak pull towards the designed shape carried rigidly by the spine bone (`shape`, which fades out
  over the death clip); collisions against capsules fitted to the body's own bones (radii measured from the vertices
  each bone carries) plus `margin`; the floor (y >= `floor`). Looping clips are run three times and their drift spread
  over the loop so the end meets the start; one-shot clips start from Standing's first frame and end back on it; Death
  starts from Standing, its last third is pulled into the settled corpse (collisions still on), and Dead holds the corpse, which is simulated
  with gravity and the floor until it rests (`settle_seconds`), the cloth lying flat.
- One bone per particle that has a particle below it, chained down each column (parent: the bone above; the collar
  bones' parent is the carrier). Each bone's rotation per frame takes its rest frame (down the column, across the row)
  to the simulated one; the collar bones also get a translation. Baked at 30 Hz as LINEAR channels into every clip.
- The cape mesh (make_cape.grid_mesh: a closed 6 mm shell, four LODs) gets weights from its (u, v): the two nearest
  columns of the bone of its row segment. Every LOD mesh and its shadow mesh get the primitive; its material has one
  KHR_materials_variants mapping per skin of the body (the colours in `skins`; other skins take `default_skin`'s).

Spec: make_cape's geometry keys (`top_y`, `centre`, `top`, `length`, `flare`, `back_swing`, `wrap_deg`, `pleats`,
`pleat_amp`, `collar_drop`, `skins`) plus
  {"body": "<installed source glb>", "out": "export/<name>.glb", "bone": "<carrier>",
   "side_bones": ["<left clavicle>", "<right clavicle>"], "columns": 9, "rows": 5, "shape": 0.012, "margin": 0.02,
   "floor": 0.012, "settle_seconds": 2.5, "default_skin": "<skin>",
   "collide_skip": ["<bone name prefix>", ...]}     # bones not used as colliders (fingers, toes, the jaw)
"""
import argparse
import copy
import json
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import scene_lib as sl                      # noqa: E402
import make_cape as mc                      # noqa: E402
from xeen_tiers import read, write          # noqa: E402

ROOT = HERE.parents[3]
FPS = 30.0
SUB = 8                                     # substeps per baked frame (240 Hz)
# Death is baked at 60 Hz: the cloth meets the floor fast there, and 30 Hz keys let the interpolated cape dip 11 cm
CLIP_FPS = {'Death': 60.0}


# The fastest a cloth bone may turn against its parent: the simulation's collisions can throw a hem strip over in
# one key (a pop); this is the cloth's own lag.
MAX_TURN_PER_SECOND = 900.0
DEATH_TURN_PER_SECOND = 2400.0


def rate_limit(q, max_deg, looping=False):
    """Limit each key's turn from the neighbouring key to max_deg, keeping the clip's first and last keys: one pass
    forwards from the first key, one backwards from the last, blended over the clip (so a one-shot clip still ends on
    the key the next clip starts from, and a loop's ends still meet)."""
    q = np.array(q, float)

    def one_way(seq):
        out = seq.copy()
        prev = seq[0]
        for k in range(1, len(seq)):
            target = seq[k] if np.dot(seq[k], prev) >= 0 else -seq[k]
            ang = np.degrees(2 * np.arccos(np.clip(abs(np.dot(prev, target)), 0, 1)))
            out[k] = sl.slerp(prev, target, min(1.0, max_deg / max(ang, 1e-9)))
            prev = out[k]
        return out

    fw = one_way(q)
    bw = one_way(q[::-1])[::-1]
    n = len(q)
    out = np.empty_like(q)
    for k in range(n):
        w = k / max(n - 1, 1)
        b = bw[k] if np.dot(fw[k], bw[k]) >= 0 else -bw[k]
        out[k] = sl.slerp(fw[k], b, w * w * (3 - 2 * w))
    return out


def clip_fps(clip):
    return CLIP_FPS.get(clip, FPS)
GRAVITY = np.array([0.0, -9.81, 0.0])


# ----------------------------------------------------------------------------------------------------------- body
class Body:
    def __init__(self, model, spec):
        self.m = model
        self.spec = spec
        self.carrier = model.by_name[spec['bone']]
        self.sides = [model.by_name[b] for b in spec.get('side_bones', [])]
        self.bind = model.worlds()
        bi = model.body_node()
        self.skin = model.doc['skins'][model.nodes[bi]['skin']]
        self.ibm = model.acc(self.skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.capsules = self.fit_capsules()

    def fit_capsules(self):
        """(joint node, child node or None, radius, end offset) per bone that carries vertices."""
        m = self.m
        skip = tuple(self.spec.get('collide_skip', []))
        pos = np.concatenate([m.acc(p['attributes']['POSITION']).astype(float)
                              for p in m.doc['meshes'][0]['primitives']])
        jn, wt = [], []
        for p in m.doc['meshes'][0]['primitives']:
            a, b = m.influences(p['attributes'])
            jn.append(a); wt.append(b)
        jn = np.concatenate(jn); wt = np.concatenate(wt)
        dominant = jn[np.arange(len(jn)), wt.argmax(1)]
        caps = []
        joints = self.skin['joints']
        for k, node in enumerate(joints):
            name = m.nodes[node].get('name', '')
            if skip and name.startswith(skip):
                continue
            verts = pos[dominant == k]
            if len(verts) < 12:
                continue
            a = self.bind[node][:3, 3]
            kids = [c for c in m.nodes[node].get('children', []) if c in joints]
            if kids:
                # the child farthest from the joint (the limb's direction, not a twist helper beside it)
                b = max((self.bind[c][:3, 3] for c in kids), key=lambda p: np.linalg.norm(p - a))
            else:
                # an end bone: along its vertices' spread from the joint
                far = verts[np.argmax(np.linalg.norm(verts - a, axis=1))]
                b = a + (far - a) * 0.8
            if np.linalg.norm(b - a) < 1e-4:
                b = a + np.array([0, 1e-3, 0])
            d = seg_dist(verts, a, b)
            radius = float(np.percentile(d, self.spec.get('radius_percentile', 85)))
            # the segment in the joint's own bind space, so it rides the bone
            inv = np.linalg.inv(self.bind[node])
            caps.append((node, inv[:3, :3] @ a + inv[:3, 3], inv[:3, :3] @ b + inv[:3, 3], radius, name))
        return caps

    def capsules_at(self, worlds):
        out = []
        for node, a, b, r, name in self.capsules:
            w = worlds[node]
            out.append((w[:3, :3] @ a + w[:3, 3], w[:3, :3] @ b + w[:3, 3], r))
        return out


def seg_dist(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)


# ----------------------------------------------------------------------------------------------------------- cloth
class Cloth:
    def __init__(self, spec, body):
        self.spec = spec
        self.body = body
        self.cape = mc.Cape(spec)
        self.nc, self.nr = spec.get('columns', 9), spec.get('rows', 5)
        self.us = np.linspace(-1, 1, self.nc)
        self.vs = np.linspace(0, 1, self.nr)
        U, V = np.meshgrid(self.us, self.vs, indexing='ij')           # nc x nr
        self.rest = self.cape.surface(U, V, mc.THICK / 2)              # model space, bind pose
        # collar weights: the carrier, blending to the clavicle of that side towards the edges
        self.side_w = np.clip(np.abs(self.us) * 1.3 - 0.3, 0, 1) * (0.7 if body.sides else 0.0)
        bind = body.bind
        self.rest_local = {}
        for c in range(self.nc):
            p = np.append(self.rest[c, 0], 1)
            self.rest_local[(c, 'carrier')] = (np.linalg.inv(bind[body.carrier]) @ p)[:3]
            for s in body.sides:
                self.rest_local[(c, s)] = (np.linalg.inv(bind[s]) @ p)[:3]
        inv_carrier = np.linalg.inv(bind[body.carrier])
        self.shape_local = self.rest @ inv_carrier[:3, :3].T + inv_carrier[:3, 3]
        self.len_down = np.linalg.norm(np.diff(self.rest, axis=1), axis=2)     # nc x nr-1
        self.len_across = np.linalg.norm(np.diff(self.rest, axis=0), axis=2)   # nc-1 x nr

    def collar(self, worlds):
        b = self.body
        out = np.zeros((self.nc, 3))
        for c in range(self.nc):
            w = worlds[b.carrier]
            p = w[:3, :3] @ self.rest_local[(c, 'carrier')] + w[:3, 3]
            if b.sides:
                side = b.sides[0] if self.us[c] > 0 else b.sides[-1]
                ws = worlds[side]
                q = ws[:3, :3] @ self.rest_local[(c, side)] + ws[:3, 3]
                p = p * (1 - self.side_w[c]) + q * self.side_w[c]
            out[c] = p
        return out

    def shape_target(self, worlds):
        w = worlds[self.body.carrier]
        return self.shape_local @ w[:3, :3].T + w[:3, 3]

    def step(self, x, xp, worlds_now, dt, shape_k, floor_friction):
        s = self.spec
        v = (x - xp) * 0.985
        xp = x.copy()
        x = x + v + GRAVITY * dt * dt
        x[:, 0] = self.collar(worlds_now)
        if shape_k > 0:
            t = self.shape_target(worlds_now)
            x[:, 1:] += (t[:, 1:] - x[:, 1:]) * shape_k
        caps = self.body.capsules_at(worlds_now)
        margin = s.get('margin', 0.02)
        floor = s.get('floor', 0.012)
        for _ in range(4):
            # down each column
            d = x[:, 1:] - x[:, :-1]
            l = np.linalg.norm(d, axis=2, keepdims=True)
            corr = d * (1 - self.len_down[..., None] / np.maximum(l, 1e-9))
            x[:, 1:] -= corr * 0.5
            x[:, :-1] += corr * 0.5
            x[:, 0] = self.collar(worlds_now)
            # across each row (softer: the cloth may gather a little)
            d = x[1:] - x[:-1]
            l = np.linalg.norm(d, axis=2, keepdims=True)
            over = np.where(l > self.len_across[..., None], 1.0, 0.35)
            corr = d * (1 - self.len_across[..., None] / np.maximum(l, 1e-9)) * over
            x[1:, 1:] -= corr[:, 1:] * 0.5
            x[:-1, 1:] += corr[:, 1:] * 0.5
            # bodies
            flat = x[:, 1:].reshape(-1, 3)
            for a, b, r in caps:
                ab = b - a
                t = np.clip(((flat - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                q = a + t[:, None] * ab
                dv = flat - q
                dl = np.linalg.norm(dv, axis=1)
                inside = dl < r + margin
                if inside.any():
                    n = dv[inside] / np.maximum(dl[inside, None], 1e-9)
                    flat[inside] = q[inside] + n * (r + margin)
            x[:, 1:] = flat.reshape(self.nc, self.nr - 1, 3)
            # floor
            below = x[:, 1:, 1] < floor
            if below.any():
                sub = x[:, 1:]
                sub[..., 1] = np.maximum(sub[..., 1], floor)
                if floor_friction:
                    prev = xp[:, 1:]
                    sub[below, 0] = prev[below, 0] + (sub[below, 0] - prev[below, 0]) * 0.3
                    sub[below, 2] = prev[below, 2] + (sub[below, 2] - prev[below, 2]) * 0.3
                x[:, 1:] = sub
        return x, xp


def simulate(cloth, model, clip, start, loops=1, shape_k=None, shape_fade=False, settle=None, pull_to=None,
             pull_portion=0.35):
    """Particle positions per baked frame of a clip (list of nc x nr x 3)."""
    length = model.clip_length(clip) if clip else 1.0
    fps = clip_fps(clip)
    sub = int(round(240 / fps))
    frames = int(round(length * fps)) + 1
    k0 = cloth.spec.get('shape', 0.012) if shape_k is None else shape_k
    x = start.copy()
    xp = start.copy()
    out = []
    dt = 1.0 / (fps * sub)
    if clip:
        # the clip's first pose may differ from Standing's (the skeleton's death starts crouched): let the cloth
        # settle onto it first, so the first keys do not snap
        first = model.worlds(clip, 0.0)
        for _ in range(int(0.4 / dt)):
            x, xp = cloth.step(x, xp, first, dt, k0, floor_friction=False)
        xp = x.copy()
    for loop in range(loops):
        out = [x.copy()]
        for f in range(1, frames):
            for s in range(sub):
                t = min(((f - 1) + (s + 1) / sub) / fps, length)
                worlds = model.worlds(clip, t)
                k = k0 * (1 - min(t / length, 1) ** 0.5) if shape_fade else k0
                x, xp = cloth.step(x, xp, worlds, dt, k, floor_friction=shape_fade)
                if pull_to is not None:
                    # ease into the settled corpse with the collisions still on (a blend afterwards would cut
                    # through the body)
                    w = np.clip((t / length - (1 - pull_portion)) / pull_portion, 0, 1)
                    if w > 0:
                        x[:, 1:] += (pull_to[:, 1:] - x[:, 1:]) * (0.25 * w * w)
            out.append(x.copy())
    return out, x, xp


def settle_state(cloth, model, clip, x, xp, seconds):
    """The cloth at rest on the corpse: the clip's last pose held, gravity and the floor, no shape pull."""
    length = model.clip_length(clip)
    worlds = model.worlds(clip, length)
    dt = 1.0 / (FPS * SUB)
    for _ in range(int(seconds * FPS * SUB)):
        x, xp = cloth.step(x, xp, worlds, dt, 0.0, floor_friction=True)
    return x


def spread_drift(frames, end_target):
    """Shift the frames so the last equals end_target, the correction growing linearly over the clip."""
    delta = end_target - frames[-1]
    n = len(frames) - 1
    return [f + delta * (i / max(n, 1)) for i, f in enumerate(frames)]


def ease_into(frames, target, portion):
    n = len(frames)
    first = int(n * (1 - portion))
    out = list(frames)
    for i in range(first, n):
        w = (i - first) / max(n - 1 - first, 1)
        w = w * w * (3 - 2 * w)
        out[i] = frames[i] * (1 - w) + target * w
    return out


# ----------------------------------------------------------------------------------------------------------- bones
def bone_frames(cloth, X, prev=None, prev_X=None, transport=False):
    """World rotation per bone (c, r): the smallest turn taking the bone's rest direction (down its column) to the
    simulated one. No twist is taken from the row: a strip crumpled on the floor has no reliable across-direction, and
    taking one flipped bones by up to 180 degrees between keys. The width of the cloth comes from the column bones'
    positions (every vertex blends two columns), so a twist would only turn the 6 mm shell and its pleats. Near a
    half turn the previous key is carried along instead (parallel transport); `transport` does that on every key (the
    death clip, where the cloak turns over with the falling body)."""
    nc, nr = cloth.nc, cloth.nr
    rots = {}
    for c in range(nc):
        for r in range(nr - 1):
            rest = cloth.rest[c, r + 1] - cloth.rest[c, r]
            now = X[c, r + 1] - X[c, r]
            cos = np.dot(rest, now) / max(np.linalg.norm(rest) * np.linalg.norm(now), 1e-12)
            if prev is not None and (transport or cos < -0.8):
                rots[(c, r)] = min_rotation(prev_X[c, r + 1] - prev_X[c, r], now) @ prev[(c, r)]
            else:
                rots[(c, r)] = min_rotation(rest, now)
    return rots


def min_rotation(a, b):
    a = a / max(np.linalg.norm(a), 1e-12)
    b = b / max(np.linalg.norm(b), 1e-12)
    v = np.cross(a, b)
    c = float(np.dot(a, b))
    if c < -0.9999:
        axis = np.cross(a, [1, 0, 0]) if abs(a[0]) < 0.9 else np.cross(a, [0, 1, 0])
        axis /= np.linalg.norm(axis)
        return 2 * np.outer(axis, axis) - np.eye(3)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def orthonormal(m):
    u, _, vt = np.linalg.svd(m)
    r = u @ vt
    if np.linalg.det(r) < 0:
        u[:, -1] *= -1
        r = u @ vt
    return r


# ----------------------------------------------------------------------------------------------------------- glb
class Writer:
    def __init__(self, doc, binary):
        self.doc, self.bin = doc, bytearray(binary)

    def data(self, raw, target=None):
        self.bin += b'\0' * ((-len(self.bin)) % 4)
        v = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(raw)}
        if target:
            v['target'] = target
        self.bin += raw
        self.doc['bufferViews'].append(v)
        return len(self.doc['bufferViews']) - 1

    def acc(self, arr, kind, ctype=5126, target=None, minmax=False):
        arr = np.ascontiguousarray(arr)
        dtype = {5126: np.float32, 5121: np.uint8, 5123: np.uint16, 5125: np.uint32}[ctype]
        vi = self.data(arr.astype(dtype).tobytes(), target)
        count = int(arr.shape[0]) if kind != 'SCALAR' else int(arr.size)
        a = {'bufferView': vi, 'componentType': ctype, 'count': count, 'type': kind}
        if minmax:
            flat = arr.reshape(count, -1).astype(float)
            a['min'] = flat.min(0).tolist()
            a['max'] = flat.max(0).tolist()
        self.doc['accessors'].append(a)
        return len(self.doc['accessors']) - 1


def build(spec, report):
    model = sl.Model(ROOT / spec['body'])
    body = Body(model, spec)
    cloth = Cloth(spec, body)
    doc, binary = copy.deepcopy(model.doc), model.binary
    w = Writer(doc, binary)
    nc, nr = cloth.nc, cloth.nr
    bind = body.bind

    # bones
    bone_node = {}
    for c in range(nc):
        for r in range(nr - 1):
            name = 'Cape_%d_%d' % (c, r)
            if r == 0:
                local = np.linalg.inv(bind[body.carrier]) @ sl.trs(cloth.rest[c, 0])
                node = {'name': name, 'translation': local[:3, 3].tolist(),
                        'rotation': sl.mat_to_quat(orthonormal(local[:3, :3])).tolist()}
            else:
                node = {'name': name, 'translation': (cloth.rest[c, r] - cloth.rest[c, r - 1]).tolist()}
            doc['nodes'].append(node)
            idx = len(doc['nodes']) - 1
            bone_node[(c, r)] = idx
            parent = body.carrier if r == 0 else bone_node[(c, r - 1)]
            doc['nodes'][parent].setdefault('children', []).append(idx)
    skin = doc['skins'][model.nodes[model.body_node()]['skin']]
    first_joint = len(skin['joints'])
    joint_of = {}
    ibms = []
    for key, idx in bone_node.items():
        joint_of[key] = len(skin['joints'])
        skin['joints'].append(idx)
        ibms.append(np.linalg.inv(sl.trs(cloth.rest[key[0], key[1]])))
    old = model.acc(skin['inverseBindMatrices']).reshape(-1, 16)
    new = np.concatenate([old, np.stack([m.T.reshape(16) for m in ibms])])
    skin['inverseBindMatrices'] = w.acc(new.astype(np.float32), 'MAT4')
    joint_type = 5121 if len(skin['joints']) < 256 else 5123

    # materials: one per skin colour, variant mappings for every skin of the body
    variants = [v['name'] for v in doc['extensions']['KHR_materials_variants']['variants']]
    colours = spec['skins']
    mat_of = {}
    for name, col in colours.items():
        png = mc.cloth_texture(col['cloth'], col['hem'], spec.get('pleats', 6), seed=11)
        vi = w.data(png)
        doc['images'].append({'bufferView': vi, 'mimeType': 'image/png', 'name': 'Cape_' + name})
        doc['textures'].append({'source': len(doc['images']) - 1})
        doc['materials'].append({'name': 'Cape_' + name, 'pbrMetallicRoughness': {
            'baseColorTexture': {'index': len(doc['textures']) - 1}, 'metallicFactor': 0.0, 'roughnessFactor': 0.92}})
        mat_of[name] = len(doc['materials']) - 1
    default = mat_of[spec['default_skin']]
    mappings = [{'material': mat_of.get(v, default), 'variants': [i]} for i, v in enumerate(variants)]

    # mesh: every LOD and its shadow
    lods = [(41, 34), (25, 20), (15, 12), (9, 7)]
    names = [m['name'] for m in doc['meshes']]
    lod_meshes = [0] + [names.index(n) for n in names if '_LOD' in n and 'Shadow' not in n][:3]
    shadow = [names.index(n) for n in names if n.endswith('_Shadow')]
    shadow.sort(key=lambda i: (('_LOD' in names[i]), names[i]))
    tri_counts = []
    for li, (nu, nv) in enumerate(lods):
        P, N, UV, I = mc.grid_mesh(cloth.cape, nu, nv)
        u = UV[:, 0] * 2 - 1
        v = UV[:, 1]
        x = (u + 1) / 2 * (nc - 1)
        c0 = np.clip(np.floor(x).astype(int), 0, nc - 2)
        s = np.clip(x - c0, 0, 1)
        r = np.clip(np.floor(v * (nr - 1)).astype(int), 0, nr - 2)
        J = np.zeros((len(P), 4), int)
        W = np.zeros((len(P), 4))
        for i in range(len(P)):
            J[i, 0] = joint_of[(c0[i], r[i])]
            J[i, 1] = joint_of[(c0[i] + 1, r[i])]
            W[i, 0], W[i, 1] = 1 - s[i], s[i]
        attrs = {'POSITION': w.acc(P.astype(np.float32), 'VEC3', minmax=True, target=34962),
                 'NORMAL': w.acc(N.astype(np.float32), 'VEC3', target=34962),
                 'TEXCOORD_0': w.acc(UV.astype(np.float32), 'VEC2', target=34962),
                 'JOINTS_0': w.acc(J, 'VEC4', joint_type, target=34962),
                 'WEIGHTS_0': w.acc(W.astype(np.float32), 'VEC4', target=34962)}
        indices = w.acc(I.reshape(-1), 'SCALAR', 5125, target=34963)
        for mesh_index in ([lod_meshes[li]] + ([shadow[li]] if li < len(shadow) else [])):
            ref = doc['meshes'][mesh_index]['primitives'][0]['attributes']
            a = dict(attrs)
            if 'JOINTS_1' in ref:
                a['JOINTS_1'] = w.acc(np.zeros((len(P), 4), int), 'VEC4', joint_type, target=34962)
                a['WEIGHTS_1'] = w.acc(np.zeros((len(P), 4), np.float32), 'VEC4', target=34962)
            doc['meshes'][mesh_index]['primitives'].append({
                'attributes': a, 'indices': indices, 'material': default,
                'extensions': {'KHR_materials_variants': {'mappings': copy.deepcopy(mappings)}}})
        tri_counts.append(len(I))

    # simulation of every clip
    clips = model.clip_names()
    stand = 'Standing' if 'Standing' in clips else clips[0]
    stand_frames, x, xp = simulate(cloth, model, stand, rest_in_pose(cloth, model, stand), loops=3)
    stand_frames = spread_drift(stand_frames, stand_frames[0])
    stand0 = stand_frames[0]
    per_clip = {stand: stand_frames}
    death_end = None
    for clip in clips:
        if clip in (stand, 'Dead'):
            continue
        looping = clip not in ('Attack', 'Hit', 'Death')
        if clip == 'Death':
            frames, x, xp = simulate(cloth, model, clip, stand0, shape_fade=True)
            death_end = settle_state(cloth, model, clip, x, xp, spec.get('settle_seconds', 2.5))
            frames, _, _ = simulate(cloth, model, clip, stand0, shape_fade=True, pull_to=death_end)
            frames[-1] = death_end
        elif looping:
            frames, _, _ = simulate(cloth, model, clip, stand0, loops=3)
            frames = spread_drift(frames, frames[0])
        else:
            frames, _, _ = simulate(cloth, model, clip, stand0)
            frames = spread_drift(frames, stand0)
        per_clip[clip] = frames
    if 'Dead' in clips:
        if death_end is None:
            death_end = stand0
        n = int(round(model.clip_length('Dead') * FPS)) + 1
        per_clip['Dead'] = [death_end] * n

    # bake channels (Death before Dead: the corpse keeps the death clip's last bone turns)
    death_R = None
    order = sorted(doc['animations'], key=lambda a: {'Death': 0, 'Dead': 1}.get(a['name'], -1))
    for anim in order:
        clip = anim['name']
        frames = per_clip[clip]
        times = np.array([min(i / clip_fps(clip), model.clip_length(clip)) for i in range(len(frames))], np.float32)
        tin = w.acc(times, 'SCALAR', minmax=True)
        rot = {key: [] for key in bone_node}
        trans = {c: [] for c in range(nc)}
        prev_R, prev_X = None, None
        if clip == 'Dead' and death_R is not None:
            prev_R, prev_X = death_R, frames[0]
        for i, X in enumerate(frames):
            worlds = model.worlds(clip, float(times[i]))
            R = bone_frames(cloth, X, prev_R, prev_X, transport=clip in ('Death', 'Dead'))
            prev_R, prev_X = R, X
            carrier = worlds[body.carrier]
            for c in range(nc):
                parent_rot = carrier[:3, :3]
                parent_rot = parent_rot / np.cbrt(np.linalg.det(parent_rot))
                for r in range(nr - 1):
                    world_rot = R[(c, r)]
                    local = parent_rot.T @ world_rot
                    rot[(c, r)].append(sl.mat_to_quat(orthonormal(local)))
                    parent_rot = world_rot
                lt = np.linalg.inv(carrier) @ np.append(X[c, 0], 1)
                trans[c].append(lt[:3])
        if clip == 'Death':
            death_R = prev_R
        for key, idx in bone_node.items():
            q = np.array(rot[key])
            for k in range(1, len(q)):                      # keep quaternions on one hemisphere
                if np.dot(q[k], q[k - 1]) < 0:
                    q[k] = -q[k]
            if clip != 'Dead':
                # the death clip turns faster (the body falls): a tight limit there lets the cloak lag into the floor
                limit = DEATH_TURN_PER_SECOND if clip == 'Death' else MAX_TURN_PER_SECOND
                q = rate_limit(q, limit / clip_fps(clip))
            out = w.acc(q.astype(np.float32), 'VEC4')
            anim['samplers'].append({'input': tin, 'output': out, 'interpolation': 'LINEAR'})
            anim['channels'].append({'sampler': len(anim['samplers']) - 1, 'target': {'node': idx, 'path': 'rotation'}})
            if key[1] == 0:
                out = w.acc(np.array(trans[key[0]]).astype(np.float32), 'VEC3')
                anim['samplers'].append({'input': tin, 'output': out, 'interpolation': 'LINEAR'})
                anim['channels'].append({'sampler': len(anim['samplers']) - 1,
                                         'target': {'node': idx, 'path': 'translation'}})
    doc['buffers'] = [{'byteLength': len(w.bin)}]
    out = HERE / spec['out']
    out.parent.mkdir(parents=True, exist_ok=True)
    write(out, doc, bytes(w.bin))
    report.update({'out': str(out), 'bones': len(bone_node), 'joints': len(skin['joints']), 'triangles_per_lod': tri_counts,
                   'capsules': [(n, round(r, 3)) for _, _, _, r, n in body.capsules]})
    print('WROTE', out, 'cape bones', len(bone_node), 'joints', len(skin['joints']), 'triangles', tri_counts)


def rest_in_pose(cloth, model, clip):
    """The designed cape carried by the spine at the clip's first frame (the starting cloth)."""
    return cloth.shape_target(model.worlds(clip, 0.0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('--report')
    args = ap.parse_args()
    spec = json.loads(Path(args.spec).read_text())
    report = {}
    build(spec, report)
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=1))


if __name__ == '__main__':
    main()
