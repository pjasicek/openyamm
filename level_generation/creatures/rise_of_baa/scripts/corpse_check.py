#!/usr/bin/env python3
"""Corpse check (audit fix lane F2, 2026-12-12): does a Rise of Baa monster die onto the floor and lie there?

Measures each bound tier (descriptor of bindings_draft.yml: body GLB, skin, attachments, dying and dead clips) on the
GLB as the engine poses it (glb_pose: hierarchy, LINEAR/STEP keys, skinning; LOD0 meshes, shadow meshes left out,
collapsed parts and primitives whose material under the tier's skin is fully transparent hidden), with every attachment placed on its node the way the bindings attach it. Units in the report
are world units (model units x the binding's scale; the floor is y = 0, see claude_shared/floor/README.md).

  floor      the lowest visible point over the whole Death clip (sampled at --fps) and in Dead, body and props apart:
             nothing below the floor (tolerance: the larger of 2.5 units and 1 % of the binding height).
  parts      per body part (joints grouped by name down the hierarchy: head, torso, pelvis, arm_L/R, leg_L/R, tail,
             cape (capes and cloaks, which may lie open), cloth (robes, skirts, coats),
             wing, prop, other), its lowest and highest point in Dead. The corpse rests on the floor: torso and
             pelvis lowest points within --max-torso / --max-pelvis units of it (a corpse resting on a topknot, a crest
             or a raised hip fails), and the legs not floating (the lower leg's lowest point within --max-leg).
  props      per attachment in Dead: lowest and highest point, the angle of its long axis to the floor, the gap from
             its surface to the body. A held prop (node under a hand) must lie on the floor or with the hand: its
             lowest point within --max-prop-low of the floor and no point higher than the corpse's own top plus
             --max-prop-rise (a weapon held up fails), and never under the floor. A worn prop (helmet, shield on the
             back) must stay on the body: gap <= --max-worn-gap, and, unless it lies on the floor, its part over the
             body must rest on it: support gap (median of its height over the body's top surface straight
             below) <= --max-support-gap (a shield slung on the back hangs flat over a face-down corpse otherwise).
  pop        largest vertex jump (props included) between Death's last frame and Dead's first frame, and inside Dead
             (first vs last frame): <= --max-pop.
  hollow     the inside of a robe or skirt showing: splat-rendered views (top, and eight azimuths at 35 and at 10 deg
             elevation) of Dead and of Standing; the share of covered pixels that show a shell part (cloth, or the
             torso and pelvis skin a coat is weighted to) from inside, its visible side facing the torso, pelvis and
             leg bones (a back face, or the inner copy of a double-sided robe). Fails when Dead shows more than
             --max-hollow percent points above Standing in its worst view. Calibration 2026-12-12: wraith (robe open,
             hollow up) +18, crimson lord +27; clean corpses (swordsman, crossbowman, soldier, troll) +0.5 to +5.

Usage:
  corpse_check.py --family servant [--family crossbowman ...] | --all
                  [--override <bound model path>=<glb> ...]   e.g. engine/models/rob_servant.glb=/abs/export.glb
                  [--rebind <attachment model path>=<node> ...]  an attachment on another node than the binding's
                  (a corpse_fix.py socket before the binding names it)
                  [--json out.json] [--fps 30] [--no-hollow]
Exit 0 when every measured tier passes, 1 otherwise.
"""
import argparse
import fnmatch
import json
import math
import re
import sys
from pathlib import Path

import numpy as np
import yaml
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROB = HERE.parent
REPO = ROB.parents[2]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402

