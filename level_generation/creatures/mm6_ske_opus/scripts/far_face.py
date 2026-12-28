"""far_face.py [px per level]: can teeth, eyes and the dark of the mouth still be read at the switch? The head alone, plain colours, at the size of each switch (550 / 220 / 88 px for the body), jaw as in every clip (shut in most, 9 degrees Dead, 21.5 Death, 23.6 Hit), seven sides.
Per level against LOD0 at the same size: how much of the picture each part covers, and how light the tooth rows are in the picture against the dark beside them -> work/reduce/face.png (enlarged), stdout"""
from far_view import *
import rig
HD, JW = rig.JI['Head'], rig.JI['Jaw']; J0 = rig.JX[JW]; VIEWS = ((0, 0), (25, 5), (-25, 5), (50, 5), (-50, 5), (80, 0), (0, 15)); S = .30; rows = []
def jaw(ms, deg):
    a = np.radians(deg); Rx = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); out = []
    for m in ms[:-1]: w = m[6][:, JW][:, None]; v = m[0] + ((m[0] - J0) @ Rx.T + J0 - m[0]) * w; n = m[2]; k = m[6][m[1][:, 0], JW] > .5; n = np.where(k[:, None, None], n @ Rx.T, n); out.append((v, n))
    return ms[:-1], out
if __name__ == '__main__':
    for l, H in ((1, 550), (2, 220), (3, 88)):
        px = int(round(S * H / 1.9)); z = max(1, 330 // px)
        for deg in (0, 9, 21.5, 23.6):
            o = [f'LOD{l} {H} px jaw {deg:4.1f}']; keep = {}
            for part in ('Teeth', 'Eye', 'Dark'):
                r = []
                for lv in (0, l): ms, ps = jaw(flat(lv, part), deg); r.append([picture(ms, ps, *vw, np.array([0, -.09, 1.47]), S, px, 4, bg=(0, 0, 0))[0].max(2) for vw in VIEWS])
                lit = [[a.sum() for a in q] for q in r]; o.append(f'{part} {sum(lit[1]) / max(sum(lit[0]), 1e-6):.2f} (least view {min(b / a for a, b in zip(*lit) if a > .5):.2f})')
            ims = [[picture(*jaw(flat(lv), deg), *vw, np.array([0, -.09, 1.47]), S, px, 4)[0] for vw in VIEWS] for lv in (0, l)]; big = [np.hstack([np.asarray(Image.fromarray((enc(np.clip(a, 0, 1)) * 255).astype('u1')).resize((px * z,) * 2, 0)) for a in q]) for q in ims]
            for q, nm in zip(ims, ('LOD0', f'LOD{l}')): a = q[0].mean(2); w = a[int(px * .55):int(px * .80), int(px * .44):int(px * .56)]; o.append(f'{nm} mouth rows light to dark {np.sort(w.mean(1))[-3:].mean():.2f}/{w.mean(1).min():.2f}')
            print(' | '.join(o), flush=True)
            if deg in (0, 23.6): rows += big
    W = max(b.shape[1] for b in rows); Image.fromarray(np.vstack([np.pad(b, ((0, 4), (0, W - b.shape[1]), (0, 0))) for b in rows])).save(O / 'face.png')
