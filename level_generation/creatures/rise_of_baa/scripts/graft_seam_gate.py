#!/usr/bin/env python3
"""Graft seam gate (audit lane F3, 2026-12-12): is the skin closed where a hand, wrist, forearm or foot was grafted,
in the rest pose and in every clip? Works on the LOD0 skinned mesh of a GLB (every primitive of it, welded by
position at 0.05 mm), without Blender.

A zone is a capsule round a joint segment (`--zone NAME:JOINT_A,JOINT_B[,radius cm]`, joints matched by a substring
of the node name; default zones: each side's forearm-to-hand segment, extended 35 % past each end, radius 9 cm).
For each zone:

- rest: open boundary edges of the welded mesh inside the zone (count, total length); a boundary vertex is
  `covered` when a triangle of another welded piece lies within `--cover` cm of it (a bracer or cuff rim laid on
  the skin), `enclosed` when the ray from the zone's axis out through it meets another piece within `--enclose` cm
  (a stub end hidden inside a sleeve or forearm), a `cuff` rim when the ray inward to the axis meets another piece
  within `--cuff` cm (a bracer or sleeve end standing over the wrist: the gap is closed by the limb under it), else
  `bare` (an open edge nothing covers: a hole or a ring you can
  see into); with `--inner`, every zone vertex (not only boundary ones) whose outward ray meets another piece within
  `--inner-depth` cm counts as enclosed too (a hand base or stub hidden inside a bracer or forearm shell), so a
  poke-through in motion shows as `exposed`;
- per clip at `--fps` (every clip, extremes included): `split`, the largest distance between vertices that share a
  rest position (copies along UV seams whose weights differ crack apart); `gap`, the largest distance from a covered
  boundary vertex to the nearest surface sample of other pieces, minus its rest value (a cuff that lifts off, a
  stub that slides out of its sleeve); `exposed`, the most enclosed boundary vertices of one frame whose outward
  ray no longer meets another piece (a hidden end poking out); `stretch`, the largest posed / rest length of the zone's edges between
  `--stretch-t` (fractions of the joint segment; default 0.2-0.95, the forearm without the elbow crease and the
  fingers' curl) (a bridge band pulled thin) and `squash` (the smallest);
- verdict per zone: FAIL when bare boundary edges exist at rest, a split exceeds `--split` cm, a gap grows by more
  than `--gap` cm, any enclosed vertex is exposed or the stretch exceeds `--stretch`.

Usage: graft_seam_gate.py <glb> [--zone NAME:A,B[,r]] ... [--clips A,B] [--fps 30] [--cover 0.4] [--split 0.1]
       [--gap 0.5] [--stretch 1.8] [--json out.json] [--list-joints]"""
import argparse
import json
import re
import sys
from pathlib import Path

import os

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'claude_shared' / 'floor'))
import glb_pose  # noqa: E402

WELD = 5e-5


def load(model):
    """All skinned LOD0 primitives merged: positions, triangles, joints, weights, welded ids, piece per vertex."""
    P, T, Jn, Wt, off = [], [], [], [], 0
    for p in model.primitives:
        if not p['skinned']:
            continue
        P.append(p['positions']); T.append(p['triangles'] + off)
        Jn.append(p['joints']); Wt.append(p['weights']); off += len(p['positions'])
    P = np.concatenate(P); T = np.concatenate(T); Jn = np.concatenate(Jn); Wt = np.concatenate(Wt)
    key = np.round(P / WELD).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    TW = weld[T]
    n = int(weld.max()) + 1
    # pieces: connected components of the welded mesh
    parent = np.arange(n)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in TW:
        ra, rb, rc = find(a), find(b), find(c)
        parent[rb] = ra; parent[find(rc)] = ra
    piece = np.array([find(i) for i in range(n)])
    return P, T, Jn, Wt, weld, TW, piece


def boundary_edges(TW):
    """Welded edges used by exactly one triangle (degenerate triangles skipped)."""
    good = (TW[:, 0] != TW[:, 1]) & (TW[:, 1] != TW[:, 2]) & (TW[:, 0] != TW[:, 2])
    E = np.concatenate([TW[good][:, [0, 1]], TW[good][:, [1, 2]], TW[good][:, [2, 0]]])
    E = np.sort(E, axis=1)
    u, cnt = np.unique(E, axis=0, return_counts=True)
    return u[cnt == 1], u


