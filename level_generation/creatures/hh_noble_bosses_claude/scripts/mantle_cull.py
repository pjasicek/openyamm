#!/usr/bin/env python3
"""V-C2b-court4 (lead ruling 8): delete the Hierarch's body/shell triangles that lie fully under the mantle on the back
ridge (hidden surface only), on every LOD, in place (index accessors shortened as weld_shell.py does; nothing else in
the file changes).

A triangle of a colour LOD is culled when
- it belongs to the back ridge: its corners are weighted > --wmin to B_Spine*/B_Pelvis (no legs, arms, wings, head),
- it lies in the back half: every corner behind the spine chain's frontal line (rest pose, Z-up world +y = back) by
  --back (m) and its rest normal points back (n.y > --ny),
- in every sampled frame of the clips (bound clips at --fps), in the mantle node's frame (the mantle is rigid on it),
  every corner projects inside the mantle's own silhouette (eroded by --erode px) seen from behind, below the neck
  joint by --neck (m): the mantle covers it from behind. Side and 45 deg views are not required: the ridge column
  stands proud of the mantle's back panel in motion (the poke-through this removes: in Noble_Flight 5-10 cm behind
  the mantle's outline seen from the side), so from those directions its outer edge leaves the mantle's outline.

    mantle_cull.py scan <glb> <mantle glb> <node> <out.npz> [clips...]     selection per LOD (prints counts)
    mantle_cull.py apply <glb> <sel.npz> <out.glb>                         drop the selected triangles
    mantle_cull.py show <glb> <sel.npz> <mantle glb> <node> <out.png> <clip>@<t> [views...]
"""
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/creatures/hh_lancer_claude/scripts'))
sys.path.insert(0, str(REPO / 'output/hesper_hive/V-C2/demonfix3/tools'))
sys.path.insert(0, str(REPO / 'level_generation/creatures/claude_shared/floor'))
from fistkit import Body, Prop, CI, rg  # noqa: E402

OPT = {'--fps': 6.0, '--wmin': 0.6, '--back': 0.0, '--ny': 0.0, '--erode': 1, '--neck': 0.06}
BOUND = ['Noble_Flight', 'Noble_AttackMelee', 'Noble_AttackRanged', 'Noble_Hit', 'Noble_Death', 'Noble_Dead',
         'Noble_Cast', 'Noble_WingSpread']
RIDGE = ['B_Spine*', 'B_Pelvis*']
SIZE, SPAN = 256, 3.2


def views():
    c, s = np.cos(np.pi / 4), np.sin(np.pi / 4)
    out = {'back': [[-1, 0, 0], [0, 0, 1], [0, 1, 0]]}
    # back 45 deg: viewer direction between +y and -x / +x
    if OBLIQUE:
        out['back_r'] = [[-c, -s, 0], [0, 0, 1], [-s, c, 0]]
        out['back_l'] = [[-c, s, 0], [0, 0, 1], [s, c, 0]]
    out = {k: np.array(v, float) for k, v in out.items()}
    if not SIDES:
        return out
    out['side'] = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)
    out['lside'] = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)
    return out


SIDES = False
OBLIQUE = False


