#!/usr/bin/env python3
"""LOCAL COPY of claude_shared/gait_calm.py for mm6_sor1, mm6_dru1, mm6_cle. Added: --set Clip.cloth=<sigma in keys> smooths the push of the legs on the cloth over the loop (0 = as shared), Clip.cape the same only for cloth that hangs from the trunk, Clip.follow=1 gives hanging cloth above the hips only the share of the hips' shift with which it followed its bone before;
--set Clip.tip=<mm> --held <staff.glb>:<joint> keeps the lowest point of the held thing at least that high: shoulder and elbow lift the hand on a smooth curve, hand and fingers keep their turn in space.

gait_calm.py <in.glb> <out.glb> [--clip NAME ...] [--aim .7] [--set clip.name=value ...] : takes sway and head bobbing out of the walks and runs of a finished GLB. numpy and scipy only, no Blender.

Without --clip it repairs the clips that gait_gate.py marks. Of those it writes only the channels that move: trunk, neck, head, legs, and the cloth or knee helpers that hang on them.
Meshes, skins, materials, textures, other clips and every other channel stay byte for byte. Hands, fingers, weapon and hair joints keep their channels.

  pelvis  side travel about the cycle mean scaled. Height: the smooth curve nearest to the old one that keeps the head's rise (up) and fast bounce (quick) in their goals
          and never asks a leg to be longer than it is
  trunk   each bone above the hips keeps only a share of its sideways swing (lean): a trunk that leans forward and turns carries the head from side to side;
          of its forward and back swing (pump) only where the head goes up and down too much, before the hips are touched: that costs no knee bend
  neck, head  nod and tilt about their mean scaled; the turn stays
  arms    the upper arm keeps its direction in space and only its shoulder moves, so the swing and the path of a held weapon stay. --set Run.arms=.5 lets it follow half of the chest's correction
          (where the straighter trunk comes into the arm), 1 = the arms ride on the chest (something held in two hands)
  legs    solved again from the moved hip to the unmoved ankle; feet and toes keep their world pose. The knee bends forward about its own hinge (measured in the clips), also where the old stance locked it backwards
  cloth   bones below the hips move with the leg next to them (a smooth field from hip over knee to ankle), knee helpers with their share of thigh and shin
The gains are found by themselves: a value above .8 of its limit is brought to --aim of the limit (up and quick only where they break it, so that hips, legs and cloth stay as they are if only the trunk sways; up: .75 walking, .78 running, eased to .88 where a standing knee would bend past 20 degrees or the hips sink by more than 15 mm over a standing foot). --set Jog.lean=.5 fixes a share (side, lean, pump, nod, tilt; 1 = unchanged), --set Walk.up=3.2 a goal in % (up, quick).
A knee never goes straighter than 7 degrees (one that touches full stretch bounces off it). Where a leg is still too short it is printed as "short" and moves the ankle."""
import argparse, json, re, struct, sys
from pathlib import Path
import numpy as np
try:
    from scipy.optimize import brentq, linprog, lsq_linear
    from scipy.spatial.transform import Rotation as Ro
except ImportError: pass                                   # gait_check.py runs in Blender without scipy and takes only Rig from here
sys.path.insert(0, str(next(q for q in Path(__file__).resolve().parents if (q / 'claude_shared').is_dir()) / 'claude_shared'))
from gait_gate import LIMIT, joints, load
GAIT = lambda s: re.search(r'walk|run|jog|sprint|stride|gait', s, re.I) and not re.search(r'attack|death|cast|hit|turn', s, re.I)
ARM = re.compile(r'arm|hand|clav|shoulder|collarbone', re.I)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def orth(M): u, _, w = np.linalg.svd(M); return u @ w
def mul(M, v): return np.einsum('nij,nj->ni', M, v)
class Rig:
    """Nodes, order and roles, found as gait_gate.py finds them."""
    def __init__(s, d):
        s.d, s.N = d, d['nodes']; s.par = {c: i for i, n in enumerate(s.N) for c in n.get('children', [])}; s.J = {j for k in d['skins'] for j in k['joints']}; jt = joints(d); s.head = jt[0]; s.pelvis = jt[1]; s.foot, s.thigh = jt[2:4], jt[4:6]
        assert None not in (s.head, *s.foot, *s.thigh), 'head, feet or thighs not found'
        s.order = []; todo = [i for i in range(len(s.N)) if i not in s.par]
        while todo: i = todo.pop(0); s.order.append(i); todo += s.N[i].get('children', [])
        hd = s.up(s.head); s.base = next(i for i in s.up(s.thigh[0]) if i in s.up(s.thigh[1])); assert s.base in hd, 'the legs do not hang on the trunk'
        s.root = [i for i in s.up(s.base) if i in s.J][-1]; s.trunk = hd[:hd.index(s.base)][::-1]                       # trunk: above the hips up to the head
        s.calf = [s.par[f] for f in s.foot]; s.leg = [set(s.below(t)) for t in s.thigh]
        arms = {j for i in s.J if ARM.search(s.name(i)) and i not in s.leg[0] | s.leg[1] for j in s.below(next(a for a in s.up(i)[::-1] if a not in s.up(s.base) and a not in s.trunk))}
        heads = set(s.below(s.head)); s.cloth = [i for i in s.order if i in s.J and i not in arms and i not in heads and i not in s.trunk and i not in s.up(s.base) and i not in s.leg[0] | s.leg[1]]; s.arms = arms; s.heads = heads
        s.shoulder, s.fore = [], []                                                                                     # upper arms and forearms: from the hand up to the trunk
        for w in sorted({next(a for a in s.up(i)[::-1] if a in arms) for i in arms}):
            deep = max(s.below(w), key=lambda i: len(s.up(i)) if i in s.J and re.search(r'hand|wrist|finger|index|middle', s.name(i), re.I) else 0); way = [k for k in s.up(deep)[::-1] if k in arms and k in s.J]
            if len(way) < 3: continue
            k = 1 if re.search(r'clav|collar|shoulder', s.name(way[0]), re.I) else 0; s.shoulder.append(way[k]); s.fore.append(way[k + 1])
    def name(s, i): return s.N[i].get('name', str(i))
    def up(s, i): return [i] + (s.up(s.par[i]) if i in s.par else [])
    def below(s, i): return [i] + [k for c in s.N[i].get('children', []) for k in s.below(c)]
