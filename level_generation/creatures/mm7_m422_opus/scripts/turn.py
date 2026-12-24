"""STOP A sheets, no Blender: review/stopA_turn.png (master above, clay of the game mesh below: front, left, back, three-quarter), stopA_head.png (head master,
detailed mesh, game mesh) and stopA_hands.png (both hands, posed, from four sides). The game mesh stands in the first frame of Standing with the staff."""
from pathlib import Path; import numpy as np; import fast; from pose import Fig; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; G = Fig(); CL = np.array([.52, .50, .47])
def crop(f, h):
    im = Image.open(P / f).convert('RGB'); a = np.asarray(im).astype(int); bg = np.median(np.concatenate([a[:8].reshape(-1, 3), a[:, :8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]), 0); m = np.abs(a - bg).sum(2) > 60; ys, xs = np.flatnonzero(m.sum(1) > 3), np.flatnonzero(m.sum(0) > 3); im = im.crop((max(xs[0] - 12, 0), max(ys[0] - 12, 0), xs[-1] + 12, ys[-1] + 12)); return np.asarray(im.resize((round(im.width * h / im.height), h), Image.LANCZOS)) / 255
def pad(a, w): d = max(0, w - a.shape[1]); a = a[:, -d // 2 if False else 0:]; c = np.tile(a[2, 2], (a.shape[0], w, 1)); x = max(0, (w - a.shape[1]) // 2); b = a[:, :w]; c[:, x:x + b.shape[1]] = b; return c
def note(im, t): q = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')); ImageDraw.Draw(q).text((10, 8), t, fill=(255, 255, 255)); return np.asarray(q) / 255
X, F, C, _ = G.at('Standing', 0); V = np.vstack([G.V, G.sv + [9, 0, 0]]); H = 1100; W = 860; top, bot = [], []
for f, az, t in (('01_front', 0, 'front'), ('03_left', 90, 'his left side'), ('02_back', 180, 'back'), ('00_three_quarter', -38, 'three-quarter')): top.append(note(pad(crop(f'references_hd/{f}.png', H), W), 'master, ' + t)); bot.append(note(pad(fast.draw(X, F, np.tile(CL, (len(F), 1)), az, 4, [0, -.05, 1.13], 2.42, H), W), 'game mesh, clay, ' + t))
fast.save([top, bot], str(P / 'review/stopA_turn.png'))
L = np.load(P / 'work/high.npz'); hv, hf, hc, o = [], [], [], 0
for n in sorted({k[:-2] for k in L.files if k.endswith('|v')}):
    if n.split('.')[0] in ('Skin', 'Hair', 'Beard', 'Brow', 'Eye', 'Braid', 'Ring', 'Tassel', 'Collar', 'Collar_rim', 'Roll', 'Mantle', 'Mantle_rim'):
        v, f = L[n + '|v'], L[n + '|f']; hv.append(v); hf.append(f[:, :3] + o); hc.append(L[n + '|c'][:len(f)] if len(L[n + '|c']) == len(f) else np.tile(L[n + '|c'][0], (len(f), 1))); o += len(v)
hv, hf, hc = np.vstack(hv), np.vstack(hf), np.vstack(hc); rows = [[note(pad(crop(f'references_head/{f}.png', 900), 900), 'head master') for f in ('01_front', '00_three_quarter', '02_profile')]]
for t, a, b, c in (('detailed mesh', hv, hf, hc), ('game mesh', G.V, G.F, G.col)): rows.append([note(fast.draw(a, b, c, az, 2, [0, -.10, 1.64], .60, 900), t) for az in (0, 40, 90)])
fast.save(rows, str(P / 'review/stopA_head.png')); rows = []; K = np.array([0 if p.startswith('Belt') else 1 for p in np.r_[G.fp, ['Staff'] * len(G.sf)]], bool)
for n, t in (('B_L_Hand', 'left hand on the staff'), ('B_R_Hand', 'free right hand')): j = G.ix[n]; at = G.c['Standing|p'][0][j] + (G.c['Standing|R'][0][j] @ [-.06, 0, 0]); rows.append([note(fast.draw(X, F, C, az, el, at, .30, 640), t) for az, el in ((0, 0), (90 if 'L' in n else -90, 0), (45 if 'L' in n else -45, 30), (-60 if 'L' in n else 60, 5))])
fast.save(rows, str(P / 'review/stopA_hands.png'))
