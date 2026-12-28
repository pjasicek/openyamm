"""widths.py [rig.npz]: widths of the standing picture in native pixels as the panel measured them (sections of the projected mesh across the bones, 129.43 px per metre), beside the bitmap and the aims of panel 1."""
import sys
from rt import *
FAC = 129.427609
AIM = {'front': dict(chest=(56, '48-50'), waist=(38, '36-37'), hip=(48, 47), thighR=(20.2, 21.5), thighL=(20.6, 21.5), kneeR=(16, 'stay'), kneeL=(15.3, 'stay'), calfR=(17, 'stay'), calfL=(17.3, 'stay'), ankleR=(10, 11.1), ankleL=(11.2, 11.1), foreR=(14.1, 'stay'), foreL=(14.9, 'stay'), wristR=(15.6, '11.5-12'), wristL=(15.5, '11.5-12'), tail=(10, 10)),
       'side': dict(waist=(31, 'stay'), hip=(36, ''), thighR=(27.2, ''), thighL=(26.3, ''), kneeR=(23.3, 22), kneeL=(23.2, 22), calfR=(21.5, 21), calfL=(21, 21), ankleR=(14.5, 14.5), ankleL=(15, 14.5), wristR=(11, '11.5-12'), wristL=(13, '11.5-12'), tail=(6.1, 6))}
def table(r, R, p, out=True):
    V = r.skin(R[None], p[None])[0] * FAC; J = p * FAC; dom = np.array(r.NM)[r.W.argmax(1)]; res = {}; sel = lambda *t: np.any([np.char.startswith(dom, 'B_' + x) for x in t], axis=0)
    def span(ax, q, D, s):
        P = V[:, [ax, 2]]; q = q[[ax, 2]]; D = D[[ax, 2]] / np.linalg.norm(D[[ax, 2]]); N = np.array([D[1], -D[0]]); t = r.F[s[r.F].sum(1) >= 2]; d, e = ((P - q) @ D)[t], ((P - q) @ N)[t]; k = (d.min(1) <= 0) & (d.max(1) >= 0); d, e = d[k], e[k]; c = (d >= 0) != (np.roll(d, 1, 1) >= 0); cut = e[c] - d[c] * (e - np.roll(e, 1, 1))[c] / (d - np.roll(d, 1, 1))[c]; run = np.sort(cut.reshape(-1, 2), 1); o = []
        for a, b in run[run[:, 0].argsort()]:
            if not o or a > o[-1][1] + .05: o.append([a, b])
            else: o[-1][1] = max(o[-1][1], b)
        a, b = min(o, key=lambda x: max(0, x[0], -x[1])); return b - a
    b = lambda n: J[r.ix['B_' + n]]; TR_ = ('Spine', 'Pelvis')
    for v, ax in (('front', 0), ('side', 1)):
        d = res[v] = {}
        for n, y, s in (('chest', 115, sel(*TR_)), ('waist', 130, sel(*TR_)), ('hip', 152, sel('Pelvis', 'R_Thigh', 'L_Thigh', 'Spine'))): d[n] = span(ax, np.array([0, b('Spine')[1], 256 - y - .5]), np.array([0, 0, -1.]), s)
        for q in 'RL':
            l = q + '_'
            for n, a, c, w in (('fore', 'Forearm', 'Hand', .42), ('wrist', 'Forearm', 'Hand', .84), ('thigh', 'Thigh', 'Calf', .5), ('knee', 'Thigh', 'Calf', 1.), ('calf', 'Calf', 'Foot', .34), ('ankle', 'Calf', 'Foot', .73 if q == 'R' else .79)):
                A_, B_ = b(l + a), b(l + c); s = sel(*[l + x for x in (('UpperArm', 'Forearm', 'Hand') if a == 'Forearm' else ('Thigh', 'Calf', 'Foot'))]); D = B_ - A_
                if n == 'knee': D = unit(D) + unit(b(l + 'Foot') - B_)
                d[n + q] = span(ax, A_ * (1 - w) + B_ * w, D, s)
        d['tail'] = span(ax, b('Tail3') * .84 + b('Tail4') * .16, b('Tail4') - b('Tail3'), sel('Tail'))
    if out:
        for v in res: print(v, ' | '.join(f'{n} {x:.1f}' + (f' (raw {AIM[v][n][0]}, aim {AIM[v][n][1]})' if n in AIM[v] else '') for n, x in res[v].items()))
    return res
if __name__ == '__main__':
    r = Rig(sys.argv[1]) if len(sys.argv) > 1 else Rig(); c = np.load(P / 'work/clips.npz'); table(r, c['Standing|R'][0], c['Standing|p'][0])