COLLAPSED_AREA = 1e-8
# (group, pattern) in priority order; a joint takes the first match on its own name, otherwise its parent's group.
GROUPS = [
    ('prop', re.compile(r'(^|[_ ])(sword\w*|staff|b_staff|bow|stringnock|arrow|dagger|club|scythe|xbase|flail\w*|'
                        r'whip\w*|spear|hammer|mace|axe|weapon)$|^socket', re.I)),
    ('cape', re.compile(r'cape|cloak|mantle', re.I)),
    ('cloth', re.compile(r'robe|skirt|sheet|coat|tabard|loin|sash|dress|shroud|sleeve|hem', re.I)),
    ('wing', re.compile(r'wing|^xw[a-z]', re.I)),
    ('tail', re.compile(r'tail', re.I)),
    ('head', re.compile(r'head|neck|jaw|skull|tong|ponytail|hair|fang', re.I)),
    ('arm', re.compile(r'clavicle|scapula|upperarm|forearm|fore_arm|hand|finger|thumb|index|middle|ring\d|pinky|'
                       r'frontpaw|^[lr]hand|elbow|wrist|shoulder', re.I)),
    ('leg', re.compile(r'thigh|calf|shin|foot|toe|horselink|hindpaw|knee|ankle|leg', re.I)),
    ('pelvis', re.compile(r'pelvis|hips?$|root', re.I)),
    ('torso', re.compile(r'spine|chest|torso|body|belly|abdomen', re.I)),
]
SIDE = re.compile(r'(^|[_ .])(L|R)([_ .]|$|\d)|_(L|R)$|^(L|R)[A-Z]|(Left|Right)', re.I)
LOWER_LEG = re.compile(r'calf|shin|foot|toe|horselink|hindpaw|ankle', re.I)
HAND = re.compile(r'hand|paw|palm', re.I)
VIEWS = {'top': (0.0, 1.0, 0.0)}
for _el in (35.0, 10.0):
    for _az in range(0, 360, 45):
        _e, _a = math.radians(_el), math.radians(_az)
        VIEWS[f"az{_az}_el{int(_el)}"] = (math.cos(_e) * math.sin(_a), math.sin(_e), math.cos(_e) * math.cos(_a))


def side_of(name):
    m = SIDE.search(name)
    if not m:
        return ''
    s = next(g for g in m.groups()[1:] if g)
    return s[0].upper()


def resolve_bindings():
    data = yaml.safe_load((ROB / 'bindings_draft.yml').read_text())
    by = {e['descriptor']: e for e in data if isinstance(e, dict) and 'descriptor' in e}
    out = []
    for e in by.values():
        chain, seen = [e], set()
        while chain[-1].get('same_as') in by and chain[-1]['same_as'] not in seen:
            seen.add(chain[-1]['same_as'])
            chain.append(by[chain[-1]['same_as']])
        clips, att, model, scale, skin, height = {}, None, None, None, None, None
        for x in reversed(chain):
            clips.update(x.get('clips') or {})
            clips.update(x.get('clip_overrides') or {})
        for x in chain:
            att = x['attachments'] if att is None and 'attachments' in x else att
            model = model or x.get('model')
            scale = scale or x.get('scale')
            skin = skin or x.get('skin')
            height = height or x.get('height')
        out.append({'descriptor': e['descriptor'], 'model': model, 'scale': float(scale or 1.0), 'skin': skin,
                    'height': float(height or 0), 'attachments': att or [], 'dying': clips.get('dying'),
                    'dead': clips.get('dead'), 'standing': clips.get('standing')})
    return out


def family_of(model, stems):
    base = Path(model).stem
    best = None
    for fam, stem in stems.items():
        s = re.sub(r'_a$', '', stem) if fam == 'water_spirit' else stem
        if base == s or base.startswith(s + '_'):
            if best is None or len(s) > len(re.sub(r'_a$', '', stems[best]) if best == 'water_spirit' else stems[best]):
                best = fam
    return best