def seg_dist(X, a, b):
    d = b - a
    t = np.clip(((X - a) @ d) / max(d @ d, 1e-12), 0, 1)
    return np.linalg.norm(X - (a + t[:, None] * d), axis=1), t


def surface_samples(Q, T, tri_mask):
    """Vertices plus centroids and edge midpoints of the masked triangles: a dense stand-in for the surface."""
    tt = T[tri_mask]
    if not len(tt):
        return np.zeros((0, 3)), np.zeros(0, int)
    a, b, c = Q[tt[:, 0]], Q[tt[:, 1]], Q[tt[:, 2]]
    pts = np.concatenate([a, b, c, (a + b + c) / 3, (a + b) / 2, (b + c) / 2, (c + a) / 2])
    return pts, np.tile(np.nonzero(tri_mask)[0], 7)


def ray_any(orig, dirs, V, T, tmax):
    """Per ray: does it meet any triangle of T within (1e-4, tmax]?"""
    if not len(T):
        return np.zeros(len(orig), bool)
    p0, p1, p2 = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    e1, e2 = p1 - p0, p2 - p0
    out = np.zeros(len(orig), bool)
    for i in range(len(orig)):
        d = dirs[i]
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        good = np.abs(det) > 1e-14
        inv = np.where(good, 1.0 / np.where(good, det, 1.0), 0.0)
        sv = orig[i] - p0
        u = (sv * h).sum(1) * inv
        q = np.cross(sv, e1)
        v = (q @ d) * inv
        t = (e2 * q).sum(1) * inv
        out[i] = bool((good & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t <= tmax)).any())
    return out


def outward(X, a, b):
    _, t = seg_dist(X, a, b)
    foot = a + t[:, None] * (b - a)
    d = X - foot
    return d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)


