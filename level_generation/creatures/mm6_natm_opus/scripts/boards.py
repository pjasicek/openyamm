"""The pictures for STOP A -> review/stopB/shape/. boards.py [turn head detail hands attack victim path gaits small death looks sizes culled]. All from the skinned game mesh with spear and shield, preview colours; back faces hidden as in the game."""
import sys
from PIL import Image, ImageDraw
from geo import *
import rt
from rast import portrait
from paint import paint as PAINTF
O = P / 'review/stopB/shape'; O.mkdir(parents=True, exist_ok=True); NAT = P.parent / 'mm6_natm/native'; which = sys.argv[1:]
r = rt.Rig('work/rig_cover.npz'); d = np.load(P / 'work/clips.npz'); ix = r.ix; nv = len(r.V); GV, Fs, Cs, KD = [], [r.g['f']], [r.g['col'][r.g['part']]], [r.g['parts'][r.g['part'][r.g['f'][:, 0]]].astype(str)]; o_ = nv
for n in ('Spear', 'Buckler'):
    for k, (v, f, c) in Mesh.load(P / f'work/{n.lower()}.npz').p.items(): f = tri(f); GV.append((n, v)); Fs.append(f + o_); Cs.append(np.tile(c, (len(v), 1))); KD.append(np.full(len(f), n)); o_ += len(v)
F = np.vstack(Fs); col = np.vstack(Cs); KD = np.concatenate(KD); REST = np.vstack([r.V] + [v + [0, 0, 9] for _, v in GV]); PT = PAINTF(KD); CLAY = np.tile([.62, .60, .57], (len(col), 1)); BG = (62, 68, 76); ht = float(r.V[:, 2].max())
def fig(c, f): R, p = d[c + '|R'][f], d[c + '|p'][f]; return np.vstack([r.skin(R[None], p[None])[0]] + [v @ R[ix[n]].T + p[ix[n]] for n, v in GV])
u8 = lambda a: (np.clip(a, 0, 1) * 255).astype('u1')
def lab(im, *t):
    im = im if isinstance(im, Image.Image) else Image.fromarray(im); g = ImageDraw.Draw(im); [g.text((8, 6 + 14 * i), x, fill=(255, 235, 140), stroke_width=1, stroke_fill=(0, 0, 0)) for i, x in enumerate(t)]; return np.asarray(im)