class Body:
    """One body GLB with its attachments, posed per clip and time."""

    def __init__(self, path, attachments, override, skin=None):
        self.glb = path if isinstance(path, Glb) else Glb(path)
        self.m = Model(self.glb)
        js = self.glb.json
        self.names = [n.get('name', '') for n in js['nodes']]
        variants = [v['name'] for v in js.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
        vi = variants.index(skin) if skin in variants else None
        # the mesh primitives in Model's order (LOD0 triangles), for their material under this skin
        jprims = []
        for k in self.m.order:
            node = js['nodes'][k]
            if 'mesh' not in node:
                continue
            mesh = js['meshes'][node['mesh']]
            found = re.search(r'LOD(\d)', mesh.get('name') or node.get('name') or '', re.I)
            if found and found.group(1) != '0':
                continue
            jprims += [pr for pr in mesh['primitives'] if pr.get('mode', 4) == 4]
        keep = []
        for p, jp in zip(self.m.primitives, jprims):
            node = js['nodes'][p['node']]
            label = (js['meshes'][node['mesh']].get('name') or '') + ' ' + (node.get('name') or '')
            if 'shadow' in label.lower():
                continue
            mat = jp.get('material')
            for mp in jp.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', []):
                if vi is not None and vi in mp['variants']:
                    mat = mp['material']
            if mat is not None:
                mj = js['materials'][mat]
                alpha = mj.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[3]
                if mj.get('alphaMode') in ('MASK', 'BLEND') and alpha <= 0.0:
                    continue   # hidden for this skin (a transparent split primitive)
            keep.append(p)
        self.prims = keep
        # joint groups down the hierarchy
        self.group = {}
        for k in self.m.order:
            nm = self.names[k]
            g = next((grp for grp, rx in GROUPS if rx.search(nm)), None)
            par = self.m.parent[k]
            if g is None:
                g = self.group.get(par, ('torso', ''))[0] if par >= 0 else 'torso'
                sd = self.group.get(par, ('', ''))[1] if par >= 0 else ''
            else:
                sd = side_of(nm) if g in ('arm', 'leg', 'wing') else ''
                if g in ('arm', 'leg', 'wing') and not sd and par >= 0:
                    sd = self.group.get(par, ('', ''))[1]
            lower = g == 'leg' and (LOWER_LEG.search(nm) is not None or self.group.get(par, ('', '', False))[2])
            self.group[k] = (g, sd, bool(lower))
        self.vgroup = []
        for p in self.prims:
            if p['skinned']:
                j = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
                dom = np.array(self.m.joints)[j]
            else:
                dom = np.full(len(p['positions']), p['node'])
            self.vgroup.append(dom)
        self.vdom = np.concatenate(self.vgroup)
        labs = {}
        for k in set(self.vdom.tolist()):
            g, sd, lower = self.group.get(k, ('other', '', False))
            labs[k] = g + (('_' + sd) if sd else '')
        self.vlabel = np.array([labs[k] for k in self.vdom])
        self.vlower = np.array([self.group.get(k, ('', '', False))[2] for k in self.vdom])
        # attachments
        self.props = []
        for a in attachments:
            mp = override.get(a['model'], REPO / 'assets_dev' / a['model'])
            if a['node'] not in self.names:
                self.props.append({'model': a['model'], 'node': a['node'], 'error': 'node missing'})
                continue
            pm = Model(Glb(mp))
            Wp = pm.world({})
            V, T, off = [], [], 0
            pj = pm.glb.json
            for pr in pm.primitives:
                node = pj['nodes'][pr['node']]
                label = (pj['meshes'][node['mesh']].get('name') or '') + ' ' + (node.get('name') or '')
                if 'shadow' in label.lower():
                    continue
                v = (np.c_[pr['positions'], np.ones(len(pr['positions']))] @ Wp[pr['node']].T)[:, :3]
                V.append(v)
                T.append(pr['triangles'] + off)
                off += len(v)
            k = self.names.index(a['node'])
            held, x = False, k
            while x >= 0:
                if HAND.search(self.names[x]) and self.group.get(x, ('',))[0] in ('arm', 'prop'):
                    held = True
                    break
                x = self.m.parent[x]
            self.props.append({'model': a['model'], 'node': a['node'], 'k': k, 'V': np.vstack(V), 'T': np.vstack(T),
                               'held': held})

    def pose(self, clip, t, hook=None):
        """Posed body and props; hook(local, clip, t) may change the sampled local TRS first (corpse_fix.py)."""
        local = self.m.sample(clip, t)
        if hook is not None:
            hook(local, clip, t)
        W = self.m.world(local)
        palette = W[self.m.joints] @ self.m.inverse_binds if self.m.joints else None
        pts, tris, off = [], [], 0
        for p in self.prims:
            h = np.c_[p['positions'], np.ones(len(p['positions']))]
            if p['skinned']:
                bl = np.einsum('vk,vkij->vij', p['weights'], palette[p['joints']])
                x = np.einsum('vij,vj->vi', bl, h)[:, :3]
            else:
                x = (h @ W[p['node']].T)[:, :3]
            pts.append(x)
            tris.append(p['triangles'] + off)
            off += len(x)
        X = np.vstack(pts)
        Tr = np.vstack(tris)
        a, b, c = X[Tr[:, 0]], X[Tr[:, 1]], X[Tr[:, 2]]
        ok = np.linalg.norm(np.cross(b - a, c - a), axis=1) > COLLAPSED_AREA
        vis = np.zeros(len(X), bool)
        vis[np.unique(Tr[ok])] = True
        P = []
        for pr in self.props:
            if 'error' in pr:
                P.append(None)
                continue
            S = W[pr['k']]
            Y = (np.c_[pr['V'], np.ones(len(pr['V']))] @ S.T)[:, :3]
            a2, b2, c2 = Y[pr['T'][:, 0]], Y[pr['T'][:, 1]], Y[pr['T'][:, 2]]
            ok2 = np.linalg.norm(np.cross(b2 - a2, c2 - a2), axis=1) > COLLAPSED_AREA
            P.append((Y, pr['T'][ok2]))
        return {'W': W, 'X': X, 'T': Tr[ok], 'vis': vis, 'props': P}


def clip_end(m, clip):
    times = m.clip_times(clip)
    return times[-1] if times else 0.0


def bone_segments(body, W):
    """Bone segments (parent joint -> joint) of the torso, pelvis and legs, posed by W: what a robe wraps."""
    keep = {k for k in body.m.joints if body.group.get(k, ('',))[0] in ('torso', 'pelvis', 'leg')}
    seg = [(W[body.m.parent[k]][:3, 3], W[k][:3, 3]) for k in keep if body.m.parent[k] in keep]
    if not seg:
        seg = [(W[k][:3, 3], W[k][:3, 3]) for k in keep]
    return np.array([s[0] for s in seg]), np.array([s[1] for s in seg])


def nearest_on_segments(P, A, B):
    """Nearest point on any segment (A[i], B[i]) for each point of P."""
    best = np.full(len(P), np.inf)
    out = np.zeros_like(P)
    for a, b in zip(A, B):
        ab = b - a
        tt = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-12), 0.0, 1.0)
        q = a + tt[:, None] * ab
        dd = np.einsum('ij,ij->i', P - q, P - q)
        better = dd < best
        best[better] = dd[better]
        out[better] = q[better]
    return out