def tracks(rig, acc, clip):
    """Local T, R (matrix), S per node at the clip's keys, and which channel each comes from."""
    t = None; T, Q, S, ch = {}, {}, {}, {}
    for c in clip['channels']:
        s = clip['samplers'][c['sampler']]; x = acc(s['input'])[:, 0]; assert s.get('interpolation', 'LINEAR') == 'LINEAR'; assert t is None or (len(x) == len(t) and np.allclose(x, t, atol=1e-5)), 'channels with different key times'
        t = x; ch[c['target']['node'], c['target']['path']] = c['sampler']; {'translation': T, 'rotation': Q, 'scale': S}[c['target']['path']][c['target']['node']] = acc(s['output'])
    n = len(t); L = {}
    for i, k in enumerate(rig.N):
        g = lambda D, key, rest: D[i] if i in D else np.repeat(np.array(k.get(key, rest), float)[None], n, 0)
        assert 'matrix' not in k or i not in rig.J
        if 'matrix' in k: m = np.array(k['matrix'], float).reshape(4, 4).T; L[i] = [np.repeat(m[None, :3, 3], n, 0), np.repeat(m[None, :3, :3], n, 0), np.ones((n, 3))]
        else: q = g(Q, 'rotation', [0, 0, 0, 1]); L[i] = [g(T, 'translation', [0, 0, 0]), Ro.from_quat(q).as_matrix(), g(S, 'scale', [1, 1, 1])]
    return t, L, ch
def world(rig, L):
    """World matrices with the scale (A) and world rotations without it (R), positions p."""
    A, R, p = {}, {}, {}
    for i in rig.order:
        T, r, S = L[i]; m = r * S[:, None, :]
        if i in rig.par: q = rig.par[i]; A[i] = A[q] @ m; p[i] = mul(A[q], T) + p[q]
        else: A[i], p[i] = m, T
        R[i] = orth(A[i])
    return A, R, p
def even(rig, x):
    """Loop x at its keys, read at as many evenly spaced times (some clips end on a shorter step), without the doubled last one."""
    return np.interp(np.linspace(0, rig.t[-1], len(x))[:-1], rig.t, x)
def scaled(x, g):
    """Loop x (last = first): its swing about the mean times g."""
    return x[:-1].mean() + (x - x[:-1].mean()) * g
def steady(R, nod, tilt):
    M = Ro.from_matrix(R[:-1]).mean(); v = (Ro.from_matrix(R) * M.inv()).as_rotvec(); return (Ro.from_rotvec(v * [nod, 1, tilt]) * M).as_matrix()
def upright(R, d, g, gz=1.):
    """Least turn that leaves the bone direction d a share g of its sideways swing and gz of its forward swing."""
    e = d.copy(); e[:, 0] = scaled(d[:, 0], g)
    if gz == 1: e[:, 1:] *= np.sqrt((1 - e[:, 0] ** 2) / (1 - d[:, 0] ** 2))[:, None]
    else: e[:, 2] = scaled(d[:, 2], gz); e[:, 1] = np.sign(d[:, 1]) * np.sqrt(np.maximum(1 - e[:, 0] ** 2 - e[:, 2] ** 2, 0))
    a = np.cross(d, e); s = np.linalg.norm(a, axis=1, keepdims=True); return Ro.from_rotvec(a / np.maximum(s, 1e-12) * np.arcsin(np.clip(s, 0, 1))).as_matrix() @ R
def body(rig, R, p, g, rise=0):
    """Moved hips and trunk: shift of the hips (n, 3), new world rotation and place of the trunk joints."""
    b = rig.base; u = np.zeros_like(p[b])
    if g['side'] != 1: u[:, 0] = scaled(p[b][:, 0], g['side']) - p[b][:, 0]
    u[:, 1] = rise; R1, p1 = {b: R[b]}, {b: p[b] + u}; q = b
    for k, i in enumerate(rig.trunk):
        r = R[i]; p1[i] = p1[q] + mul(R1[q], mul(R[q].transpose(0, 2, 1), p[i] - p[q]))
        if i == rig.head: r = steady(r, g['nod'], g['tilt']) if (g['nod'], g['tilt']) != (1, 1) else r
        else:
            if k == len(rig.trunk) - 2 and (g['nod'], g['tilt']) != (1, 1): r = steady(r, (1 + g['nod']) / 2, (1 + g['tilt']) / 2)                 # the neck takes half, else the head hinges on it
            far = next((j for j in rig.trunk[k + 1:] if np.linalg.norm(p[j] - p[i], axis=1).min() > .02), rig.head)      # a joint that sits on this one gives no direction
            if g['lean'] != 1 or g['pump'] != 1: r = upright(r, unit(mul(r, mul(R[i].transpose(0, 2, 1), p[far] - p[i]))), g['lean'], g['pump'])
        R1[i] = r; q = i
    return u, R1, p1
