"""The pictures for the stops -> review/$OUT (stopA2). boards.py [turn head hands attack traj strips small arms look knees]. All on the skinned game mesh with the knife where it is; preview colours stand for the textures to come."""
import math, os, subprocess, sys
from PIL import Image, ImageDraw
from geo import *
import rt, knife as KN
from rast import portrait
O = P / os.environ.get('OUT', 'review/stopA2'); O.mkdir(parents=True, exist_ok=True); NAT = P.parent / 'mm6_mfp/native'; which = sys.argv[1:] or ['turn', 'head', 'hands', 'attack', 'traj', 'strips', 'small', 'arms', 'look', 'detail', 'deep']
r = rt.Rig('work/rig.npz'); d = np.load(P / 'work/clips.npz'); ix = r.ix; KP = KN.parts(False); KX = np.vstack([q[0] for q in KP.values()]); nv = len(r.V); fk, ck, o_ = [], [], nv
for n, (v, f, c) in KP.items(): f = tri(f); fk.append(f + o_); ck.append(np.tile(c, (len(v), 1))); o_ += len(v)
KF = np.vstack(fk); F = np.vstack([r.g['f'], KF]); KD = np.r_[r.g['parts'][r.g['part'][r.g['f'][:, 0]]].astype(str), np.full(len(KF), 'Knife')]; col = np.vstack([r.g['col'][r.g['part']], *ck]); REST = np.vstack([r.V, KN.tucked(KX)]); PAINT = tint(None, kinds=KD, cloth=True); BONLY = KD != 'Knife'
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1'); LIGHT = (.55, .75, .45); CLAY = np.tile([.62, .60, .57], (len(col), 1)).astype(float); CLAY[np.isin(np.r_[r.g['parts'][r.g['part']].astype(str), np.full(len(KX), 'Knife')], ('Hair', 'Braid', 'Knife'))] = (.42, .41, .41)
def lab(im, t): im = im if isinstance(im, Image.Image) else Image.fromarray(im); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 235, 140), stroke_width=1, stroke_fill=(0, 0, 0)); return np.asarray(im)
def fig(c, f): return np.vstack([r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0], KX @ d[c + '|KR'][f].T + d[c + '|Kp'][f]])
LINING = np.array(['lining' in x for x in KD])
def shot(X, a, at, S, H, W=None, el=0, clay=False, persp=0, sel=None): return u8(view(X, drawn(X, F, LINING, a, el, at, persp) if sel is None else drawn(X, F[sel], LINING[sel], a, el, at, persp), CLAY if clay else col, a, el, at, S, H, wh=(W or H) / H, cull=True, persp=persp, paint=None if clay or sel is not None else PAINT, rest=None if clay or sel is not None else REST, light=LIGHT))
def native(n, H, W, k, bg=(62, 68, 76)):
    im = Image.open(NAT / f'mfp{n}.png').convert('RGBA'); a = np.asarray(im)[..., 3] > 0; y = np.nonzero(a.any(1))[0]; x = np.nonzero(a.any(0))[0]; im = im.crop((int(x[0]), int(y[0]), int(x[-1]) + 1, int(y[-1]) + 1)); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (W, H), bg); o.paste(im, ((W - im.width) // 2, H - round(.03 * H) - im.height), im); return o
def nh(n): a = np.asarray(Image.open(NAT / f'mfp{n}.png').convert('RGBA'))[..., 3] > 0; y = np.nonzero(a.any(1))[0]; return y[-1] + 1 - y[0]
def master(f, H, W, S, ht):
    im = Image.open(P / f'references_hd/{f}.png').convert('RGB'); a = np.asarray(im).astype(int); m = np.abs(a - a[4:12, 4:12].reshape(-1, 3).mean(0)).sum(-1) > 60; y = np.nonzero(m.sum(1) > 6)[0]; x = np.nonzero(m.sum(0) > 6)[0]; q = ht * H / S / (y[-1] - y[0]); im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS); o = Image.new('RGB', (W, H), im.getpixel((3, 3))); o.paste(im, (W // 2 - round((x[0] + x[-1]) / 2 * q), H - round(.03 * H) - round(y[-1] * q))); return o
BLOW = 14; save = lambda rows, n: (Image.fromarray(np.concatenate(rows)).save(O / n), print(O / n)); ht = float(r.V[:, 2].max()); X0 = fig('Standing', 0)
if 'turn' in which:
    H, W, S = 1000, 620, 1.74; k = ht / S * H / nh('staa0'); A = ((0, 'front'), (-35, 'three-quarter'), (-90, 'her right'), (180, 'back')); rows = [np.concatenate([lab(native(f'staa{v}', H, W, k), f'native staa{v}') for v in (0, 1, 2, 4)], 1), np.concatenate([lab(master(f, H, W, S, ht), 'master ' + f[3:]) for f in ('01_front', '00_three_quarter', '04_right', '02_back')], 1)]
    for cl in (False, True): rows.append(np.concatenate([lab(shot(X0, a, (0, 0, S * .47), S, H, W, clay=cl), f'Standing, game mesh, {"flat clay" if cl else "preview colours"}, {t}') for a, t in A], 1))
    save(rows, '1_turnaround.png')
if 'head' in which:
    R = 860; z = float(r.Bp[ix['B_Head']][2]) + .045; rows = [np.concatenate([lab(Image.open(P / f'references_head/{f}.png').convert('RGB').resize((R, R), Image.LANCZOS), 'master ' + f) for f in ('front', 'tq', 'left')], 1)]
    for pt, t in ((PAINT, 'game mesh LOD0, preview colours'), (None, 'flat clay')): rows.append(np.concatenate([lab(u8(portrait(r.V, F[BONLY], (CLAY if pt is None else col)[F[BONLY][:, 0]], a, e, (0, -.02 if a != 90 else .0, z), .31, R, paint=pt)), t + n) for a, e, n in ((0, 0, ', front'), (-38, 3, ', three-quarter'), (90, 0, ', left'), )], 1))
    rows.append(np.concatenate([lab(u8(portrait(r.V, F[BONLY], col[F[BONLY][:, 0]], a, e, (0, -.02, z), .31, R, paint=PAINT)), n) for a, e, n in ((0, 35, '35 degrees from above'), (0, -20, 'from below'), (180, 10, 'back, the braid begins'))], 1)); save(rows, '2_head.png')
if 'hands' in which:
    R = 760; rows = []; G = fig('Attack', BLOW); sel = np.char.startswith(KD, 'Arm') | np.char.startswith(KD, 'Bangle') | (KD == 'Knife')
    for V, t, sd in ((X0, 'Standing', 'RL'), (G, 'Attack, the blow', 'RR')):
        cc = []
        for i, k in enumerate(sd): v_ = np.nonzero((r.g['parts'][r.g['part']].astype(str) == 'Arm.' + k) & (r.W[:, [j for n, j in ix.items() if n.startswith((f'B_{k}_Hand', f'B_{k}_Finger'))]].sum(1) > .5))[0]; c = (V[v_].min(0) + V[v_].max(0)) / 2; s = 1 if k == 'L' else -1; cc += [lab(shot(V, a, c, .27, R, el=e, sel=sel), f'{t}, {"right" if k == "R" else "left"} hand') for a, e in (((s * 60, 10), (s * -110, 10)) if i == 0 or sd != 'RR' else ((0, 0), (90, 25)))]
        rows.append(np.concatenate(cc, 1))
    save(rows, '3_hands.png')
if 'attack' in which:
    H, W, S = 640, 400, 2.0; fr = (0, 4, 6, 10, 12, 13, 14, 16, 18, 24, 30, 38); Nn = ['native ' + n for n in ('atta', 'attb', 'attc', 'attd', 'atte', 'attf')]; k = ht / S * H / nh('staa0'); rows = [np.concatenate([lab(native(f'att{q}0', H, W * 2, k), f'native att{q}0') for q in 'abcdef'], 1)]
    for a, t in ((0, 'front'), (90, 'her left'), (-35, 'three-quarter')): rows.append(np.concatenate([lab(shot(fig('Attack', f), a, (0, -.12 * (abs(a) == 90), S * .46), S, H, W), f'Attack {t}, frame {f}, {f / 30:.2f} s' + (' BLOW' if f == BLOW else '')) for f in fr], 1))
    save(rows, '4_attack.png')
    R = 900; row = []      # what the player sees: two metres in front, eyes at 1.55 m
    for f in (11, 12, 13, 14, 15, 16): X = fig('Attack', f); row.append(lab(u8(view(X, drawn(X, F, LINING, 0, 6, (0, 0, 1.0), 2.4), col, 0, 6, (0, 0, 1.0), 1.75, R, wh=.85, cull=True, persp=2.4, paint=PAINT, rest=REST, light=LIGHT)), f'from the victim, frame {f}' + (' BLOW' if f == BLOW else '')))
    save([np.concatenate(row, 1)], '4b_attack_from_victim.png')
if 'traj' in which:
    c = 'Attack'; p = d[c + '|p']; KR, Kp = d[c + '|KR'], d[c + '|Kp']; n = len(p); tip = Kp + KR[:, :, 0] * KP['Blade'][0][:, 0].max(); hd = p[:, ix['B_R_Finger31']]; at = np.array([0, -.15, .98]); S, H = 2.1, 1000; k = H / S; X = fig(c, BLOW); cells = []; T0, T1 = (int(round(x * 30)) for x in d[c + '|hold'])
    for az, el, nm in ((0, 0, 'front'), (90, 0, 'her left side'), (0, 89.9, 'from above')):
        im = Image.fromarray(shot(X, az, at, S, H, el=el)); g = ImageDraw.Draw(im); a_, e_ = math.radians(az), math.radians(el); dd = np.array([math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)]); rr = np.array([math.cos(a_), math.sin(a_), 0]); uu = np.cross(dd, rr); q = lambda a: (H / 2 + (a - at) @ rr * k, H / 2 - (a - at) @ uu * k)
        for h, cl in ((hd, (255, 110, 90)), (tip, (120, 255, 140))):
            g.line([q(a) for a in h[T0:T1 + 1]], fill=cl, width=3)
            for f in range(T0, T1 + 1): x, y = q(h[f]); e = 9 if f == BLOW else 4; g.ellipse([x - e, y - e, x + e, y + e], fill=(255, 255, 90) if f == BLOW else cl); f % 2 == 0 and g.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
        g.text((8, 6), f'Attack {nm}: red knuckles, green point of the knife; body at the blow, frame {BLOW}', fill=(255, 235, 140)); cells.append(np.asarray(im))
    save([np.concatenate(cells, 1)], '5_attack_path.png')
if 'strips' in which:
    for o, c, n, v, s in (('6_walk', 'Walk2', 10, 'front,left,right,back', 1.8), ('7_runs', 'Jog,Sprint', 10, 'front,left,right', 1.8), ('8_hit_fidget', 'Hit,Fidget', 11, 'front,left', 1.8), ('9_death', 'Death', 14, 'front,left,tq', 2.0)): subprocess.run([sys.executable, '-W', 'ignore', str(P / 'scripts/strip.py'), 'clips', str(O / f'{o}.png'), c, f'n={n}', f'views={v}', 'res=400', f'size={s}', 'cull=1', 'walk=1' if c == 'Death' else 'wh=.72'], check=True)
    H = 700; f = len(d['Death|R']) - 1; p_ = d['Death|p'][f, 0]; k = ht / 1.9 * H / nh('staa0'); save([np.concatenate([lab(native('dyif0', H, 1000, k), 'native, last frame')] + [lab(shot(fig('Death', f), a, (p_[0], p_[1], .30), 1.9, H, 1000, el=e), f'dead, {t}') for a, e, t in ((0, 12, 'front'), (0, 60, 'from above'), (180, 20, 'back'))], 1)], '9b_dead.png')
if 'small' in which:
    row = []
    for px in (96, 200):
        for c, f, a in (('Standing', 0, 0), ('Standing', 0, 90), ('Walk2', 7, 90), ('Jog', 4, 60), ('Attack', 10, 0), ('Attack', BLOW, 90)): X = fig(c, f); at = (d[c + '|p'][f, 0, 0], d[c + '|p'][f, 0, 1] - .05, .84); im = view(X, F, col, a, 0, at, 1.85, px, wh=1.0, cull=True, paint=PAINT, rest=REST); b = view(X, F, (0, 0, 0), a, 0, at, 1.85, px, wh=1.0, bg=(.8, .8, .8), light=(0, 0, 0)); row.append(np.asarray(Image.fromarray(np.concatenate([u8(im), u8(b)])).resize((400, 800), Image.NEAREST)))
    n = len(row) // 2; save([np.concatenate(row[:n], 1), np.concatenate(row[n:], 1)], '10_small.png')
if 'arms' in which:
    R = 760; rows = []
    for c, f in (('Attack', 9), ('Death', 10)): X = fig(c, f); q = d[c + '|p'][f, ix['B_Spine1']]; rows.append(np.concatenate([lab(shot(X, a, q + [0, 0, .1], 1.0, R, el=e), f'{c} {f}') for a, e in ((0, 0), (90, 0), (180, 0), (-35, 40), (-90, 0))], 1))
    save(rows, '11_raised_arms.png')
if 'look' in which:                                             # the head turned to the limits of the look nodes, on four clips
    R = 560; rows = []; J = (ix['B_Neck'], ix['B_Head'])
    for c, f in (('Standing', 0), ('Walk2', 6), ('Attack', BLOW), ('Fidget', 26), ('Hit', 5)):
        row = []
        for yaw, pit in ((45, 0), (-45, 0), (45, 20), (-45, 20), (45, -20), (-45, -20)):
            R_ = d[c + '|R'][f].copy(); p = d[c + '|p'][f:f + 1]; sub = {j: [q for q in range(len(r.NM)) if any(r.NM[q].startswith(x) for x in (('B_Neck', 'B_Head', 'B_Braid', 'B_Ear') if j == J[0] else ('B_Head', 'B_Braid', 'B_Ear')))] for j in J}
            for j in J: M = rt.rz(math.radians(yaw / 2))[0] @ rt.rx(math.radians(pit / 2))[0]; R_[sub[j]] = M @ R_[sub[j]]; p_ = r.fk(R_[None], p[:, 0])
            # the braid from its second link on hangs from the neck, not from the head
            q0, bj = d[c + '|p'][f], [ix[f'B_Braid{k}'] for k in range(2, 6)]; Mn = rt.rz(math.radians(yaw / 2))[0] @ rt.rx(math.radians(pit / 2))[0]; R_[bj] = Mn @ d[c + '|R'][f][bj]; p_[0, bj] = p_[0, J[0]] + (q0[bj] - q0[J[0]]) @ Mn.T
            X = np.vstack([r.skin(R_[None], p_)[0], KX @ d[c + '|KR'][f].T + d[c + '|Kp'][f]]); row.append(lab(shot(X, 0, p[0, J[1]] + [0, 0, -.03], .62, R, el=4), f'{c} {f}: turn {yaw}, nod {pit}')); 
            if abs(yaw) == 45 and pit == 0: row.append(lab(shot(X, 180, p[0, J[1]] + [0, 0, -.10], .75, R, el=4), 'the same from behind'))
        rows.append(np.concatenate(row, 1))
    save(rows, '12_head_turns.png')
if 'detail' in which:                                           # the detailed mesh the textures will be baked from
    m = Mesh()
    for n in ('skin', 'head', 'blouse', 'sari', 'hair', 'jewel'): m.p |= Mesh.load(P / f'work/{n}.npz').p
    v, f, c = m.tris(); g_ = np.tile([.62, .60, .57], (len(c), 1)); save([np.concatenate([lab(u8(view(v, f, g_, a, 0, (0, -.03, z), S, 1100, wh=wh, light=(.8, .6, .55))), f'detailed mesh, {t}') for a, t in ((0, 'front'), (-40, 'three-quarter'), (-90, 'her right'), (180, 'back'))], 1) for z, S, wh in ((.80, 1.70, .60), (.98, .62, .60))], '1b_detailed_mesh.png')
if 'deep' in which:                                             # where the cloth lies deepest in a leg, large, back faces left out as in the game: no leg may show through the sari
    H, W = 620, 560
    def culled(X, a, at, S): return u8(view(X, drawn(X, F, np.ones(len(F), bool), a, 0, at), col, a, 0, at, S, H, wh=W / H, cull=True, paint=PAINT, rest=REST, light=LIGHT))
    for n_, L_ in (('13_deep_walk_runs.png', (('Walk2', 5), ('Walk2', 6), ('Walk2', 7), ('Jog', 3), ('Jog', 11), ('Sprint', 2), ('Sprint', 8))), ('13b_deep_death.png', (('Death', 10), ('Death', 11), ('Death', 12), ('Death', 13), ('Death', 30), ('Death', 34), ('Dead', 0)))):
        rows = []
        for c, f in L_: p_ = d[c + '|p'][f, 0]; X = fig(c, f); z = p_[2] * .55 if p_[2] > .6 else p_[2] * .62 + .06; S = 1.05 if p_[2] > .6 else 1.25; rows.append(np.concatenate([lab(culled(X, a, (p_[0], p_[1], z), S), f'{c} {f}, {t_}') for a, t_ in ((0, 'front'), (90, 'her left'), (-90, 'her right'), (180, 'back'))], 1))
        save(rows, n_)