def splat(points_tris, d, pix, bones):
    """Seen from direction d (toward the camera): the share of covered pixels showing a shell part (cloth, or the
    torso and pelvis skin a coat is often weighted to) from inside, its visible side facing the torso, pelvis and leg
    bones (a back face, or the inner copy of a double-sided robe). points_tris: (positions, triangles, shell flag per
    triangle). (share, pixels)."""
    d = np.asarray(d, float)
    d = d / np.linalg.norm(d)
    up = np.array([0.0, 1.0, 0.0]) if abs(d[1]) < 0.95 else np.array([0.0, 0.0, -1.0])
    r = np.cross(up, d)
    r /= np.linalg.norm(r)
    u = np.cross(d, r)
    S, F, N, Z = [], [], [], []
    rng = np.random.default_rng(3)
    for X, T, shell in points_tris:
        if len(T) == 0:
            continue
        A, B, C = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]
        n = np.cross(B - A, C - A)
        area = np.linalg.norm(n, axis=1) / 2
        n = n / np.maximum(2 * area[:, None], 1e-15)
        face = (n @ d) > 0
        cnt = np.clip(np.ceil(area / (pix * 0.6) ** 2).astype(int), 1, 64)
        idx = np.repeat(np.arange(len(A)), cnt)
        r1, r2 = rng.random(len(idx)), rng.random(len(idx))
        fl = r1 + r2 > 1
        r1[fl], r2[fl] = 1 - r1[fl], 1 - r2[fl]
        S.append(A[idx] + (B[idx] - A[idx]) * r1[:, None] + (C[idx] - A[idx]) * r2[:, None])
        F.append(face[idx])
        N.append(n[idx])
        Z.append(shell[idx])
    S = np.vstack(S)
    Z = np.concatenate(Z)
    F = np.concatenate(F)
    N = np.vstack(N)
    px = np.floor(S @ r / pix).astype(np.int64)
    py = np.floor(S @ u / pix).astype(np.int64)
    dep = S @ d - np.where(F, 0.0, 2.0 * pix)  # coincident inner layers (double-sided copies) lose to the outer face
    key = (px - px.min()) * (py.max() - py.min() + 1) + (py - py.min())
    order = np.lexsort((dep, key))
    last = np.r_[key[order][1:] != key[order][:-1], True]
    win = order[last]
    seen = np.where(F[win, None], N[win], -N[win])  # the side the camera sees
    q = nearest_on_segments(S[win], *bones)
    inward = np.einsum('ij,ij->i', seen, q - S[win]) > 0.25 * np.linalg.norm(q - S[win], axis=1)
    return float((inward & Z[win]).mean()), int(len(win))