def shot(X, a, at, S, H, W=None, el=0, clay=False, persp=0, sel=None): q = F if sel is None else F[sel]; return u8(view(X, q, CLAY if clay else col, a, el, at, S, H, wh=(W or H) / H, cull=True, persp=persp, paint=None if clay else (PT if sel is None else PAINTF(KD[sel])), rest=None if clay else REST))
def alpha(n): a = np.asarray(Image.open(NAT / f'natm{n}.png').convert('RGBA'))[..., 3] > 0; return np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]
PX = 149.4                                                     # native pixels per metre, measured on the standing sprite
def native(n, H, W, S, base=.03, flip=False):
    """a raw frame at the scale of the model pictures, brightened a little, feet on the same line"""
    im = Image.open(NAT / f'natm{n}.png').convert('RGBA'); y, x = alpha(n); im = im.crop((int(x[0]), int(y[0]), int(x[-1]) + 1, int(y[-1]) + 1)); k = H / S / PX; im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST); a = np.asarray(im).astype(float); a[..., :3] = 255 * (a[..., :3] / 255) ** .72; im = Image.fromarray(a.astype('u1')); im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im; o = Image.new('RGB', (W, H), BG); o.paste(im, ((W - im.width) // 2, H - round(base * H) - im.height), im); return o
def save(rows, n): w = max(x.shape[1] for x in rows); Image.fromarray(np.concatenate([np.pad(x, ((0, 0), (0, w - x.shape[1]), (0, 0))) for x in rows])).save(O / n); print(O / n, flush=True)
go = lambda k: not which or k in which; BLOW = 13; X0 = fig('Standing', 0); mid = lambda S: S * (.5 - .03)
if go('turn'):
    H, W, S = 900, 860, 1.86; A = ((0, 'front'), (-45, 'half right'), (-90, 'his right side'), (-135, 'half back'), (180, 'back')); rows = [np.concatenate([lab(native(f'sta{i}', H, W, S), f'raw sprite natmsta{i}') for i in range(5)], 1)]
    for cl in (False, True): rows.append(np.concatenate([lab(shot(X0, a, (0, 0, mid(S)), S, H, W, clay=cl, el=3), f'Standing, game mesh, {t}' + (', clay' if cl else ', preview colours')) for a, t in A], 1))
    save(rows, '1_turnaround.png')
if go('head'):
    from headfit import old_frame
    import oldtex
    o = np.load(P / 'work/old/old.npz'); ov = old_frame(o['v']); of = tri(o['f']); R = 700; oc = np.tile([.62, .60, .57], (len(of), 1)); sel = np.isin(np.array([x.split('.')[0] for x in KD]), ('Skin', 'Eye')); kd = KD[sel]; nc = np.tile([.62, .60, .57], (int(sel.sum()), 1)); nc[np.char.startswith(kd, 'Eye')] = (.80, .80, .78); at = (0, 0, 1.565); A = ((0, 0, 'front'), (38, 0, 'three-quarter'), (90, 0, 'left'), (180, 0, 'back'), (20, 25, 'from above')); X = np.vstack([r.V, REST[nv:]])
    tex_ = [np.concatenate([lab(u8(portrait(oldtex.OV, oldtex.OF, np.ones((len(oldtex.OF), 3)) * .6, a, e, at, .32, R, paint=oldtex.paint)), 'ACCEPTED with its own texture, ' + t) for a, e, t in A], 1), np.concatenate([lab(u8(portrait(X, F[sel], col[F[sel][:, 0]], a, e, at, .32, R, paint=PAINTF(kd))), 'NEW, preview colours, ' + t) for a, e, t in A], 1)]
    save(tex_ + [np.concatenate([lab(u8(portrait(ov, of, oc, a, e, at, .32, R)), 'ACCEPTED, installed model (x 1.07), ' + t) for a, e, t in A], 1), np.concatenate([lab(u8(portrait(X, F[sel], nc, a, e, at, .32, R)), 'NEW game mesh, ' + t) for a, e, t in A], 1), np.concatenate([lab(u8(portrait(X, F[KD != 'Spear'], col[F[KD != 'Spear'][:, 0]], a, e, at, .32, R, paint=PAINTF(KD[KD != 'Spear']))), 'NEW with collar, preview colours, ' + t) for a, e, t in A], 1)], '2_head.png')
if go('hands'):
    R = 620; rows = []
    for c, f, t in (('Standing', 0, 'Standing'), ('Attack', BLOW, 'the blow'), ('Cast', 15, 'the cast')):
        X = fig(c, f); cc = []
        for k in 'RL':
            v_ = r.W[:, [j for n, j in ix.items() if n.startswith((f'B_{k}_Hand', f'B_{k}_Finger'))]].sum(1) > .5; q = X[:nv][v_]; c0 = (q.min(0) + q.max(0)) / 2; s = 1 if k == 'L' else -1; own = (r.W[:, [j for n, j in ix.items() if n.startswith((f'B_{k}_Hand', f'B_{k}_Finger', f'B_{k}_Fore', f'B_{k}_UpperArm'))]].sum(1) > .5); sel = np.r_[own[r.g['f']].all(1), np.zeros(len(F) - len(r.g['f']), bool)] | (KD == ('Spear' if k == 'R' else 'Buckler'))
            for a, e in (((s * 60, 10), (s * -120, 10)) if k == 'R' else ((-20, 10), (-100, 15))): cc.append(lab(shot(X, a, c0, .30, R, el=e, sel=sel), f'{t}, {"right" if k == "R" else "left"} hand'))
        rows.append(np.concatenate(cc, 1))
    save(rows, '4_hands.png')
if go('attack'):
    H, W, S = 560, 620, 2.35; fr = (0, 4, 7, 10, 13, 17, 24); rows = [np.concatenate([lab(native(f'at{q}0', H, round(W * 7 / 6), S), f'raw sprite natmat{q}0') for q in 'abcdef'], 1)]
    for a, t in ((0, 'front'), (-45, 'half right'), (90, 'his left')): rows.append(np.concatenate([lab(shot(fig('Attack', f), a, (0, -.35 * (a == 90), mid(S)), S, H, W, el=3), f'{t}, frame {f}, {f / 30:.3f} s' + (' BLOW' if f == BLOW else '')) for f in fr], 1))
    save(rows, '5_attack.png')
if go('victim'):                                               # the victim's eye: 1.45 m high, 2.45 m in front
    R = 640; fr = (0, 5, 8, 11, 13, 16); rows = [np.concatenate([lab(shot(fig('Attack', f), 0, (0, -.2, .95), 2.2, R, el=12, persp=2.4), f"victim's eye, frame {f}, {f / 30:.3f} s" + (' BLOW' if f == BLOW else '')) for f in fr], 1), np.concatenate([lab(shot(fig('Attack', f), 0, (0, -.7, .95), 3., R, el=89), 'from above' + (' BLOW' if f == BLOW else '')) for f in fr], 1)]; save(rows, '6_victim.png')
def strip(c, fr, views, H, W, S, at=(0, 0, None), el=3): return [np.concatenate([lab(shot(fig(c, f), a, (at[0], at[1], mid(S) if at[2] is None else at[2]), S, H, W, el=el), f'{c}, {t}, frame {f}') for f in fr], 1) for a, t in views]
if go('gaits'):
    H, W, S = 470, 440, 2.0; rows = []
    for c in ('Walk2', 'Jog', 'Sprint'): n = len(d[c + '|R']) - 1; fr = [round(i * n / 8) for i in range(8)]; rows += strip(c, fr, ((90, 'left'), (0, 'front'), (160, 'back')), H, W, S)
    save(rows, '7_gaits.png')
if go('small'): H, W, S = 470, 440, 2.0; save(strip('Hit', range(0, 16, 2), ((0, 'front'), (90, 'left')), H, W, S) + strip('Fidget', range(0, 80, 10), ((0, 'front'), (-45, 'half right')), H, W, S) + strip('Cast', (0, 5, 9, 12, 15, 19, 24, 34), ((0, 'front'), (-90, 'right')), H, W, S), '8_hit_fidget_cast.png')
if go('death'):
    H, W, S = 470, 640, 2.4; fr = (0, 5, 9, 14, 18, 22, 27, 44); rows = [np.concatenate([lab(native(f'de{q}0', H, W, S), f'raw sprite natmde{q}0') for q in 'abcdef' if (NAT / f'natmde{q}0.png').exists()], 1)]; rows += strip('Death', fr, ((0, 'front'), (90, 'left')), H, W, S, (0, .3, None)); save(rows, '9_death.png')
    X = fig('Dead', 0); H = 900; save([np.concatenate([lab(shot(X, a, (0, .35, .25), 2.4, H, el=e), 'Dead, ' + t) for a, e, t in ((0, 25, 'front'), (0, 80, 'from above'), (90, 12, 'left'), (-120, 25, 'right behind'))], 1)], '10_dead.png')
if go('sizes'):
    rows = []
    for px in (96, 200): q = [native('sta0', px, round(px * 1.0), 1.86)] + [Image.fromarray(shot(X0, a, (0, 0, mid(1.86)), 1.86, px * 3, px * 3)).resize((px, px), Image.LANCZOS) for a in (0, -45, -90, 180)] + [Image.fromarray(shot(fig(c, f), -20, (0, 0, mid(2.3)), 2.3, px * 3, px * 3)).resize((px, px), Image.LANCZOS) for c, f in (('Attack', 7), ('Attack', 13), ('Walk2', 4), ('Jog', 4))]; rows.append(np.concatenate([np.asarray(x.convert('RGB').resize((x.width * (600 // px), x.height * (600 // px)), Image.NEAREST)) for x in q], 1)[:, :5200])
    save(rows, '12_small_sizes.png')
if go('detail'):                                               # the detailed mesh beside the raw sprite: what the normal map will carry
    m = Mesh(); m.p = {k: (q[0], tri(q[1]), q[2]) for x in ('skin', 'gear_hi') for k, q in Mesh.load(P / f'work/{x}.npz').p.items()}; v, f, c = m.tris(); kd = np.concatenate([np.full(len(q[1]), k) for k, q in m.p.items()]); H, W, S = 1100, 900, 1.86; A = ((0, 'front'), (-45, 'half right'), (-90, 'his right side'), (180, 'back')); pt = PAINTF(kd); g = np.tile([.62, .60, .57], (len(c), 1)); sh = lambda a, at, S, H, W, cl, el=3: u8(view(v, f, g if cl else c, a, el, at, S, H, wh=W / H, cull=True, paint=None if cl else pt))
    save([np.concatenate([lab(sh(a, (0, 0, mid(S)), S, H, W, cl), f'detailed mesh, {t}') for a, t in A], 1) for cl in (True, False)] + [np.concatenate([lab(sh(a, (0, 0, z), .62, 900, 900, True, 6), f'detailed mesh, {t}') for a, z, t in ((0, 1.27, 'chest, necklace, collar'), (150, 1.25, 'cape'), (20, .86, 'hip fur, cords, cloth'), (-25, .27, 'leggings'))], 1)], '3_detail.png')
if go('path'):                                                 # the thrust seen from the side and above, one spear per frame
    from PIL import ImageDraw
    S, H, W = 3.2, 900, 1500; rows = []
    for a, e, t in ((90, 0, 'his left side'), (0, 89.9, 'from above')):
        im = Image.fromarray(shot(fig('Attack', BLOW), a, (0, -.7, .8), S, H, W, el=e)); g = ImageDraw.Draw(im); js = ix['Spear']; V = Mesh.load(P / 'work/spear.npz').p; tip = max((q[0] for q in V.values()), key=lambda q: 0 if len(q) == 0 else -q[:, 2].min() if False else np.abs(q[:, 2]).max()); zt = tip[np.abs(tip[:, 2]).argmax()]
        px = lambda X: (W / 2 + ((X[1] + .7) if a == 90 else X[0]) * H / S * (1 if a else 1), H / 2 - ((X[2] - .8) if a == 90 else (X[1] + .7)) * H / S)
        for f in [*(k for k in range(22) if k != BLOW), BLOW]: q = d['Attack|R'][f, js] @ zt + d['Attack|p'][f, js]; x, y = px(q); g.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(255, 90, 60) if f == BLOW else (255, 220, 90)); g.text((x + 6, y - 14), str(f), fill=(255, 255, 255))
        rows.append(lab(im, f'the point of the spear in frames 0 to 21, {t}; red = the blow'))
    save([np.concatenate(rows, 1)], '6b_thrust_path.png')
