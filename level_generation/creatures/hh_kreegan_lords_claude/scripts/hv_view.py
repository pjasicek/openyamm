#!/usr/bin/env python3
"""Quick numpy previews of a posed body GLB (LOD0 by default, flat shaded, z-buffered), for iterating on the
Sin-Harvester's lower arms without Blender. Triangles skinned to B_*_Arm2_* bones are tinted orange; socket +Y
segments are drawn in cyan.

    hv_view.py <glb> <out.png> <clip:time> [<clip:time> ...] [--views tq,front,side,back] [--mesh N] [--size 320]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import hv_glb as H
from hv_glb import glb_pose

VIEWS = {'tq': (35, 8), 'front': (0, 5), 'side': (90, 5), 'back': (180, 5), 'left': (-90, 5), 'top': (0, 70)}


def mesh_arrays(g, m, mesh_index):
    d = g.json
    out = []
    for p in d['meshes'][mesh_index]['primitives']:
        a = p['attributes']
        pos = g.accessor(a['POSITION']).astype(np.float64)
        tris = g.accessor(p['indices']).astype(np.int64).reshape(-1, 3)
        sets = [k[-1] for k in a if k.startswith('JOINTS_')]
        J = np.concatenate([g.accessor(a[f'JOINTS_{n}']).astype(np.int64) for n in sets], 1)
        Wt = np.concatenate([g.accessor(a[f'WEIGHTS_{n}']).astype(np.float64) for n in sets], 1)
        Wt /= np.maximum(Wt.sum(1, keepdims=True), 1e-12)
        out.append((pos, tris, J, Wt))
    return out


def pose_mesh(m, arrays, world):
    pal = world[m.joints] @ m.inverse_binds
    res = []
    for pos, tris, J, Wt in arrays:
        h = np.c_[pos, np.ones(len(pos))]
        pts = np.zeros((len(pos), 3))
        for k in range(J.shape[1]):
            pts += Wt[:, k:k + 1] * np.einsum('vij,vj->vi', pal[J[:, k]], h)[:, :3]
        res.append((pts, tris, J, Wt))
    return res


def render(posed, arm2_joints, yaw, pitch, size, centre, extent, segments=()):
    cy, sy = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    cp, sp = np.cos(np.radians(pitch)), np.sin(np.radians(pitch))
    Ry = np.array([[cy, 0, -sy], [0, 1, 0], [sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    R = Rx @ Ry
    img = np.full((size, size, 3), (52, 56, 62), np.float64)
    zb = np.full((size, size), -1e9)
    light = np.array([0.4, 0.7, 0.6])
    light /= np.linalg.norm(light)
    scale = size / extent

    def proj(p):
        q = (p - centre) @ R.T
        return np.c_[size / 2 + q[:, 0] * scale, size / 2 - q[:, 1] * scale, q[:, 2]]

    for pts, tris, J, Wt in posed:
        sp_ = proj(pts)
        a, b, c = sp_[tris[:, 0]], sp_[tris[:, 1]], sp_[tris[:, 2]]
        n = np.cross(pts[tris[:, 1]] - pts[tris[:, 0]], pts[tris[:, 2]] - pts[tris[:, 0]])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        nv = n @ R.T
        shade = 0.25 + 0.75 * np.abs(nv @ light)
        arm2 = (np.isin(J, arm2_joints) * Wt).sum(1)
        tarm = arm2[tris].mean(1) > 0.5
        for i in range(len(tris)):
            xs = np.array([a[i, 0], b[i, 0], c[i, 0]])
            ys = np.array([a[i, 1], b[i, 1], c[i, 1]])
            x0, x1 = int(max(0, np.floor(xs.min()))), int(min(size - 1, np.ceil(xs.max())))
            y0, y1 = int(max(0, np.floor(ys.min()))), int(min(size - 1, np.ceil(ys.max())))
            if x0 > x1 or y0 > y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            den = (b[i, 1] - c[i, 1]) * (a[i, 0] - c[i, 0]) + (c[i, 0] - b[i, 0]) * (a[i, 1] - c[i, 1])
            if abs(den) < 1e-12:
                continue
            l0 = ((b[i, 1] - c[i, 1]) * (gx - c[i, 0]) + (c[i, 0] - b[i, 0]) * (gy - c[i, 1])) / den
            l1 = ((c[i, 1] - a[i, 1]) * (gx - c[i, 0]) + (a[i, 0] - c[i, 0]) * (gy - c[i, 1])) / den
            l2 = 1 - l0 - l1
            inside = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
            if not inside.any():
                continue
            z = l0 * a[i, 2] + l1 * b[i, 2] + l2 * c[i, 2]
            yy, xx = np.nonzero(inside)
            yy += y0
            xx += x0
            zz = z[inside]
            closer = zz > zb[yy, xx]
            yy, xx, zz = yy[closer], xx[closer], zz[closer]
            zb[yy, xx] = zz
            col = np.array([230, 140, 60.0]) if tarm[i] else np.array([175, 160, 160.0])
            img[yy, xx] = col * shade[i]
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(im)
    for p0, p1 in segments:
        q = proj(np.array([p0, p1]))
        dr.line([(q[0, 0], q[0, 1]), (q[1, 0], q[1, 1])], fill=(60, 230, 255), width=3)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('out')
    ap.add_argument('poses', nargs='+')
    ap.add_argument('--views', default='tq,front,side')
    ap.add_argument('--mesh', type=int, default=0)
    ap.add_argument('--size', type=int, default=300)
    ap.add_argument('--blade', type=float, default=0.33)
    args = ap.parse_args()
    g = glb_pose.Glb(args.glb)
    m = glb_pose.Model(g)
    names = [n.get('name', '') for n in g.json['nodes']]
    arm2 = [k for k, j in enumerate(m.joints) if '_Arm2_' in names[j]]
    arrays = mesh_arrays(g, m, args.mesh)
    sockets = [i for i, n in enumerate(names) if n.startswith('Socket_Blade') or n.startswith('Socket_Graft')
               or n.startswith('Socket_Palm')]
    views = args.views.split(',')
    tiles = []
    for pose in args.poses:
        clip, t = pose.rsplit(':', 1)
        world = m.world(m.sample(clip, float(t))) if clip != 'rest' else m.world({})
        posed = pose_mesh(m, arrays, world)
        segs = []
        for s in sockets:
            L = args.blade if 'Blade' in names[s] else 0.08
            segs.append((world[s][:3, 3], world[s][:3, 3] + world[s][:3, 1] * L))
        row = []
        for v in views:
            yaw, pitch = VIEWS[v]
            row.append(render(posed, arm2, yaw, pitch, args.size, np.array([0, 0.95, 0.2]), 2.1, segs))
        tiles.append((pose, row))
    W = args.size * len(views)
    sheet = Image.new('RGB', (W, args.size * len(tiles)), (20, 20, 20))
    dr = ImageDraw.Draw(sheet)
    for r, (pose, row) in enumerate(tiles):
        for c, im in enumerate(row):
            sheet.paste(im, (c * args.size, r * args.size))
        dr.text((4, r * args.size + 4), pose, fill=(255, 255, 255))
    sheet.save(args.out)
    print(args.out)


if __name__ == '__main__':
    main()
