#!/usr/bin/env python3
"""GLB scene helpers for remake_c: node world matrices in the bind pose or at a clip time, the LOD0 body skinned at
that pose, attachments carried by their socket node, and an orthographic composite render (preview_tiers' raster).

Used by fit_sockets.py (socket placement) and pose_sheet.py (bind pose and clip frames with the attachments)."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / 'claude_shared'))
import preview_tiers as pt                     # noqa: E402
from xeen_tiers import read                    # noqa: E402


def quat_to_mat(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat_to_quat(m):
    m = np.asarray(m, float)
    t = np.trace(m)
    if t > 0:
        s = np.sqrt(t + 1.0) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = np.sqrt(1.0 + m[0, 0] - m[1, 1] - m[2, 2]) * 2
        q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = np.sqrt(1.0 + m[1, 1] - m[0, 0] - m[2, 2]) * 2
        q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = np.sqrt(1.0 + m[2, 2] - m[0, 0] - m[1, 1]) * 2
        q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def trs(t=None, r=None, s=None):
    m = np.eye(4)
    if r is not None:
        m[:3, :3] = quat_to_mat(r)
    if s is not None:
        m[:3, :3] = m[:3, :3] * np.asarray(s)[None, :]
    if t is not None:
        m[:3, 3] = t
    return m


def node_local(node):
    if 'matrix' in node:
        return np.array(node['matrix'], float).reshape(4, 4).T
    return trs(node.get('translation'), node.get('rotation'), node.get('scale'))


def slerp(a, b, f):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + f * (b - a)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - f) * th) * a + np.sin(f * th) * b) / np.sin(th)


class Model:
    def __init__(self, path):
        self.path = str(path)
        self.doc, self.binary = read(path)
        self.nodes = self.doc['nodes']
        self.parent = {}
        for i, n in enumerate(self.nodes):
            for c in n.get('children', []):
                self.parent[c] = i
        self.by_name = {n.get('name'): i for i, n in enumerate(self.nodes)}

    def acc(self, index):
        a = self.doc['accessors'][index]
        if a['type'] == 'MAT4':
            view = self.doc['bufferViews'][a['bufferView']]
            start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
            return np.frombuffer(self.binary, np.float32, count=16 * a['count'], offset=start).reshape(-1, 16)
        return pt.accessor(self.doc, self.binary, index)

    def influences(self, attributes):
        """Joint indices and weights of a primitive, JOINTS_1/WEIGHTS_1 included when present."""
        jn = [self.acc(attributes['JOINTS_0']).astype(int)]
        wt = [self.acc(attributes['WEIGHTS_0']).astype(float)]
        if 'JOINTS_1' in attributes:
            jn.append(self.acc(attributes['JOINTS_1']).astype(int))
            wt.append(self.acc(attributes['WEIGHTS_1']).astype(float))
        return np.concatenate(jn, 1), np.concatenate(wt, 1)

    def clip_names(self):
        return [a.get('name') for a in self.doc.get('animations', [])]

    def clip_length(self, name):
        anim = next(a for a in self.doc['animations'] if a.get('name') == name)
        return max(float(self.acc(anim['samplers'][c['sampler']]['input']).max()) for c in anim['channels'])

    def locals_at(self, clip=None, time=0.0):
        """Node TRS (t, r, s) lists at a clip time (None: the nodes' rest TRS)."""
        state = {}
        for i, n in enumerate(self.nodes):
            state[i] = [np.array(n.get('translation', [0, 0, 0]), float), np.array(n.get('rotation', [0, 0, 0, 1]), float),
                        np.array(n.get('scale', [1, 1, 1]), float)]
        if clip is None:
            return state
        anim = next(a for a in self.doc['animations'] if a.get('name') == clip)
        for ch in anim['channels']:
            target = ch['target']
            if 'node' not in target:
                continue
            smp = anim['samplers'][ch['sampler']]
            times = self.acc(smp['input']).reshape(-1).astype(float)
            values = self.acc(smp['output']).astype(float)
            path = target['path']
            if path == 'weights':
                continue
            k = int(np.searchsorted(times, time, side='right') - 1)
            k = min(max(k, 0), len(times) - 1)
            if k >= len(times) - 1 or smp.get('interpolation', 'LINEAR') == 'STEP':
                v = values[k]
            else:
                f = (time - times[k]) / max(times[k + 1] - times[k], 1e-9)
                f = min(max(f, 0.0), 1.0)
                v = slerp(values[k], values[k + 1], f) if path == 'rotation' else values[k] + f * (values[k + 1] - values[k])
            idx = {'translation': 0, 'rotation': 1, 'scale': 2}[path]
            state[target['node']][idx] = np.array(v, float)
        return state

    def worlds(self, clip=None, time=0.0, extra=None):
        """World matrices of every node; `extra` maps node index -> local matrix override."""
        state = self.locals_at(clip, time)
        out = {}

        def world(i):
            if i in out:
                return out[i]
            if extra and i in extra:
                local = extra[i]
            elif 'matrix' in self.nodes[i]:
                local = node_local(self.nodes[i])
            else:
                local = trs(*state[i])
            w = world(self.parent[i]) @ local if i in self.parent else local
            out[i] = w
            return w

        for i in range(len(self.nodes)):
            world(i)
        return out

    def body_node(self):
        return next(i for i, n in enumerate(self.nodes) if 'mesh' in n and 'skin' in n)

    def skinned_mesh(self, worlds, mesh_index=0, variant=None, cache=None):
        """LOD0 triangles (world positions), normals, uvs, texture ids and textures of the skinned body."""
        bi = self.body_node()
        skin = self.doc['skins'][self.nodes[bi]['skin']]
        ibm = self.acc(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
        joints = np.stack([worlds[j] @ ibm[k] for k, j in enumerate(skin['joints'])])
        names = [v['name'] for v in self.doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
        vindex = names.index(variant) if variant in names else -1
        cache = {} if cache is None else cache
        tris, nors, uvs, texids, textures = [], [], [], [], []
        for pi, prim in enumerate(self.doc['meshes'][mesh_index]['primitives']):
            a = prim['attributes']
            pos = self.acc(a['POSITION']).astype(float)
            nor = self.acc(a['NORMAL']).astype(float)
            uv = self.acc(a['TEXCOORD_0']).astype(float)
            jn, wt = self.influences(a)
            mats = np.einsum('vk,vkij->vij', wt, joints[jn])
            p = np.einsum('vij,vj->vi', mats[:, :3, :3], pos) + mats[:, :3, 3]
            nn = np.einsum('vij,vj->vi', mats[:, :3, :3], nor)
            idx = self.acc(prim['indices']).reshape(-1, 3).astype(np.int64)
            tris.append(p[idx]); nors.append(nn[idx]); uvs.append(uv[idx])
            texids.append(np.full(len(idx), len(textures)))
            mat = self.doc['materials'][pt.variant_material(self.doc, prim, vindex)]
            textures.append(pt.material_texels(self.doc, self.binary, mat, cache, False))
        return tris, nors, uvs, texids, textures


def static_mesh(path, matrix, variant=None):
    """Mesh 0 of an attachment GLB placed by `matrix` (its node's own transform included)."""
    doc, binary = read(path)
    node = next(n for n in doc['nodes'] if n.get('mesh') == 0)
    m = matrix @ node_local(node)
    names = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
    vindex = names.index(variant) if variant in names else -1
    cache = {}
    tris, nors, uvs, textures = [], [], [], []
    for prim in doc['meshes'][0]['primitives']:
        a = prim['attributes']
        pos = pt.accessor(doc, binary, a['POSITION']).astype(float)
        nor = pt.accessor(doc, binary, a['NORMAL']).astype(float)
        uv = pt.accessor(doc, binary, a['TEXCOORD_0']).astype(float)
        idx = pt.accessor(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64)
        p = pos @ m[:3, :3].T + m[:3, 3]
        n = nor @ m[:3, :3].T
        tris.append(p[idx]); nors.append(n[idx]); uvs.append(uv[idx])
        mat = doc['materials'][pt.variant_material(doc, prim, vindex)]
        textures.append(pt.material_texels(doc, binary, mat, cache, False))
    return tris, nors, uvs, textures


def render_parts(parts, view, size, yaw_offset=0.0, bounds=None):
    """parts: list of (tris, nors, uvs, textures) lists. view front/left/back/right/top/three. Returns RGB, coverage."""
    tris, nors, uvs, texids, textures = [], [], [], [], []
    for ptris, pnors, puvs, ptex in parts:
        for t, n, u, tex in zip(ptris, pnors, puvs, ptex):
            tris.append(t); nors.append(n); uvs.append(u)
            texids.append(np.full(len(t), len(textures))); textures.append(tex)
    tris = np.concatenate(tris); nors = np.concatenate(nors); uvs = np.concatenate(uvs); texids = np.concatenate(texids)
    a = yaw_offset
    r = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    v = view
    if view == 'top':
        r = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float) @ r
        v = 'front'
    elif view == 'three':
        b = np.radians(35)
        r = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]) @ r
        v = 'front'
    return pt.render(tris @ r.T, uvs, nors @ r.T, texids, textures, v, size)