def measure(rig, R1, p1, pel):
    h = p1[rig.head]; H = h[:, 1].mean() / 100; A = np.einsum('nij,kj->nik', R1[rig.head], R1[rig.head][0]); ang = lambda y, x: np.ptp(np.degrees(np.unwrap(np.arctan2(y, x)))); w = h - pel; y = even(rig, h[:, 1]) / H; a = np.abs(np.fft.rfft(y - y.mean())) * 2 / len(y)
    return dict(up=np.ptp(h[:, 1]) / H, side=np.ptp(h[:, 0]) / H, pelvis=np.ptp(pel[:, 0]) / H, nod=ang(A[:, 2, 1], A[:, 2, 2]), tilt=ang(A[:, 1, 0], A[:, 1, 1]), lean=np.ptp(np.degrees(np.arctan2(w[:, 0], w[:, 1]))), quick=np.sqrt((a[3:9] ** 2).sum()))
def solve(rig, R, p, lim, aim, fixed):
    """Gains that bring every value above .8 of its limit to aim x limit."""
    hip = p[rig.pelvis] if rig.pelvis is not None else (p[rig.thigh[0]] + p[rig.thigh[1]]) / 2; g = dict(side=1., lean=1., pump=1., nod=1., tilt=1.); g.update({k: v for k, v in fixed.items() if k in g})
    def val(**k): u, R1, p1 = body(rig, R, p, {**g, **k}); return measure(rig, R1, p1, hip + u)
    v0 = val(**dict.fromkeys(g, 1.)); goal = {k: fixed[k] if k in ('up', 'quick') and k in fixed else (max(aim, .75 if lim['up'] < 5 else .78) if k == 'up' else aim) * lim[k] if v0[k] > (lim[k] + .05 if k in ('up', 'quick', 'pelvis') else .8 * lim[k]) else None for k in lim}
    if goal['quick'] is not None and 'quick' not in fixed and v0['quick'] < 1.5 * lim['quick']: goal['quick'] = .85 * lim['quick']      # slightly over: a light hand
    for turn in range(6):
        if turn == 2 and goal['up'] is None and val()['up'] > max(v0['up'], .88 * lim['up']): goal['up'] = max(v0['up'], .88 * lim['up'])              # it passed, but the straighter trunk adds to it
        for gain, keys in (('side', ('pelvis',)), ('lean', ('lean', 'side')), ('side', ('side',)), ('pump', ('up',)), ('nod', ('nod',)), ('tilt', ('tilt',))):
            if gain in fixed: continue
            for k in keys:
                if goal[k] is None or val()[k] <= goal[k] * 1.01: continue
                lo = .4 if gain == 'pump' else .15; f = lambda x: val(**{gain: x})[k] - goal[k]; g[gain] = (lo if f(lo) < f(g[gain]) else g[gain]) if f(lo) >= 0 or f(g[gain]) <= 0 else brentq(f, lo, g[gain], xtol=1e-3)
    return g, v0, goal, val
