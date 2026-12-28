"""The pictures for STOP A -> review/stopA/. boards.py [shape head hands clips blow paths limbs lining]. Sprite, installed model (skinned from its GLB), detailed mesh and game mesh at one scale."""
import sys
from PIL import Image, ImageDraw
from geo import *
import rt
from rast import portrait
from glblib import Glb
O = P / 'review/stopA'; O.mkdir(parents=True, exist_ok=True); which = sys.argv[1:]; go = lambda k: not which or k in which
r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); ix = r.ix; nv = len(r.V); GREY = np.array([.60, .59, .57]); u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1')
def lab(im, *t):
    im = im if isinstance(im, Image.Image) else Image.fromarray(im if im.dtype == np.uint8 else u8(im)); g = ImageDraw.Draw(im); [g.text((8, 6 + 14 * i), x, fill=(255, 235, 140), stroke_width=1, stroke_fill=(0, 0, 0)) for i, x in enumerate(t)]; return np.asarray(im)
def save(rows, n):
    rows = [np.concatenate([np.pad(c, ((0, max(x.shape[0] for x in q) - c.shape[0]), (0, 0), (0, 0))) for c in q], 1) for q in rows]; w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows])).save(O / n); print(O / n, flush=True)
def low(c='Standing', f=0, sword=True):
    """game mesh of one frame: points, faces, colours, part of every face"""
    R, p = d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1]; X = [r.skin(R, p)[0]]; F = [r.g['f']]; C = [r.g['col'][r.g['part']]]; K = [np.array([str(x) for x in r.g['parts']])[r.g['part'][r.g['f'][:, 0]]]]; ck = np.isin(K[0], ('Mantle', 'LoinF', 'LoinB')); F.append(F[0][ck][:, ::-1] + nv); K.append(K[0][ck]); X.append(X[0]); C.append(C[0]); n = 2 * nv; j = ix['Sword']
    if sword:
        for k, (v, f_, q) in Mesh.load(P / 'work/sword_lo.npz').p.items(): f_ = tri(f_); X.append(v @ R[0, j].T + p[0, j]); F.append(f_ + n); C.append(np.tile(q, (len(v), 1))); K.append(np.full(len(f_), 'Sword')); n += len(v)
    return np.vstack(X), np.vstack(F), np.vstack(C), np.concatenate(K)
_H = {}
def high(c='Standing', f=0):
    """the detailed mesh carried by the game mesh's weights (nearest point of the same part)"""
    if not _H:
        prt = np.array([str(x).split('.')[0] for x in r.g['parts']]); kind = prt[r.g['part'][r.g['f'][:, 0]]]
        for file in ('skin', 'head', 'gear_hi'):
            for k, (v, f_, q) in Mesh.load(P / f'work/{file}.npz').p.items():
                f_ = tri(f_); b = k.split('.')[0]; b = b if b in kind else {'Eyes': 'Eye', 'Gum': 'Teeth', 'Mouth': 'Head', 'Skull': 'Head', 'Cord': 'Knee', 'Cords': 'Knee'}.get(b, b); fs = r.g['f'][kind == b] if b in kind else r.g['f']; T = Tree(r.V, fs); W = np.zeros((len(v), r.W.shape[1]), 'f4')
                for a in range(0, len(v), 200000): _, i, _, w, _ = T.near(v[a:a + 200000], 1.); W[a:a + 200000] = (r.W[fs[i]] * w[..., None]).sum(1)
                _H.setdefault('v', []).append(v); _H.setdefault('w', []).append(W); _H.setdefault('f', []).append(f_); _H.setdefault('k', []).append((k, b, len(f_)))
    R, p = d[c + '|R'][f], d[c + '|p'][f]; T_ = R @ r.BR.transpose(0, 2, 1); t_ = p - np.einsum('jab,jb->ja', T_, r.Bp); X, F, n = [], [], 0
    for v, W, f_ in zip(_H['v'], _H['w'], _H['f']):
        q = np.zeros((len(v), 3))
        for j in np.flatnonzero(W.max(0) > 0): m = W[:, j] > 0; q[m] += W[m, j][:, None] * (v[m] @ T_[j].T + t_[j])
        X.append(q); F.append(f_ + n); n += len(v)
    j = ix['Sword']
    for k, (v, f_, q) in Mesh.load(P / 'work/sword_hi.npz').p.items(): X.append(v @ R[j].T + p[j]); F.append(tri(f_) + n); n += len(v)
    return np.vstack(X), np.vstack(F)
OG = Glb(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m604.glb'); OS = Glb(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m604_sword.glb'); Zu = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
def gf(g, m):
    F, n = [], 0
    for q in g.d['meshes'][m]['primitives']: F.append(g.acc(q['indices'])[:, 0].reshape(-1, 3).astype(int) + n); n += len(g.acc(q['attributes']['POSITION']))
    return np.vstack(F)
