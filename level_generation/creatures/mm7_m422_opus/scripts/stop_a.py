"""The STOP A sheets in review/stop_a/: turnaround beside the masters and the sprite, head, hands, clips, face from 1 m beside finished characters, small silhouettes."""
import os, sys; from pathlib import Path; import numpy as np; import fast; from pose import Fig; from glbfig import GlbFig; from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; D = P / 'review' / os.environ.get('OUT', 'stop_a2'); D.mkdir(exist_ok=True); M = P.parent / 'mm7_m422_claude'; G = Fig(); CL = np.array([.45, .43, .40]); g22 = lambda im: im
def pic(path, h, w=None):
    im = Image.open(path).convert('RGB'); s = h / im.height; im = im.resize((round(im.width * s), h), Image.LANCZOS); w = w or im.width; o = Image.new('RGB', (w, h), (90, 96, 104)); o.paste(im, ((w - im.width) // 2, 0)); return np.asarray(o) / 255
def shot(az, el, at, size, res, clip='Standing', f=0, clay=False, persp=None, look=None): X, F, c, _ = G.at(clip, f, look); return fast.draw(X, F, np.tile(CL, (len(F), 1)) if clay else c, az, el, at, size, res, persp=persp)
hd = {x: sorted((M / 'references_hd').glob(f'*{x}*.png')) for x in ('front', 'left', 'back', 'three', 'quarter')}; want = sys.argv[1:]
def do(n): return not want or n in want
if do('turn'):
    B = (0, 0, .87); q = [hd['front'], hd['left'], hd['back'], hd['three'] or hd['quarter']]; fast.save([[pic(x[0], 760, 760) for x in q], [shot(a, 3, B, 1.95, 760) for a in (0, 90, 180, 35)], [shot(a, 3, B, 1.95, 760, clay=True) for a in (0, 90, 180, 35)]], str(D / 'turnaround.png'))
if do('head'):
    h = G.c['Standing|p'][0, G.ix['B_Head']] + [0, -.03, .07]; HM = sorted((M / 'references_head').glob('*.png')); fast.save([[shot(a, 0, h, .42, 900) for a in (0, 35, 90)], [shot(a, 0, h, .42, 900, clay=True) for a in (0, 35, 90)]], str(D / 'head.png')); f0 = [x for x in HM if 'front' in x.name] or HM; fast.save([[pic(f0[0], 900), shot(0, 0, h, .34, 900), shot(0, 0, h, .34, 900, clay=True)]], str(D / 'head_beside_master.png'))
if do('hands'):
    r = []
    for o in 'LR': k = 1 if o == 'L' else -1; at = G.c['Standing|p'][0, G.ix[f'B_{o}_Finger31']] + [0, 0, .03]; r.append([shot(a * k, e, at, .30, 640) for a, e in ((90, 5), (0, 5), (180, 5), (35, 50))])
    fast.save(r, str(D / 'hands.png'))
if do('strips'):
    A = (0, -.15, .92)
    for n, fr, size, at in (('Attack', (0, 6, 10, 14, 17, 20, 22, 26, 32, 38), 2.3, A), ('Death', (0, 14, 22, 28, 33, 38, 44, 50, 60, 72), 2.5, (0, .35, .8)), ('Walking', range(0, 27, 3), 2.0, (0, 0, .88)), ('Jog', range(0, 21, 2), 2.0, (0, 0, .88)), ('Sprint', range(0, 17, 2), 2.0, (0, 0, .88)), ('Hit', range(0, 25, 3), 2.1, (0, 0, .88)), ('Fidget', range(0, 85, 10), 2.1, (0, 0, .88))): fast.save([[shot(a, 5, at, size, 360, n, f) for f in fr] for a in (90, 0, 145)], str(D / f'clip_{n}.png'))
if do('party'):
    r = []; W = R / 'assets_source/worlds/mm7/models'; eye = 1.5
    for m in ('mm7_m406.glb', 'mm7_m274.glb'):
        O = GlbFig(W / m); X, F, c = O.at('Standing', 0); hn = [i for i, q in enumerate(O.sk['joints']) if 'head' in O.d['nodes'][q]['name'].lower()][0]; q = O.joints('Standing', 0)[hn, :3, 3]; at = np.array([q[0], -q[2] - .03, q[1] + .06]); r.append(fast.draw(X, F, c, 0, 0, at, .42, 800, persp=1.0))
    h = G.c['Standing|p'][0, G.ix['B_Head']] + [0, -.03, .06]; fast.save([[r[0], shot(0, 0, h, .42, 800, persp=1.), shot(25, 0, h, .42, 800, persp=1.), r[1]]], str(D / 'face_1m.png'))
if do('small'):
    O = GlbFig(R / 'assets_source/worlds/mm7/models/mm7_m422.glb'); rows = []
    for px in (200, 96):
        k = 200 // px; up = lambda im: np.kron(im, np.ones((k, k, 1))) if k > 1 else im; t = [(0, 'Standing', 0), (35, 'Standing', 0), (90, 'Standing', 0), (180, 'Standing', 0), (35, 'Attack', 14), (35, 'Attack', 22), (90, 'Jog', 5)]; row = [up(shot(a, 4, (0, -.1, .92), 2.2, px, c, f)) for a, c, f in t] + [up(fast.draw(*O.at('Standing', 0)[:3], a, 4, (0, -.1, .92), 2.2, px)) for a in (0, 35)]; row = [np.pad(x, ((0, 200 - x.shape[0]), (0, 200 - x.shape[1]), (0, 0))) for x in row]; rows.append(row)
    fast.save(rows, str(D / 'small.png'))