def measure(body, tier, fps, hollow):
    m = body.m
    sc = tier['scale']
    H = tier['height'] or 0.0
    tol = max(2.5, 0.01 * H)
    death, dead = tier['dying'], tier['dead']
    rep = {'descriptor': tier['descriptor'], 'skin': tier['skin'], 'scale': sc, 'death': death, 'dead': dead,
           'floor_tol': round(tol, 2)}
    if death not in m.clips or dead not in m.clips:
        rep['error'] = f'clip missing ({death}, {dead})'
        return rep
    t_end = clip_end(m, death)
    # floor over the Death sweep
    lows, plows = [], []
    for t in np.arange(0.0, t_end + 1e-6, 1.0 / fps).tolist() + [t_end]:
        q = body.pose(death, t)
        lows.append((float(q['X'][q['vis'], 1].min()) * sc, t))
        pl = [float(p[0][np.unique(p[1])][:, 1].min()) * sc for p in q['props'] if p is not None and len(p[1])]
        if pl:
            plows.append((min(pl), t))
    rep['death_body_low'] = round(min(lows)[0], 2)
    rep['death_body_low_t'] = round(min(lows)[1], 3)
    if plows:
        rep['death_prop_low'] = round(min(plows)[0], 2)
        rep['death_prop_low_t'] = round(min(plows)[1], 3)
    qe = body.pose(death, t_end)
    qd = body.pose(dead, 0.0)
    qd2 = body.pose(dead, clip_end(m, dead))
    # pop
    def allpts(q):
        out = [q['X']]
        out += [p[0] for p in q['props'] if p is not None]
        return np.vstack(out)
    pe, pd, pd2 = allpts(qe), allpts(qd), allpts(qd2)
    rep['pop_death_dead'] = round(float(np.linalg.norm(pe - pd, axis=1).max()) * sc, 2)
    rep['pop_in_dead'] = round(float(np.linalg.norm(pd - pd2, axis=1).max()) * sc, 2)
    jump = np.linalg.norm(pe[:len(qe['X'])] - pd[:len(qd['X'])], axis=1)
    if rep['pop_death_dead'] > 0.5:
        labs, cnt = np.unique(body.vlabel[jump * sc > 0.5 * rep['pop_death_dead']], return_counts=True)
        rep['pop_parts'] = {str(a): int(b) for a, b in zip(labs, cnt)}
    # parts in Dead
    X, vis = qd['X'], qd['vis']
    parts = {}
    for lab in sorted(set(body.vlabel.tolist())):
        sel = (body.vlabel == lab) & vis
        if sel.sum():
            parts[lab] = [round(float(X[sel, 1].min()) * sc, 2), round(float(X[sel, 1].max()) * sc, 2)]
    rep['parts'] = parts
    body_low = float(X[vis, 1].min()) * sc
    body_high = float(X[vis & ~np.isin(body.vlabel, ['prop']), 1].max()) * sc
    rep['dead_body_low'] = round(body_low, 2)
    rep['dead_body_high'] = round(body_high, 2)
    rest_on = body.vlabel[vis][int(np.argmin(X[vis, 1]))]
    rep['rests_on'] = str(rest_on)

    def low_of(prefix):
        sel = np.char.startswith(body.vlabel.astype(str), prefix) & vis
        return round(float(X[sel, 1].min()) * sc, 2) if sel.any() else None
    rep['torso_low'] = low_of('torso')
    rep['pelvis_low'] = low_of('pelvis')
    legs = {}
    for sd in ('L', 'R', ''):
        lab = 'leg' + (('_' + sd) if sd else '')
        sel = (body.vlabel == lab) & body.vlower & vis
        if sel.any():
            legs[lab] = round(float(X[sel, 1].min()) * sc, 2)
    rep['lower_leg_low'] = legs
    # props in Dead; a height map of the body seen from above for the props' support gap
    bodyp = X[vis & (body.vlabel != 'prop')]
    tree = cKDTree(bodyp)
    cell = (H / sc / 100.0) if H else 0.01
    hmap = {}
    for key_, yv in zip(map(tuple, np.floor(bodyp[:, [0, 2]] / cell).astype(np.int64)), bodyp[:, 1]):
        if yv > hmap.get(key_, -1e9):
            hmap[key_] = yv
    props = []
    for pr, q in zip(body.props, qd['props']):
        if q is None:
            props.append({'model': pr['model'], 'node': pr['node'], 'error': pr.get('error')})
            continue
        Y, T = q
        if len(T) == 0:
            props.append({'model': pr['model'], 'node': pr['node'], 'hidden': True})
            continue
        Yv = Y[np.unique(T)]
        c = Yv.mean(0)
        ax = np.linalg.eigh(np.cov((Yv - c).T))[1][:, -1]
        elev = math.degrees(math.asin(min(1.0, abs(ax[1]))))
        A, B, C = Y[T[:, 0]], Y[T[:, 1]], Y[T[:, 2]]
        smp = np.vstack([Yv, (A + B + C) / 3])
        gap = float(tree.query(smp)[0].min()) * sc
        # support: how far the prop's part over the body hangs above the body's top surface (median of the
        # vertical gaps of its samples that have body under them, the body's top read in 3x3 cells around each)
        vg = []
        for x_, y_, z_ in smp:
            i0, k0 = int(np.floor(x_ / cell)), int(np.floor(z_ / cell))
            tops = [hmap[(i0 + di, k0 + dk)] for di in (-1, 0, 1) for dk in (-1, 0, 1) if (i0 + di, k0 + dk) in hmap]
            if tops and y_ > max(tops) - 2 * cell:
                vg.append(y_ - max(tops))
        support = round(float(np.percentile(vg, 50)) * sc, 2) if len(vg) >= 5 else None
        props.append({'model': Path(pr['model']).stem, 'node': pr['node'], 'held': pr['held'],
                      'low': round(float(Yv[:, 1].min()) * sc, 2), 'high': round(float(Yv[:, 1].max()) * sc, 2),
                      'axis_elev_deg': round(elev, 1), 'gap_to_body': round(gap, 2), 'support_gap': support})
    rep['props'] = props
    if hollow:
        stand = tier.get('standing') if tier.get('standing') in m.clips else None
        Hm = (H / sc) if H else 1.0
        pix = Hm / 160.0
        shell = np.isin(body.vlabel, ['cloth', 'torso', 'pelvis'])
        dead_tris = [(qd['X'], qd['T'], shell[qd['T'][:, 0]])] + \
            [(p[0], p[1], np.zeros(len(p[1]), bool)) for p in qd['props'] if p is not None]
        hv = {}
        bones_d = bone_segments(body, qd['W'])
        if stand:
            qs = body.pose(stand, 0.0)
            st_tris = [(qs['X'], qs['T'], shell[qs['T'][:, 0]])] + \
                [(p[0], p[1], np.zeros(len(p[1]), bool)) for p in qs['props'] if p is not None]
            bones_s = bone_segments(body, qs['W'])
        for vn, d in VIEWS.items():
            fb, cov = splat(dead_tris, d, pix, bones_d)
            row = {'dead': round(fb * 100, 2)}
            if stand:
                fs, _ = splat(st_tris, d, pix, bones_s)
                row['standing'] = round(fs * 100, 2)
            hv[vn] = row
        rep['hollow_pct'] = hv
    return rep