def old(c='Standing', sec=0.):
    S, w = OG.pose(OG.frame(c, sec)); m = OG.skinned_mesh(); X = OG.verts(m, S); F = gf(OG, m); j = next(i for i, n in enumerate(OG.d['nodes']) if n.get('name') == 'Sword'); sm = 0; V = np.concatenate([OS.acc(q['attributes']['POSITION']) for q in OS.d['meshes'][sm]['primitives']]).astype(float); V = V @ w[j][:3, :3].T + w[j][:3, 3]; return np.vstack([X, V]) @ Zu.T, np.vstack([F, gf(OS, sm) + len(X)])
NAT = Image.open(P / 'review/lead_native/stand.png').convert('RGB'); PXM = 1.872 / 796      # metres per pixel of the sheet (crown to sole 796 px)
CUT = [(0, 566), (574, 1114), (1120, 1754), (1762, 2292), (2300, 2866)]; MIDX = [275, 745, 1290, 1930, 2560]
def native(i, H, W, S, base):
    a, b = CUT[i]; k = PXM * H / S; im = NAT.crop((a, 14, b, 806)); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (W, H), (105, 105, 105)); o.paste(im, (round(W / 2 - (MIDX[i] - a) * k), round(H - base * H / S - im.height))); return np.asarray(o)
A5 = ((0, 'front'), (-45, 'half right'), (-90, 'his right side'), (-135, 'half back'), (180, 'back')); AT5 = (0, -.12, None); X0 = low()
if go('shape'):
    H, W, S = 1000, 900, 2.0; z = S / 2 - .05; at = lambda a: (0, -.14, z); Xh, Fh = high(); Xo, Fo = old(); print('detailed triangles', len(Fh), 'installed standing', Xo[:, 2].min().round(3), Xo[:, 2].max().round(3)); gr = GREY
    rows = [[lab(native(i, H, W, S, .05), f'sprite, {t}') for i, (_, t) in enumerate(A5)], [lab(view(Xh, Fh, gr, a, 0, at(a), S, H, wh=W / H, cull=False), f'NEW detailed mesh, {t}') for a, t in A5], [lab(view(X0[0], X0[1], gr, a, 0, at(a), S, H, wh=W / H, cull=True), f'NEW game mesh, {t}') for a, t in A5], [lab(view(Xo, Fo, gr, a, 0, at(a), S, H, wh=W / H, cull=False), f'installed model, {t}') for a, t in A5]]
    save(rows[:3:2] + rows[3:], '1b_game_vs_installed.png'); save(rows[:2], '1a_detailed_vs_sprite.png')
if go('colour'):
    H, W, S = 1000, 900, 2.0; z = S / 2 - .05; save([[lab(native(i, H, W, S, .05), f'sprite, {t}') for i, (_, t) in enumerate(A5)], [lab(view(X0[0], X0[1], X0[2], a, 0, (0, -.14, z), S, H, wh=W / H, cull=True), f'game mesh in part colours, {t}') for a, t in A5]], '1c_part_colours.png')
if go('head'):
    Xh, Fh = high(); Xo, Fo = old(); hp = d['Standing|p'][0, ix['B_Head']]; at = hp + [0, -.06, .045]; oh = next(i for i, n in enumerate(OG.d['nodes']) if n.get('name') == 'B_Head'); op = OG.pose(OG.frame('Standing', 0))[1][oh][:3, 3] @ Zu.T; ao = op + (at - hp)
    B = ((0, 0, 'front'), (-40, 5, 'three-quarter'), (-90, 0, 'right'), (90, 0, 'left'), (180, 5, 'back'), (0, 60, 'above')); R_ = 620; Hs = .46
    ns = Image.open(P / 'review/lead_native/head.png').convert('RGB'); k = R_ * len(B) / ns.width; ns = np.asarray(ns.resize((R_ * len(B), round(ns.height * k)), Image.NEAREST))
    save([[lab(ns, 'sprite')], [lab(portrait(Xh, Fh, np.tile(GREY, (len(Fh), 1)), a, e, at, Hs, R_, persp=1.), f'NEW detailed, {t}, from 1 m') for a, e, t in B], [lab(portrait(X0[0], X0[1], np.tile(GREY, (len(X0[1]), 1)), a, e, at, Hs, R_, persp=1.), f'NEW game mesh, {t}') for a, e, t in B], [lab(portrait(Xo, Fo, np.tile(GREY, (len(Fo), 1)), a, e, ao, Hs, R_, persp=1.), f'installed, {t}') for a, e, t in B]], '2_head.png')