def height(rig, R, p, g, goal, v0, lim, reach):
    """Rise of the hips per key: harmonics 0 to 4 (both steps alike, one clear rise per step) on top of the old curve (or of its slow part where the bounce is too quick), as near to the old curve as the goals and the legs allow."""
    u, R1, p1 = body(rig, R, p, g); b = p[rig.base][:-1, 1]; n = len(b); H = p[rig.head][:, 1].mean() / 100; room = np.full(n, 9.)
    for th, ca, fo in zip(rig.thigh, rig.calf, rig.foot):
        v = (p[fo] - p[th] - u)[:-1]; l = reach * (np.linalg.norm(p[ca] - p[th], axis=1) + np.linalg.norm(p[fo] - p[ca], axis=1))[:-1]; room = np.minimum(room, np.sqrt(np.maximum(l * l - v[:, 0] ** 2 - v[:, 2] ** 2, 0)) + v[:, 1])
    if g['side'] == 1 and all(goal[k] is None or measure(rig, R1, p1, p1[rig.base])[k] <= goal[k] * 1.01 for k in ('up', 'quick')): return 0
    f = np.fft.rfft(even(rig, p[rig.base][:, 1])); fast = np.zeros(n); w = 2 * np.pi * (rig.t[:-1] - rig.t[0]) / rig.t[-1]
    if goal['quick'] is not None: fast = -sum((f[k] * np.exp(1j * k * w)).real * 2 / n for k in range(5, min(len(f), 13)))
    hd = p1[rig.head][:-1, 1] + fast; B = np.stack([np.ones(n)] + [h(k * w) for k in range(1, 5) for h in (np.cos, np.sin)], 1); m = B.shape[1]
    q = goal['quick'] if goal['quick'] is not None else max(v0['quick'], .7 * lim['quick']); up = goal['up'] if goal['up'] is not None else max(v0['up'], .6 * lim['up']); c0 = np.linalg.lstsq(B, hd, rcond=None)[0]; h1 = min(max(np.hypot(*c0[1:3]), 1e-9), .0035 * 100 * H); box = [(None, None)] + [(-h1 - c0[i], h1 - c0[i]) for i in (1, 2)] + [(None, None)] * 2 + [(-q * H / 2 - c0[i], q * H / 2 - c0[i]) for i in range(5, m)]
    # unknowns: m harmonics | deviation per key | worst deviation | bottom of the head | missing leg per key
    I, O, o1 = np.eye(n), np.zeros((n, n)), np.ones((n, 1)); z = 0 * o1; rows = [(np.hstack([B, -I, z, z, O]), -fast), (np.hstack([-B, -I, z, z, O]), fast), (np.hstack([np.zeros((n, m)), I, -o1, z, O]), z[:, 0]), (np.hstack([-B, O, z, o1, O]), hd), (np.hstack([B, O, z, -o1, O]), up * H - hd), (np.hstack([B, O, z, z, -I]), room - fast)]
    e = c0[3:5] / max(np.hypot(*c0[3:5]), 1e-9); keep = min(.4 * min(up, v0['up']) * H, max(np.hypot(*c0[3:5]), .008 * 100 * H)); row = np.zeros(rows[0][0].shape[1]); row[3:5] = -e; rows.append((row[None], np.array([e @ c0[3:5] - keep])))      # one rise per step stays: a head that no longer rises floats
    r = linprog(np.r_[np.zeros(m), np.ones(n), n / 2, 0, np.full(n, 200.)], np.vstack([a for a, _ in rows]), np.concatenate([a for _, a in rows]), bounds=box + [(0, None)] * n + [(0, None), (None, None)] + [(0, None)] * n); assert r.success, r.message
    y = B @ r.x[:m] + fast; return np.r_[y, y[:1]]
def hinges(rig, acc, d):
    """Axis of each knee in its thigh's frame, from every pose of the gaits that bends it well: about it the shin swings back."""
    out = []; P = [world(rig, tracks(rig, acc, c)[1])[1:] for c in d['animations'] if GAIT(c['name'])]
    for th, ca, fo in zip(rig.thigh, rig.calf, rig.foot):
        n = []
        for R, p in P: a, b = unit(p[ca] - p[th]), unit(p[fo] - p[ca]); x = np.cross(a, b); k = np.linalg.norm(x, axis=1) > .5; n.append(mul(R[th].transpose(0, 2, 1), unit(x))[k])
        out.append(unit(np.concatenate(n).mean(0)))
    return out
def legs(rig, R, p, u, reach):
    """Two bones from the moved hip to the old ankle. Rigid moves of thigh and shin as (turn, old joint, new joint), new ankle, missing length."""
    out = []
    for th, ca, fo, ax in zip(rig.thigh, rig.calf, rig.foot, rig.hinge):
        H, K, F = p[th], p[ca], p[fo]; a, b = np.linalg.norm(K - H, axis=1), np.linalg.norm(F - K, axis=1); v0, v1 = unit(F - H), F - H - u; l = np.linalg.norm(v1, axis=1); m = np.minimum(l, (a + b) * reach); v1 = v1 / l[:, None]
        n = R[th] @ ax; x = np.cross(unit(K - H), unit(F - K)); w = np.clip(((x * n).sum(1) - .15) / .35, 0, 1)[:, None]; w = w * w * (3 - 2 * w); n = unit(unit(x) * w + n * (1 - w)); old = np.degrees(np.arctan2((x * n).sum(1), (unit(K - H) * unit(F - K)).sum(1)))      # its own plane where it is bent, the hinge where it is nearly straight
        n0 = unit(n - v0 * (n * v0).sum(1)[:, None]); c = np.cross(v0, v1); s = np.linalg.norm(c, axis=1, keepdims=True); n1 = Ro.from_rotvec(c / np.maximum(s, 1e-12) * np.arcsin(np.clip(s, 0, 1))).apply(n0); o = np.cross(n1, v1) * -1
        x = (a * a - b * b + m * m) / (2 * m); H1 = H + u; K1 = H1 + v1 * x[:, None] + o * np.sqrt(np.maximum(a * a - x * x, 0))[:, None]; F1 = H1 + v1 * m[:, None]
        fr = lambda d, n: (lambda d, n: np.stack([d, n, np.cross(d, n)], -1))(unit(d), unit(n - unit(d) * (n * unit(d)).sum(1)[:, None])); out.append(dict(T=(fr(K1 - H1, n1) @ fr(K - H, n).transpose(0, 2, 1), H, H1), C=(fr(F1 - K1, n1) @ fr(F - K, n).transpose(0, 2, 1), K, K1), F1=F1, short=l - m, K1=K1, old=old, bend=np.degrees(np.arctan2((np.cross(unit(K1 - H1), unit(F1 - K1)) * n1).sum(1), (unit(K1 - H1) * unit(F1 - K1)).sum(1)))))
    return out