def silhouette(V, F, R, c):
    q = (V - c) @ R.T
    px = (q[:, 0] / SPAN + 0.5) * SIZE; py = (0.5 - q[:, 1] / SPAN) * SIZE
    mask = np.zeros((SIZE, SIZE), bool)
    for T in F:
        xs = px[T]; ys = py[T]
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), SIZE - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), SIZE - 1))
        if x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5)
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12:
            continue
        l0 = ((ys[1] - ys[2]) * (X - xs[2]) + (xs[2] - xs[1]) * (Y - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (X - xs[2]) + (xs[0] - xs[2]) * (Y - ys[2])) / den
        m = (l0 >= -1e-6) & (l1 >= -1e-6) & (1 - l0 - l1 >= -1e-6)
        mask[y0:y1 + 1, x0:x1 + 1] |= m
    return mask


def erode(mask, n):
    for _ in range(n):
        m = mask.copy()
        m[1:] &= mask[:-1]; m[:-1] &= mask[1:]; m[:, 1:] &= mask[:, :-1]; m[:, :-1] &= mask[:, 1:]
        mask = m
    return mask


def lod_meshes(b):
    return [mm for label, mm in sorted(b.meshes.items()) if '/colour' in label]


def scan(a):
    glb, mantle, node, out = a[:4]; clips = a[4:] or BOUND
    b = Body(glb); pr = Prop(mantle); ni = b.names[node]; V = views()
    meshes = lod_meshes(b)
    rest = b.pose(None, [0.0])[0]
    chain = np.array([rest[b.names[n], :3, 3] for n in ('B_Pelvis', 'B_Spine', 'B_Spine1', 'B_Spine2', 'B_Neck')])
    state = []
    for mm in meshes:
        P = b.skin(rest, mesh=mm); F = mm.faces
        ridge = (mm.weight(RIDGE) > OPT['--wmin'])[F].all(1)
        ys = np.interp(P[:, 2], chain[:, 2], chain[:, 1])
        back = (P[:, 1] > ys + OPT['--back'])[F].all(1)
        n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        cand = ridge & back & (n[:, 1] > OPT['--ny'])
        state.append({'cand': cand, 'cover': cand.copy(), 'P': P})
        print(mm.label, 'faces', len(F), 'ridge', int(ridge.sum()), 'ridge+back', int((ridge & back).sum()),
              'candidates', int(cand.sum()), flush=True)
    nfr = 0
    for clip in clips:
        t0, t1 = b.clip_range(clip); ts = np.arange(t0, t1 + 1e-6, 1 / OPT['--fps'])
        Ws = b.pose(clip, ts)
        for k in range(len(ts)):
            W = Ws[k]; nfr += 1
            # in the mantle node's frame (as placed at rest): the mantle covers the back wherever the body lies
            A = rest[ni] @ np.linalg.inv(W[ni])
            Q = rg.transform(rest[ni] @ CI, pr.rest); c = rest[b.names['B_Spine1'], :3, 3]
            neck_z = (A @ W[b.names['B_Neck'], :, 3])[2] - OPT['--neck']
            masks = {k2: erode(silhouette(Q, pr.faces, R, c), OPT['--erode']) for k2, R in V.items()}
            for mm, st in zip(meshes, state):
                ids = np.flatnonzero(st['cover'])
                if not len(ids):
                    continue
                vi = np.unique(mm.faces[ids])
                P = rg.transform(A, b.skin(W, mesh=mm, ids=vi))
                ok = P[:, 2] < neck_z
                for vname, R in V.items():
                    q = (P - c) @ R.T
                    px = np.clip(((q[:, 0] / SPAN + 0.5) * SIZE).astype(int), 0, SIZE - 1)
                    py = np.clip(((0.5 - q[:, 1] / SPAN) * SIZE).astype(int), 0, SIZE - 1)
                    ok &= masks[vname][py, px]
                good = np.zeros(len(mm.vertices), bool); good[vi[ok]] = True
                st['cover'][ids] = good[mm.faces[ids]].all(1)
        print(clip, len(ts), 'frames;', ' '.join(f'{mm.label}:{int(st["cover"].sum())}'
                                                for mm, st in zip(meshes, state)), flush=True)
    save = {}
    for mm, st in zip(meshes, state):
        save[mm.label] = st['cover']
        # per primitive counts
        prims = np.unique(mm.materials)
        txt = ', '.join(f'prim {p}: {int((st["cover"] & (mm.materials == p)).sum())}' for p in prims)
        print('SELECT', mm.label, int(st['cover'].sum()), 'of', len(mm.faces), '(', txt, ')', flush=True)
    np.savez(out, **save, frames=nfr)


def apply(a):
    import glb_pose
    src, selp, dst = a
    sel = np.load(selp)
    b = Body(src)
    g = glb_pose.Glb(src)
    from weld_shell import raw  # noqa: E402
    for mm in lod_meshes(b):
        cut = sel[mm.label]
        mesh = g.json['meshes'][mm.index]
        start = 0
        for pi, p in enumerate(mesh['primitives']):
            idx = raw(g, p['indices']).reshape(-1, 3); n0 = len(idx)
            c = cut[start:start + n0]; start += n0
            if not c.any():
                continue
            kept = idx[~c].copy(); n = len(kept)
            flat = raw(g, p['indices']).reshape(-1); flat[:n * 3] = kept.reshape(-1)
            g.json['accessors'][p['indices']]['count'] = n * 3
            name = g.json['materials'][p['material']].get('name', '')
            print(f'{mm.label} mesh {mm.index} prim {pi} {name}: triangles {n0} -> {n} (dropped {n0 - n})')
        assert start == len(cut), (mm.label, start, len(cut))
    g.write(dst)


def show(a):
    global SIDES, OBLIQUE
    SIDES = OBLIQUE = True
    from rast import render, sheet
    glb, selp, mantle, node, out, ct = a[:6]; vnames = a[6:] or ['back', 'side', 'back_l', 'lside']
    sel = np.load(selp); b = Body(glb); m = b.mesh; pr = Prop(mantle)
    clip, t = ct.split('@'); W = b.pose(clip, [float(t)])[0]; P = b.skin(W)
    cut = sel[m.label]
    Q = rg.transform(W[b.names[node]] @ CI, pr.rest); V = views(); c = W[b.names['B_Spine1'], :3, 3]
    panels = []
    for vn in vnames:
        R = V[vn]
        panels.append((render([(P, m.faces[~cut], (200, 160, 120)), (P, m.faces[cut], (230, 40, 40))], R, 400, 3.0, c),
                       f'{clip} {t} {vn} body only, culled red'))
        panels.append((render([(P, m.faces[~cut], (200, 160, 120)), (Q, pr.faces, (110, 120, 200))], R, 400, 3.0, c),
                       f'{vn} after cull + mantle'))
    sheet(panels, out, cols=4)
    print('WROTE', out)


if __name__ == '__main__':
    args = sys.argv[1:]
    for k in list(OPT):
        while k in args:
            i = args.index(k); OPT[k] = type(OPT[k])(args[i + 1]); args = args[:i] + args[i + 2:]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    {'scan': scan, 'apply': apply, 'show': show}[args[0]](args[1:])
