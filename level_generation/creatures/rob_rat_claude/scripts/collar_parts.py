#!/usr/bin/env python3
"""List the connected parts (vertices welded by position) of every mesh of a GLB with their bounds, triangle counts,
mean base colour and the joints that carry their weight, to find MM6's spiked collar (studs and band around the neck at
z ~0.30-0.32). Read only.

    collar_parts.py <model.glb> [--box x0,y0,z0,x1,y1,z1]   (list only parts whose centre lies in the box)"""
import argparse
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import add_region as ar  # noqa: E402
import xeen_tiers as xt  # noqa: E402


def parts(pos, tri):
    key = np.round(pos, 5)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    parent = np.arange(weld.max() + 1)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in weld[tri]:
        ra, rb, rc = find(t[0]), find(t[1]), find(t[2])
        parent[rb] = ra
        parent[find(rc)] = ra
    roots = np.array([find(w) for w in weld[tri[:, 0]]])
    return roots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('--box')
    a = ap.parse_args()
    doc, binary = xt.read(a.glb)
    skin = doc['skins'][0]
    jn = [doc['nodes'][j].get('name') for j in skin['joints']]
    box = np.array([float(v) for v in a.box.split(',')]) if a.box else None
    for mi, mesh in enumerate(doc['meshes']):
        for pi, p in enumerate(mesh['primitives']):
            pos = ar.accessor(doc, binary, p['attributes']['POSITION']).astype(np.float64)
            tri = ar.accessor(doc, binary, p['indices']).reshape(-1, 3).astype(np.int64)
            roots = parts(pos, tri)
            joints = ar.accessor(doc, binary, p['attributes']['JOINTS_0']) if 'JOINTS_0' in p['attributes'] else None
            weights = ar.accessor(doc, binary, p['attributes']['WEIGHTS_0']) if 'WEIGHTS_0' in p['attributes'] else None
            if weights is not None and weights.dtype != np.float32:
                weights = weights.astype(np.float64) / np.iinfo(weights.dtype).max
            uv = ar.accessor(doc, binary, p['attributes']['TEXCOORD_0'])
            mat = doc['materials'][p['material']]
            tex = mat['pbrMetallicRoughness']['baseColorTexture']['index']
            img = np.asarray(Image.open(io.BytesIO(ar.image_bytes(doc, binary, doc['textures'][tex]['source']))).convert('RGB'))
            uniq, counts = np.unique(roots, return_counts=True)
            print(f'mesh {mi} {mesh.get("name")} prim {pi}: {len(tri)} tris, {len(uniq)} parts')
            for r, c in sorted(zip(uniq, counts), key=lambda x: -x[1]):
                tsel = tri[roots == r]
                v = np.unique(tsel)
                lo, hi = pos[v].min(0), pos[v].max(0)
                cen = (lo + hi) / 2
                if box is not None and not np.all((cen >= box[:3]) & (cen <= box[3:])):
                    continue
                h, w = img.shape[:2]
                col = img[np.clip((uv[v, 1] * h).astype(int), 0, h - 1), np.clip((uv[v, 0] * w).astype(int), 0, w - 1)].mean(0)
                jw = {}
                if joints is not None:
                    for k in range(4):
                        for j, wv in zip(joints[v, k], weights[v, k]):
                            if wv > 0:
                                jw[jn[j]] = jw.get(jn[j], 0) + float(wv)
                top = sorted(jw.items(), key=lambda x: -x[1])[:3]
                print(f'  part {r}: {c} tris, {len(v)} verts, min {lo.round(3)} max {hi.round(3)}, colour '
                      f'{col.round().astype(int)}, joints {[(n, round(x / len(v), 2)) for n, x in top]}')


if __name__ == '__main__':
    main()