def share(R, i, a, b):
    """How much of the way from joint a to joint b helper i has turned (0..1), and how badly that describes it in degrees."""
    m = lambda j: Ro.from_matrix(R[j]) * Ro.from_matrix(R[j][0]).inv(); A, B, X = m(a), m(b), m(i); r = (B * A.inv()).as_rotvec(); best = min((np.degrees((X * (Ro.from_rotvec(r * w) * A).inv()).magnitude()).max(), w) for w in np.linspace(0, 1, 41)); return best[1], best[0]
def field(q, u, x):
    """Shift of the points x (n, 3) after the shifts u of the leg points q (n, k, 3): the nearest count most."""
    w = 1 / (((x[:, None] - q) ** 2).sum(-1) + .03 ** 2) ** 2; r = np.einsum('nk,nki->ni', w, u) / w.sum(1)[:, None]; h = q.shape[1] // 2
    for k in (slice(0, h), slice(h, None)):                # a leg that comes closer pushes the cloth its whole way
        s = w[:, k] / w[:, k].sum(1)[:, None]; c, v = np.einsum('nk,nki->ni', s, q[:, k]), np.einsum('nk,nki->ni', s, u[:, k]); n = unit((x - c) * [1, 0, 1]); r = r + n * np.maximum((v * n).sum(1) - (r * n).sum(1), 0)[:, None]
    return r
def follow(x, a, u):
    """Hanging cloth above the hips: of the shift u only the share, and as late, as its height x followed the height of the joint a it hangs from before."""
    w = lambda y: y[:-1] - y[:-1].mean(); X, Y = w(x[:, 1]), w(a[:, 1]); best = min((np.sum((X - c * np.roll(Y, k)) ** 2), c, k) for k in range(6) for c in [float(np.clip(X @ np.roll(Y, k) / (Y @ Y), 0, 1))]); v = u[:-1].copy(); v[:, 1] = u[:-1, 1].mean() + best[1] * np.roll(u[:-1, 1] - u[:-1, 1].mean(), best[2]); return np.r_[v, v[:1]]
def loop_smooth(x, sigma):
    if not sigma: return x
    n = len(x) - 1; k = np.minimum(np.arange(n), n - np.arange(n)); w = np.exp(-.5 * (k / sigma) ** 2); y = np.fft.irfft(np.fft.rfft(x[:-1], axis=0) * np.fft.rfft(w / w.sum())[:, None], n, axis=0); return np.r_[y, y[:1]]
def lift(rig, L, A, R, p, held, low):
    """Raises the hand that holds `held` (points, joint) so that its lowest point stays above low (m). New world rotations and places of upper arm, forearm, hand and their helpers."""
    V, st = held; ha = next(i for i in rig.up(st) if rig.par[i] in rig.fore); fo = rig.par[ha]; ua = rig.par[fo]; assert ua in rig.shoulder
    y0 = (np.einsum('nj,vj->nv', A[st][:, 1], V) + p[st][:, 1:2]).min(1)[:-1]; h = p[ha][:-1, 1]; n = len(h); D2 = np.roll(np.eye(n), 1, 1) - 2 * np.eye(n) + np.roll(np.eye(n), -1, 1); a = 3.
    z = lsq_linear(np.vstack([a * D2, np.eye(n)]), np.r_[-a * D2 @ h, np.zeros(n)], (low - y0, np.full(n, np.inf))).x; z = np.r_[z, z[:1]]
    S, K, H = p[ua], p[fo], p[ha]; T = H + np.stack([0 * z, z, 0 * z], 1); u, v = np.linalg.norm(K - S, axis=1), np.linalg.norm(H - K, axis=1); m = np.linalg.norm(T - S, axis=1); m1 = np.minimum(m, .998 * (u + v)); assert (m - m1).max() < 1e-4, 'the arm is too short'
    f0, f1 = unit(H - S), unit(T - S); n0 = unit(np.cross(K - S, H - K)); c = np.cross(f0, f1); s = np.linalg.norm(c, axis=1, keepdims=True); n1 = Ro.from_rotvec(c / np.maximum(s, 1e-12) * np.arcsin(np.clip(s, 0, 1))).apply(n0); x = (u * u - v * v + m * m) / (2 * m); K1 = S + f1 * x[:, None] + np.cross(f1, n1) * np.sqrt(np.maximum(u * u - x * x, 0))[:, None]
    if ((K1 - S) * (K - S)).sum() < ((2 * (S + f1 * x[:, None]) - K1 - S) * (K - S)).sum(): K1 = 2 * (S + f1 * x[:, None]) - K1
    fr = lambda d, q: np.stack([unit(d), q, np.cross(unit(d), q)], -1); Du, Df = fr(K1 - S, n1) @ fr(K - S, n0).transpose(0, 2, 1), fr(T - K1, n1) @ fr(H - K, n0).transpose(0, 2, 1); I = np.repeat(np.eye(3)[None], len(z), 0)
    out = {ua: (Du @ R[ua], S), fo: (Df @ R[fo], K1), ha: (R[ha], T)}; cl = rig.par[ua]; ang = lambda M: np.degrees(Ro.from_matrix(M).magnitude()).max()
    for q, k, a_, b_, piv, new in ((cl, ua, I, Du, S, S), (ua, fo, Du, Df, S, S), (fo, ha, Df, I, K, K1)):         # helpers between two bones turn with their share and ride on the first
        for i in rig.N[q].get('children', []):
            if i == k or i not in rig.J or (np.ptp(L[i][0], 0).max() < 1e-4 and np.abs(L[i][1] - L[i][1][0]).max() < 1e-3): continue
            w, _ = share(R, i, q, k); g = Ro.from_rotvec(Ro.from_matrix(b_ @ a_.transpose(0, 2, 1)).as_rotvec() * w).as_matrix() @ a_; out[i] = (g @ R[i], new + mul(a_, p[i] - piv))
    print(f'          held: lowest point {y0.min() * 1000:.0f} > {(y0 + z[:-1]).min() * 1000:.0f} mm, hand lifted {z.min() * 1000:.0f} to {z.max() * 1000:.0f} mm, upper arm turned {ang(Du):.1f} deg, forearm {ang(Df):.1f} deg'); return out
