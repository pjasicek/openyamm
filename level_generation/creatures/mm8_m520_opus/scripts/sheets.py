"""Pictures of STOP A -> review/stopA/. sheets.py [turn,head,parts,attack,path,clips,dead,limbs]"""
import sys
from PIL import Image, ImageDraw
import rt, eyeball
from geo import *
from glblib import Glb
OUT = P / 'review/stopA'; OUT.mkdir(parents=True, exist_ok=True); r = rt.Rig('work/rig_cover.npz' if (P / 'work/rig_cover.npz').exists() else 'work/rig.npz'); d = np.load(P / 'work/clips.npz'); F = r.g['f']; KS = r.g['parts'][r.g['part'][F[:, 0]]].astype(str); COL = r.g['col'][r.g['part']]; bv, bf, bc = Mesh.load(P / 'work/boulder_draw.npz').p['Boulder']; bf = tri(bf); jb = r.ix['Boulder']; want = sys.argv[1].split(',') if len(sys.argv) > 1 else ['turn', 'head', 'parts', 'attack', 'path', 'clips', 'dead', 'limbs']; GREY = (.62, .60, .57)
X0 = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]; H = X0[:, 2].max()
G = Glb(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m520.glb'); GM = G.skinned_mesh()
def tris_of(prims):
    o, f = 0, []
    for q in prims: f.append(G.acc(q['indices'])[:, 0].astype(int).reshape(-1, 3) + o); o += G.d['accessors'][q['attributes']['POSITION']]['count']
    return np.vstack(f)
GF = tris_of(G.d['meshes'][GM]['primitives'])
def inst(clip, sec): S, _ = G.pose(G.frame(clip, sec)); v = G.verts(GM, S); v = np.vstack(v) if isinstance(v, list) else v; return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1) * H / 2.388724
def label(im, t): im = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1') if im.dtype != np.uint8 else im); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 230, 140)); return np.asarray(im)
def raw(k, h, t='a'):
    im = Image.open(P / f'review/lead_native/raw/m520sa{k}_{t}.png').convert('RGBA'); a = np.asarray(im); m = a[..., 3] > 0; ys, xs = np.flatnonzero(m.any(1)), np.flatnonzero(m.any(0)); return im.crop((xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)), h
def on(im, h, W, Hh, top):
    im = im.resize((round(im.width * h / im.height), h), 0); c = Image.new('RGB', (W, Hh), (105, 105, 105)); c.paste(im, ((W - im.width) // 2, top), im); return np.asarray(c)
def paintk(ks): 
    def f(p, i, c): c = np.array(c, float); e = ks[i] == 'Eye'; c[e] = eyeball.paint(p[e]); return c
    return f
def save(rows, n):
    rows = [np.concatenate(x, 1) if isinstance(x, list) else x for x in rows]; w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows], 0)).save(OUT / n); print(OUT / n)
def hi():
    a = Mesh.load(P / 'work/skin.npz'); [a.add(n, *x) for n, x in Mesh.load(P / 'work/gear_hi.npz').p.items()]; v, f, c = a.tris(); ks = np.concatenate([np.full(len(tri(q[1])), n) for n, q in a.p.items()]); return v, f, c, ks
AZ = ((0, 0, 'front'), (1, -45, 'front right'), (2, -90, 'his right side'), (3, -135, 'back right'), (4, 180, 'back'))
if 'turn' in want:
    R_ = 760; sz = H * 1.10; at = (0, X0[:, 1].mean(), H / 2); hpx = round(R_ * H / sz); top = (R_ - hpx) // 2; rows = [[label(on(raw(k, 0)[0], hpx, 640, R_, top), f'raw sprite, {n}') for k, _, n in AZ]]; I = inst('Standing', 0); rows.append([label(view(I, GF, GREY, a, 0, at, sz, R_, wh=640 / R_, cull=True), f'installed model, {len(GF)} triangles') for _, a, _ in AZ]); v, f, c, ks = hi(); hh = v[:, 2].max(); rows.append([label(view(v, f, GREY, a, 0, (0, -.02, hh / 2), hh * 1.10, R_, wh=640 / R_, cull=True), f'detailed mesh, {len(v)} points (modelled pose)') for _, a, _ in AZ])
    rows.append([label(view(X0, F, GREY, a, 0, at, sz, R_, wh=640 / R_, cull=True), f'game mesh, {len(F)} triangles, Standing') for _, a, _ in AZ]); rows.append([label(view(X0, F, COL, a, 0, at, sz, R_, wh=640 / R_, cull=True, paint=paintk(KS), rest=r.V), 'game mesh in part colours') for _, a, _ in AZ]); save(rows, '1_turnaround.png')
