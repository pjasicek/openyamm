"""Which part is it? who.py <out.png> <clip> <frame> az,el x,y,z size: one frame, every part in its own colour with a legend (front faces only, no Blender). at = offset from joint B_Pelvis when given as p:x,y,z."""
import sys, colorsys; from pathlib import Path
import numpy as np; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); import fast
from fast import glb
out, clip, fr, vw, at, size = sys.argv[1:7]; g = np.load(P / 'work/rig.npz'); c = np.load(P / 'work/clips.npz'); f = int(fr); R, p = c[clip + '|R'][f], c[clip + '|p'][f]; A = R @ g['R'].transpose(0, 2, 1); t = p - np.einsum('jab,jb->ja', A, g['pos']); v = np.einsum('vj,jab,vb->va', g['w'], A, g['v'], optimize=True) + g['w'] @ t; F = g['f']; pf = g['part'][F[:, 0]]; N = [str(x) for x in g['parts']]
nm = [str(x) for x in g['names']]; o = np.zeros(3)
if ':' in at: j, at = at.split(':'); o = p[nm.index(j)]
j = nm.index('Dagger'); dv, df = glb(P.parent / 'mm8_m424_opus/export/mm8_m424_dagger_opus.glb'); F = np.concatenate([F, df + len(v)]); v = np.concatenate([v, dv @ R[j].T + p[j]]); pf = np.r_[pf, np.full(len(df), len(N))]; N.append('DAGGER')      # the dagger on its joint
at = o + np.array([float(x) for x in at.split(',')]); az, el = [float(x) for x in vw.split(',')]; col = np.array([colorsys.hsv_to_rgb((i * .381966) % 1, .85 if i % 2 else .55, .9 if i % 3 else .5) for i in range(len(N))]); im = fast.draw(v, F, col[pf], az, el, at, float(size), res=900); r, u, d = fast.view_axes(az, el); q = (v[F].mean(1) - at); x, y = 450 + q @ r / float(size) * 900, 450 - q @ u / float(size) * 900; k = (x > 0) & (x < 900) & (y > 0) & (y < 900)
I = Image.fromarray((np.concatenate([im, np.zeros((900, 260, 3))], 1) * 255).astype('u1')); D = ImageDraw.Draw(I)
for i, n in enumerate(np.unique(pf[k])): D.rectangle([905, 5 + i * 16, 925, 17 + i * 16], fill=tuple(int(255 * z ** (1 / 2.2)) for z in col[n])); D.text((930, 4 + i * 16), N[n])
I.save(out)
