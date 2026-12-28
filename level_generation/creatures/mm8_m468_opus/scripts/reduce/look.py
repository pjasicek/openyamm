"""look.py <out.png> <px> <npz ...>: quick clay pictures of LOD0 and the shapes of shape.py side by side, front faces only as the game draws them, parts in false colours. LOOK="Clip:frame:az:el[:x,y,z:size] ..." """
import os, sys; out, px, *fs = sys.argv[1:]; sys.argv[1:] = ['1']; import shape as S; from src import *; from PIL import Image, ImageDraw; px = int(px)
COL = dict(Head=(140, 180, 220), Torso=(130, 170, 215), Arm=(150, 190, 225), Hand=(170, 205, 235), Leg=(150, 190, 225), Foot=(170, 205, 235), Ear=(120, 165, 210), Mouth=(60, 20, 30), Eye=(255, 60, 40), Vest=(150, 75, 45), VestIn=(200, 60, 120), Tufts=(190, 110, 60), Trousers=(70, 150, 70), TrousersIn=(200, 200, 60), Belt=(90, 60, 40), Clasp=(240, 240, 120), Web=(225, 205, 150), Cap=(230, 60, 60)); M = [dict(v=V, f=FC, w=W, lab=FN)] + [dict(np.load(f)) for f in fs]; o = []
for s in os.environ.get('LOOK', 'Standing:10:0:3 Standing:10:-45:3 Standing:10:180:3 Standing:10:90:3 Attack:15:-50:4 Cast:18:180:4 Death:57:60:45').split():
    c, f, az, el, *r = s.split(':'); at = np.array([float(x) for x in r[0].split(',')]) if r else None; row = []
    for m in M:
        x = np.ascontiguousarray(S.posed(m['v'], m['w'], [(c, int(f))])[0]); d = S.cam(float(az), float(el)); Q = d.reshape(3, 3)
        if row == []: q = x @ Q[1:].T; mid = Q[1:] @ at if r else (q.min(0) + q.max(0)) / 2; size = float(r[1]) if len(r) > 1 else np.ptp(q, 0).max() * 1.05
        st = size / px; i = S.idmap(x, np.ascontiguousarray(m['f'], np.int32), d, st, np.ascontiguousarray(mid - size / 2), px, px); t = x[m['f']]; n = S.unit_(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])); col = np.array([COL.get(str(z).split('.')[0], (170, 150, 120)) for z in m['lab']], float)
        if 'twin' in m: col[m['twin']] = (200, 60, 120)
        im = np.full((px * px, 3), 235.); k = i >= 0; im[k] = col[i[k]] * (.4 + .6 * np.abs(n[i[k]] @ S.unit_(-Q[0] + np.array([0, 0, .6]))))[:, None]; p = Image.fromarray(im.reshape(px, px, 3)[::-1].clip(0, 255).astype('u1')); ImageDraw.Draw(p).text((4, 2), f'{s[:26]} {len(m["f"])}', fill=(0, 0, 0)); row.append(np.asarray(p))
    o.append(np.concatenate(row, 1))
n = int(os.environ.get('PER', 1)); o += [np.full_like(o[0], 235)] * (-len(o) % n); Image.fromarray(np.concatenate([np.concatenate(o[i:i + n], 1) for i in range(0, len(o), n)], 0)).save(out)