if 'head' in want:
    v, f, c, ks = hi(); V_ = [(0, 0, 'front, 1 m'), (-38, 5, 'three-quarter'), (90, 0, 'his left'), (-90, 0, 'his right'), (180, 0, 'back'), (0, 50, 'above')]; hh = v[:, 2].max(); at = (0, -.05, hh - .20); S = .50; k_ = 560; w_ = 480 / k_; rows = []
    P_ = Glb(P.parents[2] / 'assets_source/worlds/mm8/models/mm8_m520.glb'); I = inst('Standing', 0); hx = I[I[:, 2] > H * .88].mean(0); hu = X0[r.W[:, r.ix['B_Head']] > .5]; hu = hu.mean(0)
    cells = []
    for k in range(5): im = raw(k, 0)[0]; im = im.crop((0, 0, im.width, round(im.height * .26))); al = np.asarray(im)[: round(im.height * .5), :, 3].any(0); x = np.flatnonzero(al); m = (x[0] + x[-1]) // 2; im = im.crop((m - 23, 0, m + 23, im.height)); z = im.resize((460, round(im.height * 10)), 0); c_ = Image.new('RGB', (480, 560), (105, 105, 105)); c_.paste(z, (10, 14), z); cells.append(label(np.asarray(c_), f'raw sprite {AZ[k][2]}'))
    rows.append(cells); ma = Image.open(P / 'work/film/masters.png').convert('RGB'); mc = []
    for k, n in ((0, 'front'), (1, 'three-quarter'), (None, 'his left: none'), (2, 'his right'), (3, 'back'), (None, 'above: none')):
        c_ = Image.new('RGB', (480, 560)); k is None or c_.paste(ma.crop((700 * k, 0, 700 * k + 700, 700)).resize((480, 480), 1), (0, 40)); mc.append(label(np.asarray(c_), f'master, {n}'))
    rows.append(mc); rows.append([label(view(I, GF, GREY, a, e, (hx[0], hx[1], H - .20), S, k_, wh=w_, persp=1. if n[:5] == 'front' else 0, cull=True), 'installed, ' + n) for a, e, n in V_]); rows.append([label(view(v, f, c, a, e, at, S, k_, wh=w_, persp=1. if n[:5] == 'front' else 0, paint=paintk(ks), cull=True), 'detailed, ' + n) for a, e, n in V_]); rows.append([label(view(r.V, F, COL, a, e, at, S, k_, wh=w_, persp=1. if n[:5] == 'front' else 0, paint=paintk(KS), cull=True), 'game mesh, ' + n) for a, e, n in V_]); rows.append([label(view(r.V, F, GREY, a, e, at, S, k_, wh=w_, persp=1. if n[:5] == 'front' else 0, cull=True), 'game mesh grey, ' + n) for a, e, n in V_]); save(rows, '2_head.png')
def scene(c, f, vis=True):
    X = r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0]; on_ = d[c + '|vis'][f] > .5 and vis; return (np.vstack([X, bv @ d[c + '|R'][f, jb].T + d[c + '|p'][f, jb]]), np.vstack([F, bf + len(X)]), np.vstack([COL, np.tile(bc, (len(bv), 1))]), np.r_[KS, np.full(len(bf), 'Boulder')], np.vstack([r.V, bv + [0, 0, 9]])) if on_ else (X, F, COL, KS, r.V)
def shot(c, f, az, el, at, size, res, wh=1., persp=0, t=None): X, f_, c_, ks, rest = scene(c, f); return label(view(X, f_, c_, az, el, at, size, res, wh=wh, persp=persp, paint=paintk(ks), rest=rest, cull=True), t if t is not None else f'{c} {f}  {f / 30:.2f} s')
pj = lambda c, f, n: d[c + '|p'][f, r.ix[n]]
if 'parts' in want:
    rows = []; V4 = [(0, 5), (90, 5), (180, 5), (-90, 5)]
    for s in 'LR': m = (pj('Standing', 0, f'B_{s}_Hand') + pj('Standing', 0, f'B_{s}_Finger31')) / 2; rows.append([shot('Standing', 0, a, e, m, .42, 480, t=f'hand {s}, hanging') for a, e in V4])
    for s in 'LR': m = pj('Standing', 0, f'B_{s}_Foot') + [0, -.04, .10]; rows.append([shot('Standing', 0, a, e + 10, m, .60, 480, t=f'boot {s}') for a, e in V4])
    for f, s in ((13, 'L'), (13, 'R'), (22, 'L'), (22, 'R')): m = d['Attack|p'][f, jb]; k = 1 if s == 'L' else -1; q = pj('Attack', f, f'B_{s}_Hand') * .5 + pj('Attack', f, f'B_{s}_Finger31') * .5; rows.append([shot('Attack', f, a, e, q, .60, 480, t=f'grip {s}, frame {f}') for a, e in ((k * 90, 0), (k * 35, 10), (k * 140, 15), (0, -30 if f > 15 else 35))])
    save(rows, '3_hands_feet_grip.png')