# Faults judged and accepted, per bound skin (a body without skins: its descriptor): (start of the fail text, reason).
ACCEPTED = {
    'Brown Bear': [
        ('torso ', 'lies on its left side on the folded left foreleg, the flank 13 cm up over it (F2, 2026-12-12)'),
    ],
    'rob_servant_a': [
        ('torso ', "lies on its right side on the arm and its wide sleeve, as the base MM7 Mage's Dead (mm7_m274); "
                   'the audit did not flag it (F2, 2026-12-12)'),
        ('pelvis ', 'same: the hips ride on the folded robe over the right arm (F2, 2026-12-12)'),
    ],
    **{f'rob_wraith_{t}': [
        ('shell seen from inside', 'the robe is torn into strips: lying flat, their lining shows between them from the '
                                   'low side views (standing 6-8 %); the open hem is gathered shut (F2, 2026-12-12; '
                                   'top 17.6 -> 11.4 %, quarter 16.7 -> 11.0 %)'),
    ] for t in 'abc'},
    'rob_crimson_lord_a': [
        ('torso ', 'lies on its back on the spread cape (F2, 2026-12-12)'),
        ('pelvis ', 'on the cape and the coat skirt under it (F2, 2026-12-12)'),
        ('shell seen from inside', "the coat is open at the front and lies spread under the legs: its lining shows "
                                   "between them (F2, 2026-12-12; legs on the floor: 19.2 -> 15.1 %)"),
    ],
}


