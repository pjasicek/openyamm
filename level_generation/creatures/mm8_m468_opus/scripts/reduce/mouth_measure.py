"""mouth_measure.py <film tag> <model.glb> [out.png] : light tooth pixels and mean brightness inside the lip oval of LOD0 (projected with the pose and the camera of film.py) for 0:550 against 1:550 and 1:220 against 2:220; every number is the sum over the views filmed. Teeth: lighter than half way between the lining and LOD0's ivory and not blue."""
import sys, math; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent)]
import numpy as np, yaml; from PIL import Image, ImageDraw; from glblib import Glb; from chars import CH, SPOT; import mouth as MO, src as S0
c = CH['mm8_m468']; D = Path(c['dir']) / 'work/reduce/film' / sys.argv[1]; g = Glb(sys.argv[2]); _, X0, Y0, Z0 = SPOT['mm8']; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
O = MO.oval(18); W, _ = MO.wts(O, MO.skin, MO.TS); jn = [g.d['nodes'][j]['name'] for j in g.d['skins'][0]['joints']]; W = W[:, [S0.NM.index(n) for n in jn]]; shots = {s['name']: s for s in yaml.safe_load((D / 'tour.yml').read_text())['shots']}; PX = [(p, (0, 1) if p > 400 else (1, 2) if p > 150 else (2, 3)) for p in sorted({int(n.split('_')[1]) for n in shots if '_' in n}, reverse=True)]; F = 450 / math.tan(math.radians(30)); rows = {}; tiles = {}
for k, (name, (mom, turn, tier, dead)) in enumerate(c['views'].items()):
    if f'{name}_{PX[0][0]}_L{PX[0][1][0]}' not in shots: continue
    psi = math.radians(-90 + turn); fw = np.array([math.cos(psi), math.sin(psi), 0]); A = np.stack([np.array([-fw[1], fw[0], 0]), [0, 0, 1], fw], 1) * c['scale']; S, _ = g.pose(g.frame(*c['moments'][mom])); Y = np.einsum('vk,kab,vb->va', W, S[:, :3], np.c_[O @ C.T, np.ones(len(O))]) @ A.T + [X0 + 320 * k, Y0, Z0]
    for px, ls in PX:
        for l in ls:
            s = shots[f'{name}_{px}_L{l}']; eye = np.array(s['position']) + [0, 0, 176]; p = s['pitch']; f = np.array([0, math.cos(p), math.sin(p)]); u = np.array([0, -math.sin(p), math.cos(p)]); q = Y - eye; z = q @ f; hh = round(px * .62); xy = np.c_[hh + F * q[:, 0] / z, hh - F * (q @ u) / z]
            im = np.asarray(Image.open(D / f'{name}_{px}_L{l}.png').convert('RGB'), 'f4'); m = Image.new('L', (8 * hh, 8 * hh)); ImageDraw.Draw(m).polygon([tuple(t) for t in xy * 4], fill=255); m = np.asarray(m.resize((2 * hh, 2 * hh), Image.BOX), 'f4') / 255; nrm = np.cross(Y[6] - Y[0], Y[12] - Y[0]); lum = im @ [.2126, .7152, .0722]; warm = im[..., 0] - im[..., 2]; t = np.clip((lum - 40) / 50, 0, 1) * (warm > 2)
            rows[name, px, l] = (float((t * m).sum()), float((lum * m).sum() / m.sum()), float(m.sum())); x0, y0 = xy.mean(0); h = 40 if px > 400 else 16 if px > 150 else 8; tiles[name, px, l] = Image.fromarray(im.astype('u1')).crop((int(x0) - h, int(y0) - h, int(x0) + h, int(y0) + h)).resize((320, 320), Image.NEAREST)
for a, b in dict.fromkeys(l for _, l in PX):
    ps = [p for p, l in PX if l == (a, b)]
    for n in [*dict.fromkeys(k[0] for k in rows), 'all']:
        q = np.array([[rows[k, p, l][:2] for l in (a, b)] for p in ps for k in ([n] if n != 'all' else dict.fromkeys(k_[0] for k_ in rows))]); m = q.mean(0); print(f'{ps} px {n}: teeth L{a} {m[0, 0]:.1f} px, L{b} {m[1, 0]:.1f} = {100 * m[1, 0] / max(m[0, 0], .1):.0f} %; brightness {m[0, 1]:.0f}, {m[1, 1]:.0f} = {100 * m[1, 1] / m[0, 1]:.0f} %')
if len(sys.argv) > 3:
    ns = list(dict.fromkeys(k[0] for k in rows)); im = Image.new('RGB', (324 * len(ns), 324 * 6)); d = ImageDraw.Draw(im)
    for i, n in enumerate(ns):
        for j, (px, l) in enumerate([k for k in ((550, 0), (550, 1), (220, 1), (220, 2), (88, 2), (88, 3)) if (n, *k) in tiles]): im.paste(tiles[n, px, l], (324 * i, 324 * j)); d.text((324 * i + 5, 324 * j + 5), f'{n} {px} px LOD{l}', fill=(255, 255, 0))
    im.save(sys.argv[3])