if 'attack' in want:
    c = pj('Attack', 0, 'B_Pelvis') * [1, 1, 0]
    save([[shot('Attack', f, 0, 4, c + [0, -.2, .98], 2.45, 460, .75, 3.2) for f in range(a, min(a + 8, 49))] for a in range(0, 49, 8)], '4a_attack_victims_eyes_every_frame.png')
    save([[shot('Attack', f, 90, 3, c + [0, -.35, .95], 2.5, 460, .88) for f in range(a, min(a + 8, 49), 1)] for a in range(0, 49, 8)], '4b_attack_side_every_frame.png')
    save([[shot('Attack', f, -38, 10, c + [0, -.2, .98], 2.5, 460, .8) for f in range(a, min(a + 16, 49), 2)] for a in range(0, 49, 16)], '4c_attack_quarter.png')
    cells = []; T_ = [0, .15, .30, .45, .60, .75, .90, .97, 1.05, 1.2, 1.4, 1.6]; rows = []
    for az, nm in ((90, 'side'), (0, 'front')): rows.append([label(view(inst('Attack', t), GF, GREY, az, 3, c + [0, -.3, .95], 2.55, 420, wh=.72, cull=True), f'installed {t:.2f} s (rock not drawn)') for t in T_]); rows.append([shot('Attack', min(round(t * 30), 48), az, 3, c + [0, -.3, .95], 2.55, 420, .72) for t in T_])
    save(rows, '4d_attack_installed_above_new.png')
if 'path' in want:
    fr = range(9, 29); ims = []
    for az, el, nm, at in ((0, 0, 'front', [0, -.2, 1.]), (90, 0, 'side', [0, -.25, 1.]), (0, 89, 'above', [0, -.25, 1.])):
        S, R_ = 2.7, 1000; X, f_, c_, ks, rest = scene('Attack', 28); a_, e_ = np.radians(az), np.radians(el); dv = np.array([np.sin(a_) * np.cos(e_), -np.cos(a_) * np.cos(e_), np.sin(e_)]); rr = np.array([np.cos(a_), np.sin(a_), 0]); u = np.cross(dv, rr); im = Image.fromarray(label(view(X, f_, c_, az, el, at, S, R_, paint=paintk(ks), rest=rest), f'{nm}: rock (violet) frames 9-28, left hand (yellow), right hand (green), frames 0-48; body at the release')); D_ = ImageDraw.Draw(im); q2 = lambda p: (R_ / 2 + (p - at) @ rr * R_ / S, R_ / 2 - (p - at) @ u * R_ / S)
        for col, pts in (((255, 230, 90), [pj('Attack', f, 'B_L_Finger31') for f in range(49)]), ((90, 255, 120), [pj('Attack', f, 'B_R_Finger31') for f in range(49)]), ((230, 150, 255), [d['Attack|p'][f, jb] for f in fr])):
            xy = [q2(p) for p in pts]; D_.line(xy, fill=col, width=3); [D_.ellipse((x - 4, y - 4, x + 4, y + 4), fill=col) for x, y in xy]
            if len(xy) < 30: [D_.text((x + 6, y - 6), str(f), fill=(255, 255, 255)) for f, (x, y) in zip(fr, xy)]
        ims.append(np.asarray(im))
    save([ims], '5_path_front_side_above.png')
def strip(c, views, step, n, size=1.95, wh=.8, res=360, dy=0, z=.85, cols=8):
    N = len(d[c + '|R']); fr = list(range(0, N, step)); fr += [N - 1] if fr[-1] != N - 1 else []; c0 = pj(c, 0, 'B_Pelvis') * [1, 1, 0] + [0, dy, z]; rows = []
    for az, el in views: rows += [[shot(c, f, az, el, c0, size, res, wh) for f in fr[a:a + cols]] for a in range(0, len(fr), cols)]
    save(rows, n)
if 'clips' in want:
    for c in ('Walking', 'Running', 'Jog', 'Sprint'): strip(c, ((90, 0), (0, 0), (180, 0)), 4 if c == 'Walking' else 3, f'6_{c.lower()}.png', wh=.95)
    strip('Standing', ((-35, 5),), 12, '6_standing.png'); strip('Hit', ((90, 0), (0, 0)), 2, '6_hit.png', wh=.85); strip('Fidget', ((0, 0), (-40, 5)), 4, '6_fidget.png'); strip('Death', ((90, 0), (-35, 15)), 3, '6_death.png', 2.4, 1., 380, .5, .72)
