"""The pictures for the shape after the six corrections -> review/stopB/shape/. boards.py [turn detail head hands attack victim traj gaits small death look cull sizes]. The skinned game mesh with the sword; preview colours stand for the textures to come."""
import math, subprocess, sys
from PIL import Image, ImageDraw
from anim import *
from geo import tri, Mesh
import swordlib as SW
from paint import paint as PAINTER
from rast import portrait, view
from geo import drawn
O = P / 'review/stopB/shape'; O.mkdir(parents=True, exist_ok=True); NAT = P.parent / 'mm6_bar1/native'; which = sys.argv[1:] or ['turn', 'detail', 'head', 'hands', 'attack', 'victim', 'traj', 'gaits', 'small', 'death', 'look', 'cull', 'sizes']
d = np.load(P / 'work/clips.npz'); nv = len(r.V); fk, ck, o_, kn = [], [], nv, []
for n_, v, f, c in SW.PARTS: f = tri(np.asarray(f)); fk.append(f + o_); ck.append(np.tile(c, (len(v), 1))); o_ += len(v); kn += ['Sword'] * len(f)
KX = np.vstack([x[1] for x in SW.PARTS]); G = np.vstack([F] + fk); KD = np.r_[r.g['parts'][r.g['part'][F[:, 0]]].astype(str), kn]; VK = np.r_[r.g['parts'][r.g['part']].astype(str), ['Sword'] * len(KX)]; col = np.vstack([r.g['col'][r.g['part']], *ck]); REST = np.vstack([r.V, KX + [0, 0, 9]]); PT_ = PAINTER(KD); LN = np.array(['lining' in x for x in KD]); CLAY = np.tile([.62, .60, .57], (len(col), 1)).astype(float); CLAY[np.isin([x.split('.')[0] for x in VK], ('Hair', 'Locks', 'Sword'))] = (.42, .41, .41)
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1'); LIGHT = (.55, .75, .45); BG = (62, 68, 76); BLOW = 17; ALL_ = np.ones(len(G), bool)
def lab(im, t): im = im if isinstance(im, Image.Image) else Image.fromarray(im); ImageDraw.Draw(im).text((8, 6), t, fill=(255, 235, 140), stroke_width=1, stroke_fill=(0, 0, 0)); return np.asarray(im)
def fig(c, f): return np.vstack([r.skin(d[c + '|R'][f:f + 1], d[c + '|p'][f:f + 1])[0], KX @ d[c + '|KR'][f].T + d[c + '|Kp'][f]])
def shot(X, a, at, S, H, W=None, el=0, clay=False, persp=0, magenta=False, sel=None):
    g, l = (G, LN if magenta else ALL_) if sel is None else (G[sel], ALL_[sel]); return u8(view(X, drawn(X, g, l, a, el, at, persp), CLAY if clay else col, a, el, at, S, H, wh=(W or H) / H, cull=True, persp=persp, paint=None if clay or sel is not None else PT_, rest=None if clay or sel is not None else REST, light=LIGHT))
