"""The STOP A2 pictures from export/clay.glb and, for the detailed mesh, from detail.py: stopa.py [turn head hands attack hit corners knees death stand gait sil]."""
import sys
from glbpics import *
from PIL import Image
S = P / 'review/stopa2'; S.mkdir(parents=True, exist_ok=True); g = G_(); want = sys.argv[1:]; w_ = lambda n: not want or n in want
def pic(f, h, box=None): a = Image.open(f).convert('RGB'); a = a.crop(box) if box else a; return np.asarray(a.resize((round(a.width * h / a.height), h), Image.LANCZOS))
F = lambda n: n / 30
shot.COL.update(plate1=(.13, .14, .15), legsteel=(.12, .13, .14))      # steel darker than the clay of the workshop, or the relief drowns in white
def sprites(n=5): return [np.asarray(x) for x in (lambda a: [a.crop((round(a.width * k / n), 0, round(a.width * (k + 1) / n), a.height)) for k in range(n)])(Image.open(P / 'review/lead_native/m456_stand.png').convert('RGB'))]
def eye(ms, e, look, fov, w=960, h=1000, flip=False):      # perspective from the player's eye; flip: the workshop's own meshes
    e, look = np.array(e, float), np.array(look, float); m_ = np.array([-1, 1, 1]) if flip else np.ones(3); e, look = e * m_, look * m_; f = look - e; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); o = []
    for v, fc, m in ms: q = v - e; z = np.maximum(q @ f, .05); o.append((np.c_[(q @ r) / z, z, (q @ u) / z], fc, m))
    a = np.tan(np.radians(fov / 2)); im = shot.small(shot.view(o, (0, -1, 0), box=(-a * w / h, a * w / h, -a, a), h=h * 2, ao=0)); return im[:, ::-1] if flip else im
