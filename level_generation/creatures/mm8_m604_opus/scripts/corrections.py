"""corrections.py: the twelve points of the review of STOP A, each as sprite | before (STOP A) | now -> review/stopB/0_corrections.png"""
from geo import *
import rt, strip
from PIL import Image, ImageDraw
NAT = Image.open(P / 'work/tmp/nat.png'); S0 = P / 'work/stopA_state'; H = 330; r0, r1 = rt.Rig('work/stopA_state/rig.npz'), rt.Rig('work/rig.npz'); d0, d1 = np.load(S0 / 'clips.npz'), np.load(P / 'work/clips.npz')
def spr(x0, y0, x1, y1): im = NAT.crop([round(k * 2.813) for k in (x0, y0, x1, y1)]); return im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)
def game(r, d, c, f, az, el, at, size, wh=1., follow=None): X, F, C = strip.scene(r, d, c, np.array([f])); q = d[c + '|p'][f, r.ix[follow]] + np.asarray(at) if follow else np.asarray(at, float); return Image.fromarray((np.clip(view(X[0], F, C, az, el, q, size, H, wh=wh, cull=True), 0, 1) * 255).astype('u1'))
def high(dr, az, el, at, size, wh=1.):
    V, F, C, o = [], [], [], 0
    for n in ('skin', 'head', 'gear_hi'):
        for k, (v, f, c) in Mesh.load(dr / f'{n}.npz').p.items(): t = tri(f); V.append(v); F.append(t + o); o += len(v); C.append(np.load(dr / 'skin_w.npz')['col'] if n == 'skin' else np.tile(c, (len(t), 1)))
    return Image.fromarray((np.clip(view(np.vstack(V), np.vstack(F), np.vstack(C), az, el, at, size, H, wh=wh), 0, 1) * 255).astype('u1'))
def pair(*a, **k): return [game(r0, d0, *a, **k)], [game(r1, d1, *a, **k)]
def seq(c, fr, *a, **k): return [game(r0, d0, c, f, *a, **k) for f in fr], [game(r1, d1, c, f, *a, **k) for f in fr]
W0 = P / 'work'; hi = lambda *a, **k: ([high(S0, *a, **k)], [high(W0, *a, **k)]); add = lambda a, b: (a[0] + b[0], a[1] + b[1])
rows = [('1 eyes: blank, deep, brow falls to the nose', [spr(103, 2368, 168, 2432)], add(hi(0, 0, (0, -.2, 1.86), .36), add(hi(-38, 0, (0, -.2, 1.86), .36), pair('Standing', 0, 0, 0, (0, 0, .02), .40, follow='B_Head')))),
 ('2 mantle: stiff torn cloth that stands off', [spr(20, 2160, 138, 2240), spr(437, 2160, 540, 2240)], add(seq('Standing', (0,), 0, 0, (0, 0, -.12), 1.05, 1.35, 'B_Neck'), seq('Standing', (0,), 140, 0, (0, 0, -.12), 1.05, 1.35, 'B_Neck'))),
 ('3 knee guards', [spr(75, 735, 150, 800)], add(pair('Standing', 0, -90, 0, (0, 0, .0), .60, follow='B_R_KneeGuard'), hi(-60, 0, (-.15, 0, .54), .44))),
 ('4 belt close to the back, ankles, ring', [spr(30, 640, 140, 845)], add(pair('Standing', 0, -90, 0, (0, 0, .05), .62, follow='B_Pelvis'), pair('Standing', 0, -90, 0, (0, 0, .06), .55, follow='B_R_Foot'))),
 ('5 loose ends', [spr(100, 2230, 140, 2300)], add(pair('Standing', 0, 0, 0, (0, 0, .1), .62, follow='B_L_Hand'), pair('Standing', 0, 0, 0, (0, 0, 1.05), 2.05, .8))),
 ('6 hands and feet without hatch', [spr(0, 805, 180, 847)], add(hi(35, 20, (.70, -.06, 1.12), .36), hi(0, 45, (-.2, -.08, .03), .40))),
 ('7 hair in the blow (34, 37)', [spr(0, 850, 150, 960)], seq('Attack', (34, 37), -90, 0, (0, 0, 0), 1.0, 1., 'B_Head')),
 ('8 body in the blow (18, 24, 29)', [spr(323, 495, 490, 847), spr(0, 850, 148, 1138)], seq('Attack', (18, 24, 29), -90, 0, (0, -.2, 1.05), 2.6, .8)),
 ('9 no stops: 14 to 22, 32 to 38', [], seq('Attack', (14, 18, 22, 32, 35, 38), -35, 5, (0, -.2, 1.15), 2.9, .62)),
 ('10 mantle and jaw (10, 12)', [spr(170, 5, 345, 145)], seq('Attack', (10, 12), 15, 10, (0, 0, .0), .85, 1., 'B_Neck')),
 ('11 Jog 5, 13, 16, Sprint 5', [spr(0, 1720, 143, 1932)], add(seq('Jog', (5, 13, 16), -90, 0, (0, -.05, 1.0), 2.1, .75), seq('Sprint', (5,), -90, 0, (0, -.2, .95), 2.1, .85))),
 ('12 corpse', [spr(0, 1662, 208, 1718)], add(pair('Dead', 0, -90, 2, (0, .5, .3), 1.0, 2.2), pair('Dead', 0, 0, 40, (0, .5, .1), 1.7, .8)))]
out = []
for t, s, (a, b) in rows:
    cells = s + a + b; w = sum(c.width for c in cells) + 24; im = Image.new('RGB', (w, H + 18), (12, 12, 14)); x = 0; g = ImageDraw.Draw(im)
    for lab, cs in (('sprite', s), ('STOP A', a), ('now', b)):
        if not cs: continue
        g.text((x + 4, 3), f'{t} - {lab}' if lab == ('sprite' if s else 'STOP A') else lab, fill=(255, 235, 140))
        for c in cs: im.paste(c, (x, 18)); x += c.width
        x += 12
    out.append(im)
W = max(i.width for i in out); half = [out[:6], out[6:]]; P2 = P / 'review/stopB'
for k, g_ in enumerate(half): W = max(i.width for i in g_); o = Image.new('RGB', (W, len(g_) * (H + 18)), (12, 12, 14)); [o.paste(i, (0, j * (H + 18))) for j, i in enumerate(g_)]; o.save(P / f'work/tmp/cor{k}.png'); print(o.size)
a, b = (Image.open(P / f'work/tmp/cor{k}.png') for k in (0, 1)); o = Image.new('RGB', (max(a.width, b.width), a.height + b.height), (12, 12, 14)); o.paste(a, (0, 0)); o.paste(b, (0, a.height)); o.save(P2 / '0_corrections.png')
