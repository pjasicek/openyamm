#!/usr/bin/env python3
"""Topology of the single-side parts' LOD0: welded vertices, connected components, open boundary edges, UV islands,
bone share by the kc_apply plate mask, normals smooth or split. analyse.py <pl_part.glb>..."""
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402
sys.path.insert(0, str(REPO / 'level_generation/projects/hesper_hive/tools'))
import kc_apply  # noqa: E402


def load(path):
    g = glb_pose.Glb(path)
    prim = g.json['meshes'][0]['primitives'][0]
    P = g.accessor(prim['attributes']['POSITION']).astype(float)
    N = g.accessor(prim['attributes']['NORMAL']).astype(float)
    UV = g.accessor(prim['attributes']['TEXCOORD_0']).astype(float)
    T = g.accessor(prim['indices']).astype(int).reshape(-1, 3)
    mat = g.json['materials'][prim['material']]
    tex = g.json['textures'][mat['pbrMetallicRoughness']['baseColorTexture']['index']]
    im = g.json['images'][tex['source']]
    v = g.json['bufferViews'][im['bufferView']]
    base = Image.open(io.BytesIO(bytes(g.bin[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])))
    return P, N, UV, T, base.convert('RGB')


def weld(P):
    key = np.round(P / 1e-6).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return first, inv.ravel()


def main():
  for path in sys.argv[1:]:
      P, N, UV, T, base = load(path)
      first, inv = weld(P)
      F = inv[T]
      nv = len(first)
      rows = np.concatenate([F[:, 0], F[:, 1], F[:, 2]]); cols = np.concatenate([F[:, 1], F[:, 2], F[:, 0]])
      ncomp, lab = connected_components(coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(nv, nv)), directed=False)
      flab = lab[F[:, 0]]
      edges = np.sort(np.stack([rows, cols], 1), 1)
      ue, cnt = np.unique(edges, axis=0, return_counts=True)
      # UV islands on glTF vertices
      nr = len(P)
      r2 = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); c2 = np.concatenate([T[:, 1], T[:, 2], T[:, 0]])
      nis, _ = connected_components(coo_matrix((np.ones(len(r2)), (r2, c2)), shape=(nr, nr)), directed=False)
      # smooth normals? angle between glTF normal and face normal
      fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); area = np.linalg.norm(fn, axis=1) / 2
      fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
      dots = np.einsum('ij,ij->i', N[T].mean(1), fn)
      # same welded position with different normals?
      split_n = 0
      order = np.argsort(inv)
      # bone share
      mask = kc_apply.plate_mask(base)
      h, w = mask.shape
      c = UV[T].mean(1)
      px = np.clip((c[:, 0] % 1) * w, 0, w - 1).astype(int); py = np.clip((c[:, 1] % 1) * h, 0, h - 1).astype(int)
      bone = mask[py, px] < 0.5
      sizes = np.bincount(flab)
      ext = np.ptp(P, 0)
      print(Path(path).name, 'tris', len(T), 'gltf verts', nr, 'welded', nv, 'components', ncomp,
            'sizes', sorted(sizes.tolist(), reverse=True)[:12], 'open edges', int((cnt == 1).sum()),
            'nonmanifold', int((cnt > 2).sum()), 'uv islands', nis, 'bone faces', int(bone.sum()),
            'mean normal.facenormal', round(float(dots.mean()), 3), 'extent', ext.round(3),
            'tex', base.size)
      for ci in np.argsort(-sizes)[:12]:
          sel = flab == ci
          print('   comp', ci, int(sel.sum()), 'bone share', round(float(bone[sel].mean()), 2),
                'centre', P[T[sel]].reshape(-1, 3).mean(0).round(3), 'size', np.ptp(P[T[sel]].reshape(-1, 3), 0).round(3))


if __name__ == '__main__':
    main()
