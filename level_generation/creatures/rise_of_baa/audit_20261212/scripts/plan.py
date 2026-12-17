#!/usr/bin/env python3
"""Close-up audit shot plan for one family: for every tier of its review viewer, camera and target of every shot,
framed on the posed model (glb_pose) as the viewer shows it (props are primitives of the viewer GLB).

    plan.py <family>    -> audit_20261212/<family>/plan.json

Topics: head, hands (arms, each hand, grips of every held prop), feet, body, attack_strip, motion_misc (death, dead,
walking strip, wings/tails/cloth/tentacles). Views follow the viewer: front +z, right -x (the model's right), left +x,
back -z, quarter (-0.7, 0, 1), rear (-0.7, 0, -1).
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from glb_pose import Glb, Model  # noqa: E402

FOV = math.radians(35.0)
VIEWS = {'front': (0, 0, 1), 'right': (-1, 0, 0), 'left': (1, 0, 0), 'back': (0, 0, -1), 'quarter': (-0.7, 0, 1),
         'rear': (-0.7, 0, -1)}
HEAD = re.compile(r'(^|[ _:])(head|xhead)$', re.I)
FOREARM = re.compile(r'fore ?arm(?!twist)|lowerarm', re.I)
HAND = re.compile(r'(^|[ _])(l|r)[ _]hand$|^(left|right)hand$|^hand_(l|r)$|^frontpaw_(l|r)$', re.I)
FOOT = re.compile(r'(^|[ _])(l|r)[ _]foot$|^(left|right)foot$|^(front|hind)paw_(l|r)$|^tarsus_|^foot_(l|r)$', re.I)
PROP = re.compile(r'^(sword|spear|staff|b_staff|bow|club|dagger|scythe|xbase|ybasesword|ybasedagger|whip_grip|'
                  r'flail_1)$', re.I)
APPENDAGES = [('wings', re.compile(r'wing', re.I)), ('tail', re.compile(r'tail(?!base)|^xtailpiv$', re.I)),
              ('cloth', re.compile(r'cape|cloak|robe|skirt|banner|coat|tabard|loin|sash', re.I)),
              ('tentacles', re.compile(r'^tent\d', re.I)), ('cage', re.compile(r'^cage', re.I)),
              ('back_socket', re.compile(r'^socket_back$', re.I))]
# Families whose rig has no usable head or hand joint names: a joint list for the region instead.
OVERRIDES = {
    'spider': {'head': ['Fang_L', 'Fang_R'], 'head_pad': 2.6},
    'eye': {'head': ['d_evileye', 'd_eyelid', 'd_eyes', 'd_eyes01', 'Box01'], 'head_tree': False},
}


def unit(v):
    v = np.asarray(v, float)
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


class Posed:
    def __init__(self, path):
        self.glb = Glb(path)
        self.m = Model(self.glb)
        nodes = self.glb.json['nodes']
        self.names = [n.get('name', '') for n in nodes]
        self.children = [n.get('children', []) for n in nodes]
        self.parent = self.m.parent
        self.joints = list(self.m.joints)
        self.dom = []  # dominant node per vertex, per primitive
        for p in self.m.primitives:
            if p['skinned']:
                j = p['joints'][np.arange(len(p['joints'])), p['weights'].argmax(1)]
                self.dom.append(np.array(self.joints)[j])
            else:
                self.dom.append(np.full(len(p['positions']), p['node']))
        self.dom_all = np.concatenate(self.dom)
        self.cache = {}
        self.tris = {}

    def tree(self, roots):
        out, stack = set(), list(roots)
        while stack:
            k = stack.pop()
            if k in out:
                continue
            out.add(k)
            stack.extend(self.children[k])
        return out

    def depth(self, k):
        d = 0
        while self.parent[k] >= 0:
            k = self.parent[k]
            d += 1
        return d

    def top(self, cands):
        """Candidates without a candidate ancestor."""
        cs = set(cands)
        out = []
        for c in cands:
            k, ok = self.parent[c], True
            while k >= 0:
                if k in cs:
                    ok = False
                    break
                k = self.parent[k]
            if ok:
                out.append(c)
        return out

    def find(self, rx, among=None):
        pool = among if among is not None else range(len(self.names))
        return [k for k in pool if rx.search(self.names[k])]

    def pose(self, clip, t):
        key = (clip, round(float(t), 5))
        if key not in self.cache:
            W = self.m.world(self.m.sample(clip, t))
            posed = self.m.skinned_positions(W)
            vis = self.m.visible_vertices(posed)
            pts = np.concatenate([p for p, _ in posed])
            mask = np.zeros(len(pts), bool)
            tris = []
            off = 0
            for (p, tr), v in zip(posed, vis):
                mask[off + v] = True
                tris.append(tr + off)
                off += len(p)
            self.cache[key] = (W, pts, mask)
            self.tris[key] = np.concatenate(tris)
        return self.cache[key]

    def region(self, clip, t, nodes):
        W, pts, mask = self.pose(clip, t)
        sel = np.isin(self.dom_all, list(nodes)) & mask
        return pts[sel]

    def others(self, clip, t, nodes):
        """Visible triangles (A, B, C) of parts outside nodes: what can stand between the camera and a close-up."""
        W, pts, mask = self.pose(clip, t)
        tr = self.tris[(clip, round(float(t), 5))]
        keep = ~np.isin(self.dom_all[tr[:, 0]], list(nodes)) & mask[tr].all(1)
        a, b, c = pts[tr[keep, 0]], pts[tr[keep, 1]], pts[tr[keep, 2]]
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        keep2 = area > 1e-10
        return a[keep2], b[keep2], c[keep2]


def frame(points, view, fill=0.8, min_half=0.05, extra=None):
    """Camera and target that fit points (n, 3) in a square 35-degree view from direction view."""
    d = unit(view)
    pts = np.asarray(points, float)
    if extra is not None and len(extra):
        pts = np.concatenate([pts, extra])
    lo, hi = pts.min(0), pts.max(0)
    c = (lo + hi) / 2
    up = np.array([0.0, 1.0, 0.0])
    right = np.cross(up, d)
    if np.linalg.norm(right) < 1e-6:
        right = np.array([1.0, 0, 0])
    right = unit(right)
    upv = unit(np.cross(d, right))
    rel = pts - c
    half = max(np.abs(rel @ right).max(), np.abs(rel @ upv).max(), min_half)
    depth = max((rel @ d).max(), 0.0)
    dist = half / math.tan(FOV / 2) / fill + depth
    dist = max(dist, 0.17)
    return (c + d * dist).tolist(), c.tolist()


def rotate(vec, axis, deg):
    """Rodrigues rotation of vec about axis."""
    k = unit(axis)
    a = math.radians(deg)
    v = np.asarray(vec, float)
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def blocked(cam, tgt, blockers, rad):
    """Triangles of other parts (blockers: (A, B, C) arrays) crossing the sight line from the target to the camera,
    beyond its first tenth, tested on the centre ray and four rays offset by rad (Moller-Trumbore)."""
    if blockers is None or not len(blockers[0]):
        return 0
    A, B, C = blockers
    cam, tgt = np.asarray(cam, float), np.asarray(tgt, float)
    seg = cam - tgt
    L = float(np.linalg.norm(seg))
    d = seg / L
    side = unit(np.cross(d, [0.0, 1.0, 0.0])) if abs(d[1]) < 0.95 else np.array([1.0, 0, 0])
    up = np.cross(side, d)
    e1, e2 = B - A, C - A
    p = np.cross(d, e2)
    det = (e1 * p).sum(1)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1.0 / np.where(ok, det, 1), 0)
    q_cache = []
    hits = 0
    for off in (np.zeros(3), side * rad, -side * rad, up * rad, -up * rad):
        o = tgt + off
        s = o - A
        u = (s * p).sum(1) * inv
        q = np.cross(s, e1)
        v = (q * d).sum(1) * inv
        t = (q * e2).sum(1) * inv
        hit = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0.1 * L) & (t < 1.02 * L)
        hits += int(np.count_nonzero(hit))
        q_cache.append(hit)
    return hits


def clear_frame(points, view, blockers, rad, axis=(0, 1, 0), keep_if_blocked=False, **kw):
    """frame() from view, or from the nearest rotation of it about axis with a clear line of sight.
    Returns (camera, target, note)."""
    best = None
    for deg in (0, 35, -35, 70, -70, 110, -110, 180):
        d = rotate(view, axis, deg) if deg else np.asarray(view, float)
        cam, tgt = frame(points, d, **kw)
        n = blocked(cam, tgt, blockers, rad)
        if n == 0:
            return cam, tgt, ('' if deg == 0 else f' (turned {deg:+d} deg: view blocked)')
        if best is None or n < best[0]:
            best = (n, cam, tgt, deg)
    if keep_if_blocked:
        cam, tgt = frame(points, np.asarray(view, float), **kw)
        return cam, tgt, " (partly behind other parts)"
    return best[1], best[2], f" (turned {best[3]:+d} deg; still partly blocked)"


def clip_pick(clips, *names):
    for n in names:
        if n and n in clips:
            return n
    return None


def main():
    fam = sys.argv[1]
    inv = json.loads((AUDIT / 'inventory.json').read_text())[fam]
    binds = json.loads((AUDIT / 'bindings_resolved.json').read_text()).get(fam, {})
    over = OVERRIDES.get(fam, {})
    clips = inv['clips']
    plan = {'family': fam, 'viewer': inv['viewer'], 'tiers': []}
    for mi, mod in enumerate(inv['models']):
        tier_skin = next((s for s in binds if s and (mod['id'] == s or mod['id'].startswith(s + '_')
                                                     or f'· {s} ·' in mod['label'])), None)
        if tier_skin is None and binds:
            tier_skin = list(binds)[min(mi, len(binds) - 1)]
        b = binds.get(tier_skin) or {'clips': {}, 'impact_melee': None}
        bc = b['clips']
        standing = clip_pick(clips, bc.get('standing'), 'Standing', 'Idle', 'Fly')
        walking = clip_pick(clips, bc.get('walking'), 'Walking', 'Walk2', 'Fly')
        attack = clip_pick(clips, bc.get('attack_melee'), 'Attack', 'AttackMelee', 'Bite')
        if attack is None:
            attack = next((c for c in clips if c.lower().startswith('attack')), None)
        hit = clip_pick(clips, bc.get('hit'), 'Hit')
        death = clip_pick(clips, bc.get('dying'), 'Death')
        dead = clip_pick(clips, bc.get('dead'), 'Dead')
        impact = b.get('impact_melee')
        impact_note = 'contact (bindings impact)'
        if attack and (impact is None or attack != bc.get('attack_melee') or impact > clips[attack]):
            impact, impact_note = round(clips[attack] * 0.5, 4), 'mid (no bindings impact for this clip)'
        P = Posed(REPO / inv['viewer'] / mod['url'])
        names = P.names
        jset = set(P.joints) | set(range(len(names)))
        # regions
        heads = [k for k in P.find(HEAD) if not re.search(r'_h$|socket', names[k], re.I)]
        heads = P.top(heads)
        if 'head' in over:
            heads = [names.index(n) for n in over['head'] if n in names]
        head_nodes = P.tree(heads) if over.get('head_tree', True) else set(heads)
        props = [k for k in P.find(PROP)]
        prop_nodes = {k: P.tree([k]) for k in props}
        all_prop = set().union(*prop_nodes.values()) if prop_nodes else set()
        hands = P.top([k for k in P.find(HAND) if not re.search(r'sleeve|socket|_h$', names[k], re.I)])
        forearms = P.top(P.find(FOREARM))
        feet = P.top(P.find(FOOT))
        s0 = P.pose(standing, 0.0)[1][P.pose(standing, 0.0)[2]]
        height = float(s0[:, 1].max() - min(0.0, s0[:, 1].min()))
        scale = max(height / 1.8, 0.25)
        shots = []
        tier = {'id': mod['id'], 'skin': tier_skin, 'label': mod['label'], 'clips': {
            'standing': standing, 'walking': walking, 'attack': attack, 'impact': impact, 'impact_note': impact_note,
            'hit': hit, 'death': death, 'dead': dead}, 'scale': round(scale, 3), 'shots': shots, 'notes': [],
            'regions': {'head': [names[k] for k in heads], 'hands': [names[k] for k in hands],
                        'forearms': [names[k] for k in forearms], 'feet': [names[k] for k in feet],
                        'props': [names[k] for k in props]}}

        def add(topic, name, clip, t, view_name, cam_tgt, label):
            cam, tgt = cam_tgt[:2]
            if len(cam_tgt) > 2:
                label += cam_tgt[2]
            shots.append({'topic': topic, 'name': name, 'clip': clip, 't': round(float(t), 4), 'view': view_name,
                          'camera': [round(x, 4) for x in cam], 'target': [round(x, 4) for x in tgt],
                          'label': label})

        def tlabel(clip, t):
            return f'{clip} {t:.3f}s'

        # 1. head
        hp = P.region(standing, 0.0, head_nodes) if head_nodes else np.zeros((0, 3))
        if len(hp) < 20:
            tier['notes'].append('no head joints: head framed from the top 22% of the standing body')
            top = s0[s0[:, 1] > s0[:, 1].max() - 0.22 * height]
            hp = top
        pad = over.get('head_pad', 1.0)
        hblock = P.others(standing, 0.0, head_nodes) if len(head_nodes) else None
        for v in ('front', 'quarter', 'right', 'back'):
            add('head', f'head_{v}', standing, 0.0, v,
                clear_frame(hp, VIEWS[v], hblock, 0.04 * scale, fill=0.78 / pad, min_half=0.06 * scale),
                f'{tlabel(standing, 0)} {v}')
        # 2. hands and forearms
        arm_nodes = (P.tree(forearms) | P.tree(hands)) - all_prop
        ap = P.region(standing, 0.0, arm_nodes) if arm_nodes else np.zeros((0, 3))
        if len(ap) >= 20:
            for v in ('front', 'left', 'right', 'back'):
                add('hands', f'arms_{v}', standing, 0.0, v, frame(ap, VIEWS[v], fill=0.85), f'{tlabel(standing, 0)} '
                    f'{v} (both forearms)')
        else:
            tier['notes'].append('no forearm/hand joints: no arm close-ups')
        for h in hands:
            hn = P.tree([h]) - all_prop
            pts = P.region(standing, 0.0, hn)
            if len(pts) < 10:
                continue
            side = 'L' if re.search(r'(^|[ _])l[ _]|^left|_l$', names[h], re.I) else 'R'
            outer = (1, 0.15, 0) if side == 'L' else (-1, 0.15, 0)
            blk = P.others(standing, 0.0, hn | all_prop)
            for vn, vd in (('front', (0, 0.15, 1)), ('outer', outer), ('back', (0, 0.15, -1)), ('top', (0, 1, 0.35))):
                add('hands', f'hand{side}_{vn}', standing, 0.0, vn,
                    clear_frame(pts, vd, blk, 0.035 * scale, fill=0.55, min_half=0.05 * scale),
                    f'{tlabel(standing, 0)} {side} hand {vn}')
        # grips: every prop with visible geometry, with every hand near it
        moments = [('stand', standing, 0.0), ('walk', walking, clips[walking] * 0.5 if walking else None),
                   ('contact', attack, impact), ('hit', hit, clips[hit] * 0.5 if hit else None)]
        moments = [m for m in moments if m[1] and m[2] is not None]
        for k in props:
            pn = prop_nodes[k]
            seen = False
            for mname, clip, t in moments:
                pp = P.region(clip, t, pn)
                if len(pp) < 20:
                    continue
                seen = True
                W = P.pose(clip, t)[0]
                for h in hands:
                    hpts = P.region(clip, t, P.tree([h]) - all_prop)
                    if len(hpts) < 10:
                        continue
                    hc = hpts.mean(0)
                    dmin = np.min(np.linalg.norm(pp[:, None, :] - hpts[None, ::max(1, len(hpts) // 60), :],
                                                 axis=2)) if len(hpts) else 9
                    if dmin > 0.12 * scale:
                        continue
                    side = 'L' if re.search(r'(^|[ _])l[ _]|^left|_l$', names[h], re.I) else 'R'
                    fore = W[P.parent[h]][:3, 3]
                    u = unit(hc - fore)
                    near = pp[np.linalg.norm(pp - hc, axis=1) < 0.14 * scale]
                    src = near if len(near) >= 8 else pp
                    cen = src - src.mean(0)
                    ax = np.linalg.svd(cen, full_matrices=False)[2][0]
                    v = ax - (ax @ u) * u
                    if np.linalg.norm(v) < 0.2:
                        v = np.array([0.0, 1.0, 0.0]) - u[1] * u
                    v = unit(v)
                    if v[1] < 0:
                        v = -v
                    w = unit(np.cross(u, v))
                    fr = np.concatenate([hpts, near]) if len(near) else hpts
                    blk = P.others(clip, t, P.tree([h]) | all_prop)
                    for vn, vd in (('sideA', w + 0.15 * v), ('sideB', -w + 0.15 * v), ('distal', u + 0.35 * v),
                                   ('axial', v + 0.45 * u)):
                        add('grip', f'grip_{names[k]}_{side}_{mname}_{vn}', clip, t, vn,
                            clear_frame(fr, vd, blk, 0.035 * scale, axis=v, fill=0.7, min_half=0.07 * scale),
                            f'{tlabel(clip, t)} {mname} {names[k]} in {side} hand {vn}')
            if not seen:
                tier['notes'].append(f'prop joint {names[k]} has no visible geometry at the grip moments')
        # 3. feet and floor
        fn = P.tree(feet) - all_prop
        for mname, clip, t in (('stand', standing, 0.0), ('walk', walking, clips[walking] * 0.5 if walking else None)):
            if t is None:
                continue
            fp = P.region(clip, t, fn) if fn else np.zeros((0, 3))
            if len(fp) < 20:
                _, pts, mask = P.pose(clip, t)
                pts = pts[mask]
                fp = pts[pts[:, 1] < pts[:, 1].min() + 0.18 * height]
                if mname == 'stand':
                    tier['notes'].append('no foot joints: feet framed from the lowest 18% of the body')
            floor = fp.copy()
            floor[:, 1] = 0.0
            for v in ('front', 'right'):
                vd = np.array(VIEWS[v], float) + np.array([0.0, 0.12, 0.0])  # a little above: the floor grid shows
                add('feet', f'feet_{mname}_{v}', clip, t, v, frame(fp, vd, fill=0.85, extra=floor),
                    f'{tlabel(clip, t)} {v} feet+floor')
        # 4. body
        for v in ('front', 'quarter', 'back', 'right'):
            add('body', f'body_{v}', standing, 0.0, v, frame(s0, VIEWS[v], fill=0.92), f'{tlabel(standing, 0)} {v}')
        # 5. attack strip: 8 even times, fixed camera per view
        if attack:
            dur = clips[attack]
            ts = [dur * i / 7 for i in range(8)]
            allp = np.concatenate([P.pose(attack, t)[1][P.pose(attack, t)[2]] for t in ts])
            for v in ('quarter', 'right'):
                ct = frame(allp, VIEWS[v], fill=0.95)
                for i, t in enumerate(ts):
                    add('attack_strip', f'attack_{v}_{i}', attack, t, v, ct, f'{tlabel(attack, t)} {v} [{i + 1}/8]')
        # 6. motion misc: death last frame, dead, walking strip, appendages
        for clip, t, tag in ((death, clips[death] if death else None, 'death_end'), (dead, 0.0, 'dead')):
            if clip is None or t is None:
                continue
            _, pts, mask = P.pose(clip, t)
            for v in ('quarter', 'right'):
                add('motion_misc', f'{tag}_{v}', clip, t, v, frame(pts[mask], VIEWS[v], fill=0.9),
                    f'{tlabel(clip, t)} {v} ({tag.replace("_", " ")})')
        if walking:
            dur = clips[walking]
            ts = [dur * i / 4 for i in range(4)]
            allp = np.concatenate([P.pose(walking, t)[1][P.pose(walking, t)[2]] for t in ts])
            ct = frame(allp, VIEWS['right'], fill=0.95)
            for i, t in enumerate(ts):
                add('motion_misc', f'walk_right_{i}', walking, t, 'right', ct, f'{tlabel(walking, t)} right [{i + 1}/4]')
        for gname, rx in APPENDAGES:
            roots = P.top([k for k in P.find(rx) if k not in all_prop])
            gn = P.tree(roots) - all_prop - head_nodes if gname != 'cloth' else P.tree(roots) - all_prop
            if not roots or len(P.region(standing, 0.0, gn)) < 50:
                continue
            for mname, clip, t in (('stand', standing, 0.0), ('contact', attack, impact)):
                if clip is None:
                    continue
                gp = P.region(clip, t, gn)
                if len(gp) < 30:
                    continue
                blk = P.others(clip, t, gn)
                for v in ('rear', 'right'):
                    add('motion_misc', f'{gname}_{mname}_{v}', clip, t, v,
                        clear_frame(gp, VIEWS[v], blk, 0.05 * scale, keep_if_blocked=True, fill=0.85),
                        f'{tlabel(clip, t)} {mname} {v} {gname}')
        plan['tiers'].append(tier)
        print(fam, mod['id'], tier_skin, len(shots), 'shots;', tier['regions'], tier['notes'])
    out = AUDIT / fam
    out.mkdir(parents=True, exist_ok=True)
    (out / 'plan.json').write_text(json.dumps(plan, indent=1) + '\n')


if __name__ == '__main__':
    main()