def crop(n): im = Image.open(NAT / f'bar1{n}.png').convert('RGBA'); a = np.asarray(im)[..., 3] > 0; y = np.nonzero(a.any(1))[0]; x = np.nonzero(a.any(0))[0]; return im.crop((int(x[0]), int(y[0]), int(x[-1]) + 1, int(y[-1]) + 1))
def onbg(im): o = Image.new('RGB', im.size, BG); o.paste(im, (0, 0), im); return o
def native(n, H, W, k, flip=False): im = crop(n); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); o = Image.new('RGB', (W, H), BG); o.paste(im, ((W - im.width) // 2, H - round(.03 * H) - im.height), im); return o
def master(f, H, W, S, ht):
    im = Image.open(P / f'references_hd/{f}.png').convert('RGB'); a = np.asarray(im).astype(int); m = np.abs(a - a[4:12, 4:12].reshape(-1, 3).mean(0)).sum(-1) > 60; y = np.nonzero(m.sum(1) > 6)[0]; x = np.nonzero(m.sum(0) > 6)[0]; q = ht * H / S / (y[-1] - y[0]); im = im.resize((round(im.width * q), round(im.height * q)), Image.LANCZOS); o = Image.new('RGB', (W, H), im.getpixel((3, 3))); o.paste(im, (W // 2 - round((x[0] + x[-1]) / 2 * q), H - round(.03 * H) - round(y[-1] * q))); return o
def save(rows, n): w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows])).save(O / n); print(O / n)
X0 = fig('Standing', 0); ht = float(X0[:nv, 2].max()); hn = crop('sta0').height; at0 = lambda c, f, S: (d[c + '|p'][f, 0, 0], d[c + '|p'][f, 0, 1] * .5, S * .47)
if 'turn' in which:
    H, W, S = 1000, 660, 1.80; k = ht / S * H / hn; A = ((0, 'front'), (-35, 'three-quarter'), (-90, 'her right'), (180, 'back')); V_ = ((0, 'front'), (45, 'her left front'), (90, 'her left'), (180, 'back')); rows = []
    A = ((0, 'front'), (-45, 'half right'), (-90, 'her right'), (-135, 'back right'), (180, 'back')); rows.append(np.concatenate([lab(native(f'sta{v}', H, W, k), f'native sta{v}') for v in range(5)], 1))
    for cl in (False, True): rows.append(np.concatenate([lab(shot(X0, a, (0, 0, S * .47), S, H, W, clay=cl), f'Standing, game mesh, {"flat clay" if cl else "preview colours"}, {t}') for a, t in A], 1))
    rows.append(np.concatenate([lab(master(f, H, W, S, ht), 'master ' + f[3:]) for f in ('01_front', '00_three_quarter', '03_left', '04_right')] + [lab(shot(X0, 90, (0, 0, S * .47), S, H, W), 'Standing, her left')], 1)); save(rows, '1_turnaround.png')
if 'detail' in which:
    m = Mesh()
    for n in ('suit', 'hair'): m.p |= Mesh.load(P / f'work/{n}.npz').p
    v, f, c = m.tris(); g_ = np.tile([.62, .60, .57], (len(c), 1)); save([np.concatenate([lab(u8(view(v, f, g_, a, 0, (0, -.03, z), S, 1100, wh=wh, light=(.8, .6, .55))), f'detailed mesh, {t}') for a, t in ((0, 'front'), (-40, 'three-quarter'), (90, 'her left'), (180, 'back'))], 1) for z, S, wh in ((.83, 1.76, .72), (1.02, .72, .72))], '1b_detailed_mesh.png')
if 'head' in which:
    R = 860; z = 1.545; rows = [np.concatenate([lab(onbg(crop(n)).crop((0, 0, crop(n).width, 62)).resize((round(crop(n).width * 860 / 62), 860), Image.NEAREST).crop((round(crop(n).width * 430 / 62) + dx - 430, 0, round(crop(n).width * 430 / 62) + dx + 430, 860)), 'native ' + n) for n, dx in (('sta0', 0), ('sta1', 0), ('sta2', -260))], 1), np.concatenate([lab(Image.open(P / f'references_head/{f}.png').convert('RGB').resize((R, R), Image.LANCZOS), 'master ' + f[3:]) for f in ('00_front', '01_three_quarter', '02_left')], 1)]; B = KD != 'Sword'
    for pt, t in ((PT_, 'game mesh LOD0, preview colours'), (None, 'flat clay')): rows.append(np.concatenate([lab(u8(portrait(r.V, F, (CLAY if pt is None else col)[F[:, 0]], a, e, (0, -.02 if a != 90 else .0, z), .36, R, paint=pt)), t + n) for a, e, n in ((0, 0, ', front'), (-38, 3, ', three-quarter'), (90, 0, ', left'))], 1))
    rows.append(np.concatenate([lab(u8(portrait(r.V, F, col[F[:, 0]], a, e, (0, -.02, z), .36, R, paint=PT_)), n) for a, e, n in ((0, 35, '35 degrees from above'), (0, -20, 'from below'), (180, 5, 'back'))], 1)); save(rows, '2_head.png')
    R = 900; k = ht / hn; S = .46; q_ = S / k; h_ = X0[:nv][np.isin(BASE, ('Head',))]; c_ = (h_.min(0) + h_.max(0)) / 2; top = float(X0[:nv][:, 2].max()); at = (float(c_[0]), float(c_[1]) + .02, top - S / 2 + .012); rows = []; nat_ = []      # native and model at one scale, the same views, in the standing pose
    for v in range(5):
        im = onbg(crop(f'sta{v}')); a_ = np.asarray(crop(f'sta{v}'))[2:12, :, 3] > 0; x = np.nonzero(a_.any(0))[0]; xc = (x[0] + x[-1]) / 2; o = Image.new('RGB', (round(q_), round(q_)), BG); o.paste(im, (round(q_ / 2 - xc), round(.012 / k))); nat_.append(lab(o.resize((R, R), Image.NEAREST), f'native sta{v}'))
    rows.append(np.concatenate(nat_, 1))
    for cl in (False, True): rows.append(np.concatenate([lab(shot(X0, a, at, S, R, clay=cl), f'Standing, {t}, the same scale') for a, t in ((0, 'front'), (-45, 'three-quarter'), (-90, 'her right'), (-135, 'back right'), (180, 'back'))], 1))
    save(rows, '2b_head_same_scale.png')
if 'hands' in which:
    R = 640; rows = []; hs = {k: [j for n, j in ix.items() if n.startswith((f'B_{k}_Hand', f'B_{k}_Finger'))] for k in 'LR'}; HVS = {k: np.nonzero((r.W[:, hs[k]].sum(1) > .5) & (BASE == 'Glove'))[0] for k in 'LR'}
    for c, f, ks in (('Standing', 0, 'RL'), ('Attack', BLOW, 'RL'), ('Cast', 15, 'RL'), ('Walking', 6, 'RL'), ('Jog', 4, 'RL'), ('Dead', 0, 'RL')):
        X = fig(c, f); cc = []
        for k in ks: q = X[HVS[k]]; at = (q.min(0) + q.max(0)) / 2; s = 1 if k == 'L' else -1; sel = np.char.startswith(KD, 'Glove') | (KD == 'Sword') | (KD == 'Cord'); cc += [lab(shot(X, a, at, .30, R, el=e, sel=sel), f'{c} {f}, {"left" if k == "L" else "right"} hand, {t}') for a, e, t in ((0, 5, 'front'), (s * 80, 10, 'outside'), (s * -100, 10, 'inside'))]
        rows.append(np.concatenate(cc, 1))
    save(rows, '3_hands.png')
if 'attack' in which:
    H, W, S = 620, 470, 2.25; k = ht / S * H / hn; fr = (0, 5, 9, 12, 15, 16, 17, 18, 21, 26, 34, 40); rows = [np.concatenate([lab(native(f'at{q}0', H, W * 2, k), f'native at{q}0') for q in 'abcdef'], 1)]
    for a, t in ((0, 'front'), (90, 'her left'), (-90, 'her right'), (-35, 'three-quarter')): rows.append(np.concatenate([lab(shot(fig('Attack', f), a, (0, -.25 * (abs(a) == 90), S * .46), S, H, W), f'Attack {t}, frame {f}, {f / 30:.2f} s' + (' BLOW' if f == BLOW else '')) for f in fr], 1))
    save(rows, '4_attack.png'); fr = (0, 4, 8, 11, 13, 15, 17, 20, 23, 27, 31, 35); rows = []
    for a, t in ((0, 'front'), (90, 'her left'), (-90, 'her right'), (-35, 'three-quarter')): rows.append(np.concatenate([lab(shot(fig('Cast', f), a, (0, -.25 * (abs(a) == 90), S * .46), S, H, W), f'Cast (proposal) {t}, frame {f}, {f / 30:.2f} s' + (' RELEASE' if f == 15 else '')) for f in fr], 1))
    save(rows, '4c_cast_proposal.png')
if 'victim' in which:
    R = 820; rows = []
    for c, fr, bl in (('Attack', (15, 16, 17, 18, 19), BLOW), ('Cast', (9, 12, 15, 18, 21), 15)): rows.append(np.concatenate([lab(u8(view(X, drawn(X, G, ALL_, 0, 5, (0, 0, 1.05), 2.2), col, 0, 5, (0, 0, 1.05), 1.8, R, wh=1., cull=True, persp=2.2, paint=PT_, rest=REST, light=LIGHT)), f'{c} from the victim, two metres in front, frame {f}' + (' BLOW' if f == bl else '')) for f in fr for X in (fig(c, f),)], 1))
    save(rows, '4b_from_victim.png')
if 'traj' in which:
    c = 'Attack'; p = d[c + '|p']; KR, Kp = d[c + '|KR'], d[c + '|Kp']; n = len(p); tip = Kp + KR[:, :, 2] * SW.V[:, 2].max(); hd = p[:, ix['B_R_Finger31']]; at = np.array([0, -.45, 1.05]); S, H = 2.9, 1000; k = H / S; X = fig(c, BLOW); cells = []
    for az, el, nm in ((0, 0, 'front'), (90, 0, 'her left side'), (0, 89.9, 'from above')):
        im = Image.fromarray(shot(X, az, at, S, H, el=el)); g = ImageDraw.Draw(im); a_, e_ = math.radians(az), math.radians(el); dd = np.array([math.sin(a_) * math.cos(e_), -math.cos(a_) * math.cos(e_), math.sin(e_)]); rr = np.array([math.cos(a_), math.sin(a_), 0]); uu = np.cross(dd, rr); q = lambda a: (H / 2 + (a - at) @ rr * k, H / 2 - (a - at) @ uu * k)
        for h, cl in ((hd, (255, 110, 90)), (tip, (120, 255, 140))):
            g.line([q(a) for a in h], fill=cl, width=3)
            for f in range(n): x, y = q(h[f]); e = 9 if f == BLOW else 4; g.ellipse([x - e, y - e, x + e, y + e], fill=(255, 255, 90) if f == BLOW else cl); f % 2 == 0 and g.text((x + 6, y - 6), str(f), fill=(255, 255, 255))
        g.text((8, 6), f'Attack {nm}: red knuckles, green point of the sword; body at the blow, frame {BLOW}', fill=(255, 235, 140)); cells.append(np.asarray(im))
    save([np.concatenate(cells, 1)], '5_attack_path.png')
def strip(c, n, views, H, W, S, nat=None, step=None):
    N = len(d[c + '|R']) - 1; fr = [round(i * N / n) for i in range(n)] if c in ('Walking', 'Jog', 'Sprint') else np.unique(np.linspace(0, N, n).round().astype(int)).tolist(); rows = []; k = ht / S * H / hn
    if nat: rows.append(np.concatenate([lab(native(x, H, W * n // len(nat), k), 'native ' + x) for x in nat], 1))
    for a, t in views: rows.append(np.concatenate([lab(shot(fig(c, f), a, at0(c, f, S), S, H, W), f'{c} {t}, {f}/{N}') for f in fr], 1))
    return rows
V3 = ((0, 'front'), (90, 'her left'), (-90, 'her right'), (180, 'back'))
if 'gaits' in which:
    save(strip('Walking', 12, V3, 460, 330, 1.95, [f'wa{q}{v}' for v in (0, 2) for q in 'abcdef']), '6_walk.png'); save(strip('Jog', 9, V3, 460, 370, 1.95) + strip('Sprint', 9, V3[:3], 460, 370, 1.95), '7_runs.png')
if 'small' in which: save(strip('Hit', 10, V3[:2], 480, 390, 1.95, [f'wi{q}0' for q in 'bcdef']) + strip('Fidget', 10, V3[:2], 480, 390, 1.95, [f'fi{q}0' for q in 'bcdef']), '8_hit_fidget.png')
if 'death' in which:
    save(strip('Death', 12, V3, 480, 480, 2.05, [f'de{q}0' for q in 'abcdef']), '9_death.png'); H = 760; X = fig('Dead', 0); at = (0, -.25, .30); save([np.concatenate([lab(native('def0', H, 1000, ht / 1.7 * H / hn), 'native def0')] + [lab(shot(X, a, at, 1.7, H, 1000, el=e), f'dead, {t}') for a, e, t in ((0, 10, 'front'), (0, 60, 'from above'))], 1), np.concatenate([lab(shot(X, a, at, 1.7, H, 1000, el=e), f'dead, {t}') for a, e, t in ((90, 5, 'her left'), (-90, 5, 'her right'), (180, 25, 'back'))], 1)], '9b_dead.png')
def turned(c, f, yaw, pit):
    J_ = (ix['B_Neck'], ix['B_Head']); R_ = d[c + '|R'][f].copy(); p_ = d[c + '|p'][f].copy(); M = rz(math.radians(yaw / 2))[0] @ rx(math.radians(pit / 2))[0]
    for j in J_: K_ = [k for k in kin(NM[j]) if k != j]; R_[[j] + K_] = M @ R_[[j] + K_]; p_[K_] = p_[j] + (p_[K_] - p_[j]) @ M.T
    return np.vstack([r.skin(R_[None], p_[None])[0], KX @ d[c + '|KR'][f].T + d[c + '|Kp'][f]]), p_
if 'look' in which:
    import gates as GT
    R = 480; rows = []; HI = GT.vv('Hair', 'Locks'); BCF = GT.fc('Body', 'Cuirass')
    for c, f in (('Standing', 0), ('Walking', 6), ('Attack', BLOW), ('Fidget', 30)):
        row = []; base = GT.dep(fig(c, f)[:nv], fig(c, f)[HI], BCF, .04), GT.dep(fig(c, f)[:nv], fig(c, f)[HI], GT.PADF, .03)
        for yaw, pit in ((60, 0), (-60, 0), (60, 35), (-60, 35), (60, -35), (-60, -35)):
            X, p_ = turned(c, f, yaw, pit); e = [round(1e3 * float((GT.dep(X[:nv], X[HI], q, l) - b).max()), 1) for q, l, b in ((BCF, .04, base[0]), (GT.PADF, .03, base[1]))]; print('look', c, f, 'yaw', yaw, 'pitch', pit, 'hair deeper mm: body', e[0], 'plates', e[1]); at = p_[ix['B_Head']] + [0, 0, -.03]; row += [lab(shot(X, 0, at, .72, R, el=4), f'{c} {f}: turn {yaw}, nod {pit}'), lab(shot(X, 180, at, .72, R, el=10), 'from behind')]
        rows.append(np.concatenate(row, 1))
    save(rows, '10_look_corners.png')
if 'cull' in which:
    H, W, S = 760, 760, 1.9; rows = []
    for c, f in (('Standing', 0), ('Attack', BLOW), ('Death', 24), ('Sprint', 3)): X = fig(c, f); at = at0(c, f, S); rows.append(np.concatenate([lab(shot(X, a, at, S, H, W, el=e, magenta=True), f'{c} {f}: faces seen from behind are magenta') for a, e in ((0, 0), (0, 50), (90, 0), (180, 0), (-90, 0), (150, -20))], 1))
    save(rows, '11_back_faces.png')
if 'sizes' in which:
    row = []
    for px in (96, 200):
        for c, f, a in (('Standing', 0, 0), ('Standing', 0, 90), ('Walking', 6, 60), ('Attack', 11, 0), ('Attack', BLOW, 60), ('Cast', 15, 60)): X = fig(c, f); at = (d[c + '|p'][f, 0, 0], d[c + '|p'][f, 0, 1] - .1, .95); im = view(X, drawn(X, G, ALL_, a, 0, at), col, a, 0, at, 2.1, px, wh=1.0, cull=True, paint=PT_, rest=REST); b = view(X, G, (0, 0, 0), a, 0, at, 2.1, px, wh=1.0, bg=(.8, .8, .8), light=(0, 0, 0)); row.append(lab(Image.fromarray(np.concatenate([u8(im), u8(b)])).resize((400, 800), Image.NEAREST), f'{c} {f}, {px} px'))
    n = len(row) // 2; save([np.concatenate(row[:n], 1), np.concatenate(row[n:], 1)], '12_sizes.png')