if go('hands'):
    Xh, Fh = high(); R_ = 560; q = d['Standing|p'][0]; ch = (q[ix['B_R_Hand']] + q[ix['B_R_Finger31']]) / 2; g_ = np.array([.52, .52, .54]); rows = []
    hd = lambda X, F, c, B, S, t, col=GREY: [lab(view(X, F, col, a, e, c, S, R_, cull=False), f'{t} {n}') for a, e, n in B]; B = ((0, 0, 'front'), (-90, 0, 'right'), (-150, 10, 'behind'), (60, 10, 'inside'), (0, 80, 'above'), (0, -80, 'below'))
    rows.append(hd(Xh, Fh, ch, B, .26, 'grip, detailed,')); rows.append(hd(X0[0], X0[1], ch, B, .26, 'grip, game mesh,', X0[2])); cl = (q[ix['B_L_Hand']] + q[ix['B_L_Finger31']]) / 2; rows.append(hd(Xh, Fh, cl, B, .28, 'left hand, detailed,')); rows.append(hd(X0[0], X0[1], cl, B, .28, 'left hand, game mesh,'))
    cf = q[[ix['B_R_Foot'], ix['B_L_Foot']]].mean(0) * [1, 1, 0] + [0, -.05, .09]; B = ((0, 12, 'front'), (-50, 15, 'half'), (-90, 5, 'right'), (90, 5, 'left'), (180, 10, 'back'), (0, 80, 'above')); rows.append(hd(Xh, Fh, cf, B, .72, 'feet, detailed,')); rows.append(hd(X0[0], X0[1], cf, B, .72, 'feet, game mesh,')); save(rows, '3_hands_feet.png')
if go('limbs'):
    # widths at equal height, as seen in the picture: silhouettes of sprite and mesh are measured limb by limb with the numbers of the brief's sheet
    J = d['Standing|p'][0]; X = X0[0]; ow = r.W; rest = {}; nat = {'upper arm': (.105, .125), 'forearm, near the elbow': (.080, .090), 'forearm, near the wrist': (.062, .070), 'thigh, middle': (.150, .200), 'calf': (.112, .118), 'ankle over the ring': (.074, .082)}
    def ring(a, b, u, bones):
        pa, pb = J[ix[a]], J[ix[b]]; ax = (pb - pa) / np.linalg.norm(pb - pa); c = pa + (pb - pa) * u; F = r.g['f'][(r.g['part'][r.g['f'][:, 0]] == [str(x) for x in r.g['parts']].index('Skin'))]; F = F[(ow[F][:, :, [ix[q] for q in bones]].sum(2) > .4).all(1)]; s = (X[F] - c) @ ax; pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)): m = s[:, i] * s[:, j] < 0; t = s[m, i] / (s[m, i] - s[m, j]); pts.append(X[F[m, i]] * (1 - t)[:, None] + X[F[m, j]] * t[:, None])
        q = np.vstack(pts) - c; q -= np.outer(q @ ax, ax); an = np.linspace(0, math.pi, 36, endpoint=False); e1 = np.cross(ax, [0, 1, .1]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); return sorted([float(np.ptp(q @ (e1 * math.cos(z) + e2 * math.sin(z)))) for z in an])[:: 35]
    out = []
    for n, a, b, u, bn in (('upper arm', 'UpperArm', 'Forearm', .75, ('UpperArm', 'UpperArmTwist', 'Forearm')), ('forearm, near the elbow', 'Forearm', 'Hand', .25, ('Forearm', 'ForearmTwist')), ('forearm, near the wrist', 'Forearm', 'Hand', .85, ('Forearm', 'ForearmTwist', 'Hand')), ('thigh, middle', 'Thigh', 'Calf', .45, ('Thigh', 'Calf')), ('calf', 'Calf', 'Foot', .30, ('Calf', 'Foot')), ('ankle over the ring', 'Calf', 'Foot', .72, ('Calf', 'Foot'))):
        w = [ring(f'B_{s}_{a}', f'B_{s}_{b}', u, [f'B_{s}_{x}' for x in bn]) for s in 'RL']; out.append((n, nat[n], [round(x * 1e3) for x in w[0]], [round(x * 1e3) for x in w[1]]))
    for o in out: print(o[0], '| sprite', [round(x * 1e3) for x in o[1]], '| mesh R narrow, wide', o[2], '| L', o[3])
    print({k: J[ix[k]].round(3).tolist() for k in ('B_R_UpperArm', 'B_R_Forearm', 'B_R_Hand', 'B_L_Hand', 'B_R_Calf', 'B_L_Calf', 'B_R_Foot', 'B_L_Foot', 'B_Head')}, 'crown', X[:, 2].max().round(3))