DEBUG = bool(os.environ.get('SEAM_DEBUG'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('glb')
    ap.add_argument('--zone', action='append', default=[])
    ap.add_argument('--clips', default='')
    ap.add_argument('--fps', type=float, default=30)
    ap.add_argument('--cover', type=float, default=0.4)
    ap.add_argument('--split', type=float, default=0.1)
    ap.add_argument('--gap', type=float, default=0.5)
    ap.add_argument('--enclose', type=float, default=6.0)
    ap.add_argument('--cuff', type=float, default=1.2)
    ap.add_argument('--inner', action='store_true')
    ap.add_argument('--inner-depth', type=float, default=1.5)
    ap.add_argument('--inner-fps', type=float, default=10)
    ap.add_argument('--stretch', type=float, default=1.8)
    ap.add_argument('--extend', type=float, default=0.35)
    ap.add_argument('--stretch-t', default='0.2,0.95')
    ap.add_argument('--json')
    ap.add_argument('--list-joints', action='store_true')
    ap.add_argument('--rest-only', action='store_true')
    a = ap.parse_args()
    model = glb_pose.Model(glb_pose.Glb(a.glb))
    nodes = model.glb.json['nodes']
    jnames = [nodes[j].get('name', '') for j in model.joints]
    bind = {jnames[k]: np.linalg.inv(model.inverse_binds[k])[:3, 3] for k in range(len(jnames))}
    if a.list_joints:
        for k, nm in enumerate(jnames):
            print(k, nm, np.round(bind[nm], 3))
        return

    def joint(sub):
        hits = [nm for nm in jnames if sub.lower() == nm.lower()] or \
               [nm for nm in jnames if sub.lower() in nm.lower()]
        if not hits:
            sys.exit(f'no joint matches {sub}')
        return min(hits, key=len)
    zones = []
    specs = a.zone or ['L_forearm:L Forearm,L Hand', 'R_forearm:R Forearm,R Hand']
    for spec in specs:
        name, rest = spec.split(':', 1)
        parts = rest.split(',')
        r = float(parts[2]) / 100 if len(parts) > 2 else 0.09
        ja, jb = joint(parts[0]), joint(parts[1])
        A, B = bind[ja], bind[jb]
        d = B - A
        zones.append({'name': name, 'joints': [ja, jb], 'a': A - a.extend * d, 'b': B + a.extend * d, 'r': r,
                      'A': A, 'B': B, 'nodes': [model.joints[jnames.index(ja)], model.joints[jnames.index(jb)]]})
    P, T, Jn, Wt, weld, TW, piece = load(model)
    n = int(weld.max()) + 1
    rep = rp = weld_rep = None
    first = np.zeros(n, np.int64); first[weld[::-1]] = np.arange(len(weld))[::-1]
    PW = P[first]
    bnd, alle = boundary_edges(TW)
    tri_piece = piece[TW[:, 0]]
    cover = a.cover / 100
    out = {'glb': a.glb, 'zones': {}}
    # rest: boundaries per zone, bare or covered
    for z in zones:
        dist, _ = seg_dist(PW, z['a'], z['b'])
        inz = dist < z['r']
        z['inz_w'] = inz
        zb = bnd[inz[bnd[:, 0]] & inz[bnd[:, 1]]]
        bv = np.unique(zb)
        z['bv'] = bv
        # nearest surface of another piece for each boundary vertex
        mask = np.zeros(len(T), bool)
        tri_in = inz[TW].any(1)
        bare = np.zeros(len(bv), bool); d0 = np.full(len(bv), np.nan)
        for pc in np.unique(piece[bv]):
            sel = piece[bv] == pc
            other = tri_in & (tri_piece != pc)
            pts, _ = surface_samples(P, T, other)
            if not len(pts):
                bare[sel] = True; continue
            dd, _ = cKDTree(pts).query(PW[bv[sel]])
            d0[sel] = dd; bare[sel] = dd > cover
        # enclosed: the outward ray meets another piece
        enc = np.zeros(len(bv), bool)
        for pc in np.unique(piece[bv[bare]]) if bare.any() else []:
            sel = bare & (piece[bv] == pc)
            other = tri_in & (tri_piece != pc)
            enc[sel] = ray_any(PW[bv[sel]], outward(PW[bv[sel]], z['A'], z['B']), P, T[other], a.enclose / 100)
        bare = bare & ~enc
        cuffv = np.zeros(len(bv), bool)
        for pc in np.unique(piece[bv[bare]]) if bare.any() else []:
            sel = bare & (piece[bv] == pc)
            other = tri_in & (tri_piece != pc)
            cuffv[sel] = ray_any(PW[bv[sel]], -outward(PW[bv[sel]], z['A'], z['B']), P, T[other], a.cuff / 100)
        bare = bare & ~cuffv
        z['d0'] = d0; z['bare'] = bare; z['enc'] = enc; z['cuffv'] = cuffv
        z['inner'] = np.zeros(0, int)
        if a.inner:
            zv = np.nonzero(inz)[0]
            zv = zv[~np.isin(zv, bv)]
            hid = np.zeros(len(zv), bool)
            for pc in np.unique(piece[zv]):
                sel = piece[zv] == pc
                other = tri_in & (tri_piece != pc)
                hid[sel] = ray_any(PW[zv[sel]], outward(PW[zv[sel]], z['A'], z['B']), P, T[other], a.inner_depth / 100)
            z['inner'] = zv[hid]
        be_bare = zb[bare[np.searchsorted(bv, zb[:, 0])] | bare[np.searchsorted(bv, zb[:, 1])]] if len(zb) else zb
        L = np.linalg.norm(PW[zb[:, 0]] - PW[zb[:, 1]], axis=1) if len(zb) else np.zeros(0)
        Lb = np.linalg.norm(PW[be_bare[:, 0]] - PW[be_bare[:, 1]], axis=1) if len(be_bare) else np.zeros(0)
        st0, st1 = (float(x) for x in a.stretch_t.split(','))
        dz = z['B'] - z['A']
        tz = ((PW - z['A']) @ dz) / max(dz @ dz, 1e-12)
        core = inz & (tz >= st0) & (tz <= st1)
        ze = alle[core[alle[:, 0]] & core[alle[:, 1]]]
        z['edges'] = ze; z['L0'] = np.linalg.norm(PW[ze[:, 0]] - PW[ze[:, 1]], axis=1)
        out['zones'][z['name']] = {
            'joints': z['joints'], 'vertices': int(inz.sum()), 'boundary_edges': int(len(zb)),
            'boundary_length_cm': round(float(L.sum() * 100), 2), 'bare_edges': int(len(be_bare)),
            'bare_length_cm': round(float(Lb.sum() * 100), 2), 'enclosed_vertices': int(enc.sum()),
            'inner_vertices': int(len(z['inner'])), 'cuff_vertices': int(cuffv.sum()),
            'bare_at': np.round(PW[np.unique(be_bare)].mean(0), 3).tolist() if len(be_bare) else None,
            'bare_t': [round(float(tz[np.unique(be_bare)].min()), 3), round(float(tz[np.unique(be_bare)].max()), 3)]
            if len(be_bare) else None,
            'pieces_with_boundary': int(len(np.unique(piece[bv]))) if len(bv) else 0, 'clips': {}}
    clips = [c for c in (a.clips.split(',') if a.clips else list(model.clips))] if not a.rest_only else []
    # copies of a welded vertex: pairs (i, first[weld[i]]) with i != first
    dup = np.nonzero(np.arange(len(weld)) != first[weld])[0]
    for clip in clips:
        times = model.clip_times(clip)
        nfr = max(2, int(round((times[-1] - times[0]) * a.fps)) + 1)
        acc = {z['name']: {'split': 0.0, 'gap': 0.0, 'stretch': 1.0, 'squash': 1.0, 't_split': 0, 't_gap': 0,
                           't_stretch': 0, 'exposed': 0, 't_exposed': 0, 'inner_out': 0, 't_inner': 0} for z in zones}
        t_prev = -1.0
        for t in np.linspace(times[0], times[-1], nfr):
            world = model.world(model.sample(clip, t))
            Q = model.skinned_positions(world)
            Q = np.concatenate([q for (q, _), p in zip(Q, model.primitives) if p['skinned']])
            for z in zones:
                r = acc[z['name']]
                inz = z['inz_w']
                dsel = dup[inz[weld[dup]]]
                if len(dsel):
                    s = float(np.linalg.norm(Q[dsel] - Q[first[weld[dsel]]], axis=1).max())
                    if s > r['split']:
                        r['split'], r['t_split'] = s, float(t)
                QW = Q[first]
                if len(z['edges']):
                    ratio = np.linalg.norm(QW[z['edges'][:, 0]] - QW[z['edges'][:, 1]], axis=1) / \
                        np.maximum(z['L0'], 1e-6)
                    ratio = ratio[z['L0'] > 2e-3]
                    if len(ratio):
                        if ratio.max() > r['stretch']:
                            r['stretch'], r['t_stretch'] = float(ratio.max()), float(t)
                        r['squash'] = min(r['squash'], float(ratio.min()))
                bv = z['bv']
                QW = Q[first]
                ne = 0
                if z['cuffv'].any():
                    ja_, jb_ = z['nodes']
                    pa, pb = world[ja_][:3, 3], world[jb_][:3, 3]
                    cv = bv[z['cuffv']]
                    tri_in = inz[TW].any(1)
                    held = np.zeros(len(cv), bool)
                    for pc in np.unique(piece[cv]):
                        sel = piece[cv] == pc
                        held[sel] = ray_any(QW[cv[sel]], -outward(QW[cv[sel]], pa, pb), Q,
                                            T[tri_in & (tri_piece != pc)], 1.5 * a.cuff / 100)
                    ne += int((~held).sum())
                    if DEBUG and (~held).any() and not z.get('_dbg'):
                        z['_dbg'] = 1
                        dz_ = pb - pa
                        print('DEBUG', clip, round(float(t), 3), z['name'], 'cuff open (rest pos, t along joint):',
                              [(np.round(PW[i], 3).tolist(), round(float(((QW[i] - pa) @ dz_) / (dz_ @ dz_)), 3))
                               for i in cv[~held]])
                if z['enc'].any():
                    ja_, jb_ = z['nodes']
                    pa, pb = world[ja_][:3, 3], world[jb_][:3, 3]
                    ev = bv[z['enc']]
                    tri_in = inz[TW].any(1)
                    hid = np.zeros(len(ev), bool)
                    for pc in np.unique(piece[ev]):
                        sel = piece[ev] == pc
                        hid[sel] = ray_any(QW[ev[sel]], outward(QW[ev[sel]], pa, pb), Q,
                                           T[tri_in & (tri_piece != pc)], a.enclose / 100)
                    ne += int((~hid).sum())
                if ne > r['exposed']:
                    r['exposed'], r['t_exposed'] = ne, float(t)
                if len(z['inner']) and (round(float(t) * a.inner_fps) != round(float(t_prev) * a.inner_fps) or t == times[0]):
                    ja_, jb_ = z['nodes']
                    pa, pb = world[ja_][:3, 3], world[jb_][:3, 3]
                    iv = z['inner']
                    tri_in = inz[TW].any(1)
                    hid = np.zeros(len(iv), bool)
                    for pc in np.unique(piece[iv]):
                        sel = piece[iv] == pc
                        hid[sel] = ray_any(QW[iv[sel]], outward(QW[iv[sel]], pa, pb), Q,
                                           T[tri_in & (tri_piece != pc)], 2 * a.inner_depth / 100)
                    ni = int((~hid).sum())
                    if ni > r['inner_out']:
                        r['inner_out'], r['t_inner'] = ni, float(t)
                cov = bv[~z['bare'] & ~z['enc'] & ~z['cuffv']] if len(bv) else bv
                if len(cov):
                    tri_in = inz[TW].any(1)
                    for pc in np.unique(piece[cov]):
                        sel = piece[cov] == pc
                        pts, _ = surface_samples(Q, T, tri_in & (tri_piece != pc))
                        if not len(pts):
                            continue
                        dd, _ = cKDTree(pts).query(QW[cov[sel]])
                        d0 = z['d0'][~z['bare'] & ~z['enc'] & ~z['cuffv']][sel]
                        g = float((dd - d0).max())
                        if g > r['gap']:
                            r['gap'], r['t_gap'] = g, float(t)
            t_prev = t
        for z in zones:
            r = acc[z['name']]
            out['zones'][z['name']]['clips'][clip] = {
                'split_cm': round(r['split'] * 100, 3), 't_split': round(r['t_split'], 3),
                'gap_cm': round(r['gap'] * 100, 3), 't_gap': round(r['t_gap'], 3),
                'stretch': round(r['stretch'], 3), 't_stretch': round(r['t_stretch'], 3),
                'squash': round(r['squash'], 3), 'exposed': r['exposed'], 't_exposed': round(r['t_exposed'], 3),
                'inner_out': r['inner_out'], 't_inner': round(r['t_inner'], 3)}
    fails = []
    for z in zones:
        zo = out['zones'][z['name']]
        why = []
        if zo['bare_edges']:
            why.append(f"{zo['bare_edges']} bare boundary edges ({zo['bare_length_cm']} cm) at rest")
        for clip, c in zo['clips'].items():
            if c['split_cm'] > a.split * 1:
                why.append(f"{clip} split {c['split_cm']} cm at {c['t_split']}")
            if c['gap_cm'] > a.gap:
                why.append(f"{clip} gap +{c['gap_cm']} cm at {c['t_gap']}")
            if c.get('inner_out'):
                why.append(f"{clip} {c['inner_out']} hidden vertices poke out at {c['t_inner']}")
            if c['exposed']:
                why.append(f"{clip} {c['exposed']} enclosed or cuff boundary vertices open at {c['t_exposed']}")
            if c['stretch'] > a.stretch:
                why.append(f"{clip} stretch {c['stretch']} at {c['t_stretch']}")
        zo['verdict'] = 'FAIL' if why else 'PASS'
        zo['why'] = why
        if why:
            fails.append(z['name'])
        worst = lambda k: max((c[k] for c in zo['clips'].values()), default=0)
        print(f"SEAMZONE {z['name']} {zo['verdict']} joints {z['joints'][0]}->{z['joints'][1]} "
              f"boundary {zo['boundary_edges']} edges {zo['boundary_length_cm']} cm, bare {zo['bare_edges']} "
              f"({zo['bare_length_cm']} cm){' at ' + str(zo['bare_at']) if zo['bare_at'] else ''}, enclosed "
              f"{zo['enclosed_vertices']} v, inner {zo['inner_vertices']} v; "
              f"clips {len(zo['clips'])}: split max {worst('split_cm')} cm, gap max +{worst('gap_cm')} cm, "
              f"exposed max {worst('exposed')}, inner out max {worst('inner_out')}, stretch max {worst('stretch')}, squash min "
              f"{min((c['squash'] for c in zo['clips'].values()), default=1)}")
        for w in why[:8]:
            print('   ', w)
    out['verdict'] = 'FAIL' if fails else 'PASS'
    out['limits'] = {'cover_cm': a.cover, 'split_cm': a.split, 'gap_cm': a.gap, 'stretch': a.stretch}
    print('SEAMGATE', out['verdict'], a.glb)
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