def repair(rig, acc, clip, a, fixed):
    t, L, ch = tracks(rig, acc, clip); rig.t = t; A, R, p = world(rig, L); dt = np.diff(t); gap = max(np.abs(p[i][0] - p[i][-1]).max() for i in rig.J)
    assert np.ptp(dt[:-1]) < 2e-4 and t[0] == 0 and gap < 1e-3, f'{clip["name"]}: keys not even ({np.ptp(dt):.4f} s) or loop open ({gap * 1000:.1f} mm)'
    kind = 'walk' if re.search('walk', clip['name'], re.I) else 'run'; g, v0, goal, val = solve(rig, R, p, LIMIT[kind], a.aim, fixed)
    ext = max((np.linalg.norm(p[f] - p[h], axis=1) / (np.linalg.norm(p[c] - p[h], axis=1) + np.linalg.norm(p[f] - p[c], axis=1))).max() for h, c, f in zip(rig.thigh, rig.calf, rig.foot)); reach = min(max(ext, .995), .9981); lim = LIMIT[kind]
    flat = [(p[f][:, 1] < p[f][:, 1].min() + .025) & (p[q][:, 1] < p[q][:, 1].min() + .015) for f in rig.foot for q in [next((c for c in rig.N[f].get('children', []) if c in rig.J), f)]]      # keys that stand on a flat foot
    while True:                                            # a calmer bounce is not worth a crouch: ease bounce and jerk up to .88 of their limits while a standing knee bends past 20 degrees or the hips sink by more than 15 mm
        rise = height(rig, R, p, g, goal, v0, lim, reach); u, R1, p1 = body(rig, R, p, g, rise); lg = legs(rig, R, p, u, reach); more = [np.where((k['bend'] > 20) & (k['bend'] - np.abs(k['old']) > 5) & o, k['bend'], 0).max() for k, o in zip(lg, flat)]; crouch = max(more) > 20.5 or max(np.where(o, -u[:, 1], 0).max() for o in flat) > .0155
        ease = [k for k in ('up', 'quick') if goal[k] is not None and k not in fixed and goal[k] < .879 * lim[k]]
        if not crouch or not ease: break
        for k in ease: goal[k] = min(goal[k] + .02 * lim[k], .88 * lim[k])
    lack = max(k['short'].max() for k in lg); pel = u + (p[rig.pelvis] if rig.pelvis is not None else (p[rig.thigh[0]] + p[rig.thigh[1]]) / 2); v1 = measure(rig, R1, p1, pel)
    move = {}                                              # joint -> (new world rotation, new place); everything else keeps its local pose
    for i in rig.trunk: move[i] = (R1[i], p1[i])
    move[rig.root] = (R[rig.root], p[rig.root] + u); note = []
    for i in rig.shoulder:                                 # upper arm: old direction, new shoulder
        c = fixed.get('arms', 0)
        if c == 1: break
        q = rig.par[i]; way = [k for k in rig.up(i)[::-1] if k in rig.arms]; top = rig.par[way[0]]; D = Ro.from_matrix(R1[top] @ R[top].transpose(0, 2, 1)).as_rotvec(); move[i] = (Ro.from_rotvec(D * c).as_matrix() @ R[i], p1[top] + Ro.from_rotvec(D).apply(p[i] - p[top]))
        for k in [k for w in way for k in rig.N[w].get('children', []) if k in rig.J and k not in way]:
            if k in rig.fore or (np.ptp(L[k][0], 0).max() < 1e-4 and np.abs(L[k][1] - L[k][1][0]).max() < 1e-3): continue
            e, w = min(((share(R, k, *z)[::-1]), z) for z in ((way[0] if len(way) > 1 else top, i), (i, rig.fore[rig.shoulder.index(i)])))
            if w[0] != i: E = Ro.from_rotvec(D * (1 - e[1] * (1 - c))); move[k] = (E.as_matrix() @ R[k], move[i][1] + E.apply(p[k] - p[i])); note.append((e[0], rig.name(k), e[1]))
    still = np.abs(u).max() < 1e-6                         # hips stay: legs and cloth stay as they are
    for side in () if still else (0, 1):
        k = lg[side]; th, ca, fo = rig.thigh[side], rig.calf[side], rig.foot[side]; go = lambda D, i: (D[0] @ R[i], mul(D[0], p[i] - D[1]) + D[2]); move[th], move[ca] = go(k['T'], th), go(k['C'], ca); move[fo] = (R[fo], k['F1'])
        for i in rig.below(th):
            if i in (th, ca, fo) or i in rig.below(fo): continue
            loc = L[i]; q = rig.par[i]
            if q in (th, ca) and np.ptp(loc[0], 0).max() < 1e-4 and np.abs(loc[1] - loc[1][0]).max() < 1e-3: continue       # rides on its parent
            (w, e), pair = sorted(((share(R, i, *z), z) for z in ((rig.base, th), (th, ca))), key=lambda z: z[0][1])[0]
            I = np.repeat(np.eye(3)[None], len(t), 0); D = {rig.base: (I, p[rig.base], p[rig.base] + u), th: k['T'], ca: k['C']}; (ra, pa), (rb, pb) = go(D[pair[0]], i), go(D[pair[1]], i); m = Ro.from_matrix(rb @ ra.transpose(0, 2, 1)).as_rotvec(); move[i] = (Ro.from_rotvec(m * w).as_matrix() @ ra, pa * (1 - w) + pb * w); note.append((e, rig.name(i), w))
    s = np.linspace(0, 1, 11)[None, :, None]; seg = lambda a_, b_: a_[:, None] * (1 - s) + b_[:, None] * s; P = np.concatenate([seg(p[x], p[y]) for z in (0, 1) for x, y in ((rig.thigh[z], rig.calf[z]), (rig.calf[z], rig.foot[z]))], 1); U = np.concatenate([seg(*z) for k, h, c, f in zip(lg, rig.thigh, rig.calf, rig.foot) for z in ((u, k['K1'] - p[c]), (k['K1'] - p[c], k['F1'] - p[f]))], 1)
    for i in () if still else rig.cloth:
        if np.ptp(L[i][0], 0).max() < 1e-4 and np.abs(L[i][1] - L[i][1][0]).max() < 1e-3: continue                          # a pouch, a scabbard: rides on its parent
        move[i] = (R[i], p[i] + (loop_smooth(field(P, U, p[i]), fixed.get('cloth', 0) if next(k for k in rig.up(i) if k not in rig.cloth) in rig.up(rig.base) else fixed.get('cape', fixed.get('cloth', 0))) if p[i][:, 1].mean() < p[rig.base][:, 1].mean() + .05 else follow(p[i], p[next(k for k in rig.up(i) if k not in rig.cloth)], u) if fixed.get('follow') else u))
    NA, Np, new = {}, {}, {}
    for i in rig.order:
        T, r, S = L[i]; q = rig.par.get(i); PA, Pp = (NA[q], Np[q]) if q is not None else (np.repeat(np.eye(3)[None], len(t), 0), np.zeros((len(t), 3)))
        if i in move:
            iv = np.linalg.inv(PA); T1 = mul(iv, move[i][1] - Pp); r1 = orth(iv @ (move[i][0] @ (R[i].transpose(0, 2, 1) @ A[i])))
            if np.abs(T1 - T).max() < 1e-5: T1 = T
            if np.abs(r1 - r).max() < 1e-5: r1 = r
            if T1 is not T: new[i, 'translation'] = T1
            if r1 is not r: new[i, 'rotation'] = r1
            T, r = T1, r1
        m = r * S[:, None, :]; NA[i] = PA @ m; Np[i] = mul(PA, T) + Pp
    if 'tip' in fixed:
        NL = {i: [new.get((i, 'translation'), L[i][0]), new.get((i, 'rotation'), L[i][1]), L[i][2]] for i in rig.order}; NR = {i: orth(NA[i]) for i in rig.order}; up = lift(rig, NL, NA, NR, Np, a.thing, fixed['tip'] / 1000)
        for i in rig.order:
            T, r, S = NL[i]; q = rig.par.get(i); PA, Pp = (NA[q], Np[q]) if q is not None else (np.repeat(np.eye(3)[None], len(t), 0), np.zeros((len(t), 3)))
            if i in up:
                iv = np.linalg.inv(PA); T1 = mul(iv, up[i][1] - Pp); r1 = orth(iv @ (up[i][0] @ (NR[i].transpose(0, 2, 1) @ NA[i])))
                if np.abs(T1 - T).max() > 1e-5: new[i, 'translation'] = T = T1
                if np.abs(r1 - r).max() > 1e-5: new[i, 'rotation'] = r = r1
            NA[i] = PA @ (r * S[:, None, :]); Np[i] = mul(PA, T) + Pp
    foot = max(np.abs(Np[i] - p[i]).max() for f in rig.foot for i in rig.below(f)); turn = max(np.degrees(np.arccos(np.clip((np.einsum('nij,nij->n', orth(NA[f]), R[f]) - 1) / 2, -1, 1))).max() for f in rig.foot)
    print(f'{clip["name"]:9} gains ' + ' '.join(f'{k} {x:.2f}' for k, x in g.items()) + (' | hips, legs, cloth left alone' if still else f' | hips {u[:, 1].min() * 1000:.0f} to {u[:, 1].max() * 1000:.0f} mm in height, {np.ptp(u[:, 0]) * 1000:.0f} mm in side travel | legs short {lack * 1000:.1f} mm (stretch was {ext:.4f}) | over a standing foot {max(np.where(o, -u[:, 1], 0).max() for o in flat) * 1000:.0f} mm down | foot joints moved {foot * 1000:.2f} mm {turn:.2f} deg | standing knee {max(k["old"][o].max() for k, o in zip(lg, flat)):.0f} > {max(k["bend"][o].max() for k, o in zip(lg, flat)):.0f} deg, all {min(k["old"].min() for k in lg):.0f}-{max(k["old"].max() for k in lg):.0f} deg, was; {min(k["bend"].min() for k in lg):.0f}-{max(k["bend"].max() for k in lg):.0f} now') + f' | {len(new)} channels')
    print('          aimed for ' + ' '.join(f'{k} {v0[k]:.1f}>{v1[k]:.1f}' for k in v0) + (f' | helpers {len(note)}, worst fit {max(note)[0]:.1f} deg {max(note)[1]} (share {max(note)[2]:.2f})' if note else ''))
    return {(ch[k], k[1]): (v if k[1] == 'translation' else quats(v, acc(clip['samplers'][ch[k]]['output']))) for k, v in new.items()}