def judge(rep, a):
    fails = []
    if 'error' in rep:
        return ['error: ' + rep['error']]
    tol = rep['floor_tol']
    if rep['death_body_low'] < -tol:
        fails.append(f"body {rep['death_body_low']} under the floor in Death at {rep['death_body_low_t']} s")
    if rep['dead_body_low'] < -tol:
        fails.append(f"corpse {rep['dead_body_low']} under the floor")
    if rep.get('death_prop_low') is not None and rep['death_prop_low'] < -tol:
        fails.append(f"prop {rep['death_prop_low']} under the floor in Death at {rep['death_prop_low_t']} s")
    if rep['torso_low'] is not None and rep['torso_low'] > a.max_torso:
        fails.append(f"torso {rep['torso_low']} above the floor (rests on {rep['rests_on']})")
    if rep['pelvis_low'] is not None and rep['pelvis_low'] > a.max_pelvis:
        fails.append(f"pelvis {rep['pelvis_low']} above the floor")
    legs = rep.get('lower_leg_low') or {}
    if legs and min(legs.values()) > a.max_leg:
        fails.append(f"legs float: lower legs lowest {legs}")
    for p in rep.get('props', []):
        if p.get('error') or p.get('hidden'):
            continue
        if p['low'] < -tol:
            fails.append(f"{p['model']} {p['low']} under the floor in Dead")
        if p['held']:
            if p['low'] > a.max_prop_low:
                fails.append(f"{p['model']} held off the floor (lowest {p['low']})")
            if p['high'] > rep['dead_body_high'] + a.max_prop_rise:
                fails.append(f"{p['model']} raised: top {p['high']} over the corpse's {rep['dead_body_high']}")
        elif p['gap_to_body'] > a.max_worn_gap:
            fails.append(f"{p['model']} floats {p['gap_to_body']} off the body")
        elif p['low'] > a.max_prop_low and (p['support_gap'] or 0.0) > a.max_support_gap:
            fails.append(f"{p['model']} hangs {p['support_gap']} over the body under it (lowest {p['low']})")
    if rep['pop_death_dead'] > a.max_pop:
        fails.append(f"Death end -> Dead jump {rep['pop_death_dead']} ({rep.get('pop_parts')})")
    if rep['pop_in_dead'] > a.max_pop:
        fails.append(f"Dead moves {rep['pop_in_dead']}")
    hv = [(row['dead'] - row['standing'], vn, row) for vn, row in (rep.get('hollow_pct') or {}).items()
          if 'standing' in row]
    if hv and max(hv)[0] > a.max_hollow:
        dv, vn, row = max(hv)
        fails.append(f"shell seen from inside, worst from {vn}: {row['dead']} % of the view (standing "
                     f"{row['standing']} %)")
    return fails


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--family', action='append', default=[])
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--override', action='append', default=[])
    ap.add_argument('--rebind', action='append', default=[])
    ap.add_argument('--json')
    ap.add_argument('--fps', type=float, default=30.0)
    ap.add_argument('--no-hollow', action='store_true')
    ap.add_argument('--max-torso', type=float, default=6.0)
    ap.add_argument('--max-pelvis', type=float, default=8.0)
    ap.add_argument('--max-leg', type=float, default=8.0)
    ap.add_argument('--max-prop-low', type=float, default=8.0)
    ap.add_argument('--max-prop-rise', type=float, default=6.0)
    ap.add_argument('--max-worn-gap', type=float, default=2.5)
    ap.add_argument('--max-pop', type=float, default=2.0)
    ap.add_argument('--max-support-gap', type=float, default=6.0)
    ap.add_argument('--max-hollow', type=float, default=8.0)
    a = ap.parse_args()
    override = {}
    for o in a.override:
        k, v = o.split('=', 1)
        override[k] = Path(v)
    rebind = dict(o.split('=', 1) for o in a.rebind)
    fams = {f['id']: f['stem'] for f in json.loads((ROB / 'viewer/families.json').read_text())['families']
            if f['id'] != 'plate_woman'}
    tiers = resolve_bindings()
    wanted = list(fams) if a.all else a.family
    by_fam = {}
    for t in tiers:
        if not t['model']:
            continue
        f = family_of(t['model'], fams)
        if f in wanted:
            by_fam.setdefault(f, []).append(t)
    results, bad = {}, 0
    for fam in wanted:
        seen = {}
        for t in by_fam.get(fam, []):
            key = (t['model'], t['skin'], json.dumps(t['attachments'], sort_keys=True), t['dying'], t['dead'])
            seen.setdefault(key, t)
        bodies = {}
        for key, t in seen.items():
            path = override.get(t['model'], REPO / 'assets_dev' / t['model'])
            atts = [dict(x, node=rebind.get(x['model'], x['node'])) for x in t['attachments']]
            bk = (str(path), json.dumps(atts, sort_keys=True), t['skin'])
            if bk not in bodies:
                bodies[bk] = Body(path, atts, override, t['skin'])
            rep = measure(bodies[bk], t, a.fps, not a.no_hollow)
            rep['glb'] = str(path)
            fails = judge(rep, a)
            acc = ACCEPTED.get(t['skin'] or t['descriptor'], [])   # a body without skins: by its descriptor
            rep['accepted'] = [f"{f} (accepted: {r})" for f in fails for pre, r in acc if f.startswith(pre)]
            rep['fails'] = [f for f in fails if not any(f.startswith(pre) for pre, _ in acc)]
            bad += bool(rep['fails'])
            results.setdefault(fam, []).append(rep)
            tag = 'FAIL' if rep['fails'] else 'PASS'
            pr = ' '.join(f"{p['model']}[{'held' if p.get('held') else 'worn'} low {p.get('low')} high "
                          f"{p.get('high')} elev {p.get('axis_elev_deg')} gap {p.get('gap_to_body')}]"
                          for p in rep.get('props', []) if 'low' in p)
            hv = rep.get('hollow_pct') or {}
            hs = ' '.join(f"{k}:{v['dead']}/{v.get('standing', '-')}" for k, v in hv.items())
            print(f"{tag} {fam} {t['skin'] or t['descriptor']}: death low {rep.get('death_body_low')} | dead low "
                  f"{rep.get('dead_body_low')} high {rep.get('dead_body_high')} rests on {rep.get('rests_on')} | "
                  f"torso {rep.get('torso_low')} pelvis {rep.get('pelvis_low')} legs {rep.get('lower_leg_low')} | "
                  f"pop {rep.get('pop_death_dead')} / {rep.get('pop_in_dead')} | {pr} | hollow dead/stand {hs}")
            for f in rep['fails']:
                print('    -', f)
            for f in rep['accepted']:
                print('    ~', f)
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(results, indent=1) + '\n')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