if any(map(w_, ('turn', 'head', 'hands'))): import detail
dm = lambda: detail.meshes_(detail.CLIPS['Standing|R'][0].astype(float), detail.CLIPS['Standing|p'][0].astype(float))
if w_('turn'):
    k = dict(center=(0, -.05, .93), wide=1.95, h=1800); D5 = ('front', 'qr', 'right', 'qbr', 'back'); a = [g.view('Standing', 0, d, **k) for d in D5]; b = [detail.view('Standing', 0, d, **k) for d in D5]
    fit = lambda x: np.asarray((lambda q: q.crop(((q.width - 900) // 2, 0, (q.width - 900) // 2 + 900, 900)))(Image.fromarray(x).resize((round(x.shape[1] * 900 / x.shape[0]), 900), Image.LANCZOS))); nat = Image.open(P / 'review/lead_native/m456_stand.png').convert('RGB'); nat = nat.resize((4532, round(nat.height * 4532 / nat.width)), Image.LANCZOS); shot.save(shot.vcat([np.asarray(nat), shot.hcat(a), shot.hcat(b)]), S / 'turnaround.png')
if w_('head'):
    k = dict(at='B_Head', off=(0, -.02, .07), wide=.44, h=1400); D4 = ('front', 'q', 'left', 'back'); e, l = (0.05, -1.30, 1.40), (0, -.12, 1.44); shot.save(shot.vcat([shot.hcat([g.view('Standing', 0, d, **k) for d in D4] + [eye(g.pose('Standing', 0), e, l, 30, 700, 700)]), shot.hcat([detail.view('Standing', 0, d, **k) for d in D4] + [eye(dm(), e, l, 30, 700, 700, True)])]), S / 'head.png')
if w_('hands'):
    V5 = lambda k: ((0, -1, .1), (k, -.3, .1), (-k, -.3, .1), (.3 * k, .9, .3), (0, -.3, -1)); shot.save(shot.vcat([shot.hcat([g.view('Standing', 0, d, at=f'B_{s}_Hand', off=(0, -.03, -.03), wide=.30, h=1100) for d in V5(k)]) for s, k in (('L', 1), ('R', -1))]), S / 'hands.png')
    shot.save(shot.vcat([shot.hcat([detail.view('Standing', 0, d, at=f'B_{t}_Hand', off=(0, -.03, -.03), wide=.30, h=1100) for d in V5(k)]) for t, k in (('R', 1), ('L', -1))]), S / 'hands_detail.png')
if w_('close'):                                            # the relief the bake will take over
    import detail; c = lambda at, off, d, w: detail.view('Standing', 0, d, at=at, off=off, wide=w, h=1500); shot.save(shot.vcat([shot.hcat([c('B_Spine1', (0, -.1, .03), 'front', .50), c('B_Pelvis', (0, -.15, .10), 'front', .42), c('B_Spine1', (0, .1, -.05), 'back', .56)]), shot.hcat([c('B_L_Calf', (-.02, 0, .10), 'front', .62), c('B_R_Calf', (0, 0, .10), 'back', .62), c('B_R_UpperArm', (-.03, 0, -.10), 'qr', .46)])]), S / 'relief.png')
if w_('stand'): shot.save(shot.hcat([g.view(c, t, 'q', center=(0, -.05, .93), wide=2.2, h=1500) for c, t in (('Standing', 0), ('Fidget', .6), ('Fidget', 1.2), ('Fidget', 1.55), ('Fidget', 1.9))]), S / 'stand_fidget.png')
if w_('attack'):
    fr = (0, 5, 10, 14, 16, 17, 18, 19, 20, 24, 30, 38); shot.save(shot.vcat([shot.hcat([g.view('Attack', F(f), d, center=(0, -.35, 1.05), wide=2.9, h=900) for f in fr], 4) for d in ('front', 'left', 'top')]), S / 'attack_strip.png')
    ey = 160 / 116.61; shot.save(shot.vcat([shot.hcat([g.persp('Attack', F(f), (0, -2.35, ey), (0, 0, 1.05), 62, 640, 560) for f in r], 4) for r in ((14, 15, 16, 17), (18, 19, 20, 22))]), S / 'attack_player_view.png')
    # the way of the point and of the middle of the blade, from the side and from above, drawn over the hit frame
    tip = np.array([(lambda W: [W[:3, 3] + W[:3, :3] @ [0, 1.074, 0], W[:3, 3]])(g.joints('Attack', F(f))[[g.name[j] for j in g.J].index('Sword')]) for f in range(49)]); o = []
    for d, U, V_ in (('left', lambda q: q[..., 2] * -1, lambda q: q[..., 1]), ('top', lambda q: q[..., 0], lambda q: q[..., 2] * -1), ('front', lambda q: q[..., 0], lambda q: q[..., 1])):
        c = (0, -.35, 1.05) if d != 'top' else (0, -.55, 1.05); im = g.view('Attack', F(18), d, center=c, wide=3.4, h=1800); q = tip; n = im.shape[0]; dd = np.asarray(shot.DIR[d], float); f_ = -dd / np.linalg.norm(dd); r = np.cross(f_, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f_); w3 = np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1); X = ((w3 - c) @ r / 3.4 + .5) * n; Y = (.5 - (w3 - c) @ u / 3.4) * n
        from PIL import ImageDraw; im = Image.fromarray(im); D = ImageDraw.Draw(im)
        for f in range(4, 30): col = (230, 60, 40) if 13 <= f <= 19 else (40, 60, 120); D.line([(X[f, 0], Y[f, 0]), (X[f + 1, 0], Y[f + 1, 0])], fill=col, width=4); D.ellipse([X[f, 0] - 5, Y[f, 0] - 5, X[f, 0] + 5, Y[f, 0] + 5], fill=col); D.text((X[f, 0] + 8, Y[f, 0] - 6), str(f), fill=(0, 0, 0))
        o.append(np.asarray(im))
    shot.save(shot.hcat(o), S / 'attack_trajectory.png')
if w_('hit'): shot.save(shot.vcat([shot.hcat([g.view('Hit', F(f), d, center=(0, 0, 1.05), wide=2.3, h=900) for f in (0, 3, 5, 8, 11, 15, 20, 27)], 4) for d in ('front', 'left')]), S / 'hit_strip.png')
if w_('corners'):
    r = []
    for c, t in (('Standing', 0), ('Walking', F(24)), ('Attack', F(24)), ('Attack', F(12)), ('Fidget', F(40))): r.append(shot.hcat([g.view(c, t, d, turn=q, at='B_Neck', off=(0, 0, .07), wide=.62, h=760) for q, d in (((25, 12), 'qb'), ((-25, 12), 'qbr'), ((0, 12), 'left'), ((25, -12), 'front'), ((-25, -12), 'front'), ((0, -12), 'q'))], 4))
    shot.save(shot.vcat(r), S / 'look_corners.png')
if w_('knees'): shot.save(shot.vcat([shot.hcat([g.view(c, t, d, at='B_Pelvis', off=(0, 0, -.42), wide=1.25, h=1000) for d in ('back', 'qb', 'qbr', 'left')]) for c, t in (('Attack', F(22)), ('Running', F(5)), ('Sprint', F(12)))]), S / 'knees_behind.png')
if w_('death'):
    shot.save(shot.vcat([shot.hcat([g.view('Death', F(f), d, center=(0, .25, .85), wide=2.9, h=900) for f in (0, 6, 12, 18, 24, 32, 40, 48, 63)], 4) for d in ('q', 'left')]), S / 'death_strip.png')
    shot.save(shot.hcat([g.view('Dead', 0, d, at='B_Spine', off=(0, 0, 0), wide=2.5, h=1500) for d in ((.5, -.5, .8), (1, 0, .12), (0, -1, .25), (0, -.1, 1))]), S / 'death_end.png')
if w_('gait'):
    for c, n in (('Walking', 32), ('Running', 20)): shot.save(shot.vcat([shot.hcat([g.view(c, F(n * k / 8), d, center=(0, 0, .95), wide=2.2, h=800) for k in range(8)], 4) for d in ('front', 'left')]), S / f'{c.lower()}_strip.png')
if w_('sil'):
    o = []
    for c, t in (('Standing', 0), ('Walking', .3), ('Attack', F(12)), ('Attack', F(18)), ('Dead', 0)):
        k = shot.view(g.pose(c, t), (.35, -.94, .05), center=(0, -.2, .95), wide=2.6, h=800, ao=8); k = Image.fromarray(k); o.append(np.vstack([np.asarray(k.resize((q, q), Image.LANCZOS).resize((480, 480), Image.NEAREST)) for q in (200, 96)]))
    shot.save(shot.hcat(o), S / 'silhouettes_200_96.png')