def points(x, rig):
    f, j = x.rsplit(':', 1); d, acc = load(f); assert all(k not in n for n in d['nodes'] for k in ('matrix', 'translation', 'rotation', 'scale')), 'held thing with a moved node'
    return np.concatenate([acc(q['attributes']['POSITION']) for m in d['meshes'] for q in m['primitives']]), next(i for i in range(len(rig.N)) if rig.name(i) == j)
def quats(M, old):
    q = Ro.from_matrix(M).as_quat(); q[0] *= 1 if q[0] @ old[0] >= 0 else -1
    for i in range(1, len(q)): q[i] *= 1 if q[i] @ q[i - 1] >= 0 else -1
    return q
def write(src, dst, d, edits):
    """edits: {clip index: {(sampler, path): values}}. In place where one sampler alone owns the numbers, otherwise appended."""
    b = Path(src).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; same = b[20:20 + n]; B = bytearray(b[28 + n:]); use = {}
    for a in d['animations']:
        for s in a['samplers']: use[s['output']] = use.get(s['output'], 0) + 1
    views = {}
    for k in d['accessors']: views[k.get('bufferView')] = views.get(k.get('bufferView'), 0) + 1
    changed = appended = 0
    for c, e in edits.items():
        for (s, path), v in e.items():
            sm = d['animations'][c]['samplers'][s]; k = d['accessors'][sm['output']]; assert k['componentType'] == 5126; raw = v.astype('<f4').tobytes(); view = d['bufferViews'][k['bufferView']]; assert 'byteStride' not in view
            if use[sm['output']] == 1: o = view.get('byteOffset', 0) + k.get('byteOffset', 0); B[o:o + len(raw)] = raw
            else:
                use[sm['output']] -= 1; B += b'\0' * (-len(B) % 4); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(raw))); k = dict(bufferView=len(d['bufferViews']) - 1, componentType=5126, count=len(v), type=k['type'], **({'min': 0, 'max': 0} if 'min' in k else {})); d['accessors'].append(k); sm['output'] = len(d['accessors']) - 1; use[sm['output']] = 1; B += raw; appended += 1
            if 'min' in k: f = v.astype('<f4'); k['min'], k['max'] = f.min(0).astype(float).tolist(), f.max(0).astype(float).tolist()
            changed += 1
    if appended: B += b'\0' * (-len(B) % 4); d['buffers'][0]['byteLength'] = len(B)
    js = json.dumps(d, separators=(',', ':'), ensure_ascii=False).encode()
    if json.loads(same) == d: js = same
    js += b' ' * (-len(js) % 4); Path(dst).parent.mkdir(parents=True, exist_ok=True); Path(dst).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(B)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); print(f'{dst}: {changed} channels written, {appended} of them on new numbers because another clip shared the old ones')
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--clip', action='append'); ap.add_argument('--aim', type=float, default=.7); ap.add_argument('--set', action='append', default=[]); ap.add_argument('--held'); a = ap.parse_args()
    assert Path(a.src).resolve() != Path(a.dst).resolve() and 'assets_' not in str(Path(a.dst).resolve()), 'writes a candidate, never the installed file'
    d, acc = load(a.src); rig = Rig(d); a.thing = points(a.held, rig) if a.held else None; rig.hinge = hinges(rig, acc, d); print('joints: hips', rig.name(rig.base), '| trunk', *map(rig.name, rig.trunk), '| upper arms', *map(rig.name, rig.shoulder), '| cloth', len(rig.cloth)); fix = {}; edits = {}
    for s in a.set: k, v = s.split('='); c, k = k.rsplit('.', 1); fix.setdefault(c, {})[k] = float(v)
    for i, c in enumerate(d['animations']):
        if not GAIT(c['name']) or (a.clip and c['name'] not in a.clip): continue
        if not a.clip:
            rig.t, L, _ = tracks(rig, acc, c); _, R, p = world(rig, L); _, v, _, _ = solve(rig, R, p, LIMIT['walk' if re.search('walk', c['name'], re.I) else 'run'], 9, {})
            if not any(v[k] > LIMIT['walk' if re.search('walk', c['name'], re.I) else 'run'][k] + .05 for k in v): print(f'{c["name"]:9} inside the limits, left alone'); continue
        edits[i] = repair(rig, acc, c, a, fix.get(c['name'], {}))
    write(a.src, a.dst, d, edits)