if 'dead' in want: c = pj('Dead', 0, 'B_Spine') * [1, 1, 0] + [0, 0, .15]; save([[shot('Dead', 0, a, e, c, 2.3, 560, t=n) for a, e, n in ((90, 5, 'corpse, side'), (-60, 25, 'quarter'), (0, 20, 'from the feet'), (0, 80, 'above'))]], '6_dead.png')
if 'a2' in want:                                               # the boards of STOP A2 -> review/stopA2/
    OUT = P / 'review/stopA2'; OUT.mkdir(exist_ok=True); v, f, c, ks = hi(); hh = v[:, 2].max(); at = (0, -.045, hh - .20); S = .54; k_ = 640; w_ = .86; W_ = round(k_ * w_)
    def rawhead(k, flip=False):
        im = raw(k, 0)[0]; im = im.crop((0, 0, im.width, round(im.height * .30))); al = np.asarray(im)[: round(im.height * .5), :, 3].any(0); x = np.flatnonzero(al); m = (x[0] + x[-1]) // 2; im = im.crop((m - 27, 0, m + 28, im.height)); im = im.transpose(0) if flip else im; z = im.resize((im.width * 10, im.height * 10), 0); c_ = Image.new('RGB', (W_, k_), (105, 105, 105)); c_.paste(z, ((W_ - z.width) // 2, 22), z); return np.asarray(c_)
    cols = [(0, 0, 'front', rawhead(0)), (-40, 4, 'three-quarter', rawhead(1)), (-90, 0, 'his right', rawhead(2)), (90, 0, 'his left', rawhead(2, True)), (180, 0, 'back', rawhead(4)), (-20, 50, 'above', None)]; kw = lambda n: dict(wh=w_, persp=1.2 if n in ('front', 'three-quarter') else 0, cull=True)
    rows = [[label(q if q is not None else np.full((k_, W_, 3), 105, 'u1'), f'sprite, {n}' + (' (mirrored)' if n == 'his left' else '') if q is not None else 'sprite: no view from above') for *_, n, q in cols]]
    rows.append([label(view(v, f, c, a, e, at, S, k_, paint=paintk(ks), **kw(n)), f'detailed mesh, {n}') for a, e, n, _ in cols]); rows.append([label(view(r.V, F, COL, a, e, at, S, k_, paint=paintk(KS), rest=r.V, **kw(n)), f'game mesh, {n}') for a, e, n, _ in cols]); rows.append([label(view(r.V, F, GREY, a, e, at, S, k_, **kw(n)), f'game mesh grey, {n}') for a, e, n, _ in cols]); save(rows, '1_head.png')
    R_ = 900; sz = H * 1.10; at = (0, X0[:, 1].mean(), H / 2); hpx = round(R_ * H / sz); top = (R_ - hpx) // 2; q = dict(wh=720 / R_, cull=True)
    save([[label(on(raw(k, 0)[0], hpx, 720, R_, top), f'sprite, {n}') for k, _, n in AZ], [label(view(v, f, c, a, 0, (0, -.02, hh / 2), hh * 1.10, R_, paint=paintk(ks), **q), 'detailed mesh (modelled pose)') for _, a, _ in AZ], [label(view(X0, F, COL, a, 0, at, sz, R_, paint=paintk(KS), rest=r.V, **q), f'game mesh, {len(F)} triangles, Standing') for _, a, _ in AZ]], '2_figure.png')
    c0 = pj('Attack', 0, 'B_Pelvis') * [1, 1, 0]; save([[shot('Attack', f, az, 3, c0 + [0, dy, .95], 2.5, 460, w) for f in range(a, min(a + 18, 49), 2)] for az, dy, w in ((90, -.35, .88), (0, -.2, .88)) for a in (0, 18, 36)], '3_attack_side_front.png')
    nat = [Image.open(P / f'review/lead_native/{x}.png').convert('RGB') for x in ('walk_side', 'walk_front')]
    for x, o_ in zip(nat, ('side', 'front')): x.save(OUT / f'4_sprite_walk_{o_}.png')
    save([[shot(cl, f, az, 0, pj(cl, 0, 'B_Pelvis') * [1, 1, 0] + [0, 0, .85], 1.95, 460, .9) for f in fr] for cl, fr in (('Walking', range(0, 36, 5)), ('Running', range(0, 24, 3))) for az in (90, 0)], '4_walk_run_side_front.png')
