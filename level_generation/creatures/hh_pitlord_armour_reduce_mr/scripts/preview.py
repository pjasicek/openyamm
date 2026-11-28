#!/usr/bin/env python3
"""Flat-shaded fit preview without Blender: the body's LOD0 skinned at a clip time plus rigid attachments on their
nodes, painter's-sorted polygons (matplotlib), front / three-quarter / side, parts colour-coded.

    preview.py <body.glb> <out.png> [--clip C --time T] [--att file.glb:node ...] [--times t1,t2,...]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
import glb_pose  # noqa: E402

COLOURS = [(0.85, 0.75, 0.55), (0.45, 0.35, 0.65), (0.4, 0.7, 0.9), (0.9, 0.5, 0.3), (0.5, 0.8, 0.5),
           (0.9, 0.8, 0.3), (0.7, 0.4, 0.7), (0.3, 0.6, 0.6)]


def lod0_mesh(g):
    for mesh in g.json['meshes']:
        if (mesh.get('extras') or {}).get('openyamm_lods') is not None or len(g.json['meshes']) == 1:
            return mesh
    return g.json['meshes'][0]


def attachment_tris(path, world):
    g = glb_pose.Glb(path)
    mesh = lod0_mesh(g)
    out = []
    for prim in mesh['primitives']:
        p = g.accessor(prim['attributes']['POSITION']).astype(float)
        t = g.accessor(prim['indices']).astype(int).reshape(-1, 3)
        p = p @ world[:3, :3].T + world[:3, 3]
        out.append(p[t])
    return np.concatenate(out)


def scene(body, clip, time, atts):
    g = glb_pose.Glb(body)
    m = glb_pose.Model(g)
    local = m.sample(clip, time) if clip else {}
    world = m.world(local)
    names = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
    groups = [np.concatenate([pts[tri] for pts, tri in m.skinned_positions(world)])]
    for spec in atts:
        path, node = spec.rsplit(':', 1)
        groups.append(attachment_tris(path, world[names[node]]))
    return groups


def draw(groups, yaw_deg, size=420, light=np.array([0.3, 0.6, 0.75]), label=''):
    a = np.radians(yaw_deg)
    rot = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    polys, cols, depth = [], [], []
    light = light / np.linalg.norm(light)
    for gi, tris in enumerate(groups):
        v = tris @ rot.T
        n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        shade = 0.35 + 0.65 * np.abs(n @ light)
        base = np.array(COLOURS[(gi - 1) % len(COLOURS)] if gi else (0.62, 0.3, 0.3))
        polys.append(v[:, :, :2])
        cols.append(shade[:, None] * base)
        depth.append(v[:, :, 2].mean(1))
    polys = np.concatenate(polys)
    cols = np.concatenate(cols)
    order = np.argsort(np.concatenate(depth))
    allp = polys.reshape(-1, 2)
    lo, hi = allp.min(0), allp.max(0)
    span = (hi - lo).max() * 1.08
    mid = (lo + hi) / 2
    h = int(size * 1.4)
    img = Image.new('RGB', (size, h), (40, 40, 46))
    d = ImageDraw.Draw(img)
    k = min(size, h) / span
    for i in order:
        pts = [(size / 2 + (x - mid[0]) * k, h / 2 - (y - mid[1]) * k) for x, y in polys[i]]
        c = tuple(int(255 * min(1, max(0, x))) for x in cols[i])
        d.polygon(pts, fill=c)
    d.text((4, 4), label, fill=(220, 220, 220))
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body')
    ap.add_argument('out')
    ap.add_argument('--clip')
    ap.add_argument('--time', type=float, default=0.0)
    ap.add_argument('--times')
    ap.add_argument('--att', action='append', default=[])
    ap.add_argument('--views', default='0,35,90,180')
    args = ap.parse_args()
    views = [float(v) for v in args.views.split(',')]
    times = [float(t) for t in args.times.split(',')] if args.times else [args.time]
    tiles = []
    for t in times:
        groups = scene(args.body, args.clip, t, args.att)
        tiles.append([draw(groups, yaw, label=f'{args.clip or "rest"} t={t:.2f} yaw {yaw:.0f}') for yaw in views])
    w, h = tiles[0][0].size
    sheet = Image.new('RGB', (w * len(views), h * len(times)))
    for r, row in enumerate(tiles):
        for c, tile in enumerate(row):
            sheet.paste(tile, (c * w, r * h))
    sheet.save(args.out)
    print('PREVIEW', args.out)


if __name__ == '__main__':
    main()
