"""Her fitted face beside the masters, same framing (front, profile, three-quarter)."""
import json, sys
import numpy as np
from PIL import Image
from geo import *
d = np.load(P / 'work/base.npz'); w = json.loads((P / 'scripts/face_targets.json').read_text()); nm = [str(x) for x in d['tn']]; co = d['co'].astype(float) + sum(d['T'][nm.index(k)].astype(float) * v for k, v in w.items()); c = json.loads((P / 'work/face_cam.json').read_text())
b = np.zeros(len(co), bool); b[d['g_body']] = 1
if len(sys.argv) > 1: b[np.concatenate([d[k] for k in d.files if k.startswith('g_helper') and 'eye' in k] or [np.array([], int)])] = 1
v_, f_ = compact(co, [x for x in d['faces'] if b[x].all()]); co, f_ = cc(v_, f_, 2); f = tri(f_); R = 700
def master(n): return np.asarray((lambda i: Image.alpha_composite(Image.new('RGBA', i.size, (110, 110, 110, 255)), i))(Image.open(P / f'references_head/{n}.png').convert('RGBA')).convert('RGB').resize((R, R), Image.LANCZOS)) / 255.
skin = (.78, .56, .46); S = 1254 * c['sf']; Sp = 1254 * c['sp']
a = view(co, f, skin, 0, 0, (0, 0, c['tf'] - c['sf'] * 627), S, R); p = view(co, f, skin, -90 if False else 90, 0, (0, c['ty'] - c['sp'] * 627, c['tz'] - c['sp'] * 627), Sp, R)
t = view(co, f, skin, -30, 5, (0, -.06, c['tf'] - c['sf'] * 600), S, R)
m1, m2, m3 = master('front'), master('left'), master('right'); sheet([m1, a, m1 * .5 + a * .5, m2, p, m2 * .5 + p * .5, m3, t, view(co, f, skin, 0, 35, (0, -.06, c['tf'] - c['sf'] * 600), S, R)], 3, P / 'review/inputs/face_fit.png')
