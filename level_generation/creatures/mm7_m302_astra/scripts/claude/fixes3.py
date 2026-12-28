"""fixes3.py: before and after pictures of the third grey round (before = STOP A2, after = the present candidate)"""
from ren import *
OUT = P / 'review/claude/fixes'; OUT.mkdir(parents=True, exist_ok=True); NEW = Fig(P / 'export/mm7_m302_c.glb'); FIG = dict(before=Fig(), after=NEW); S = (300, 330)
AZ = dict(front=0, right=-90, left=90, q1=-45, q2=45, back=180)
def film(name, clip, view, keys, H=1.9, t=(0, .80, .1)):
    for w, f in FIG.items():
        c = victim(H=1.8, target=(0, .8, .2)) if view == 'eye' else cam(AZ[view], 4, t, H); r = []
        for k in keys: X, N = f.pose(f.at(clip, k / 30)); r.append(label(shot(X, N, f.F, f.col, c, S), f'{w} {clip} {k / 30:.2f} s'))
        sheet([r], OUT / f'{name}_{w}.jpg')
def close(name, bone, off, az, H, clip='Standing', sec=0, size=(420, 420), only=None):
    for w, f in FIG.items():
        M = f.at(clip, sec); X, N = f.pose(M); q = M[bone][:3, 3] + np.array(off); o = None if only is None else np.flatnonzero(np.isin(f.parts, only)[f.F].all(1)); sheet([[label(shot(X, N, f.F, f.col, cam(a, e, q, H, 1.4), size, only=o), f'{w} {a}/{e}') for a, e in az]], OUT / f'{name}_{w}.jpg')
FIG = dict(before=Fig(W / 'stop_a2_state/mm7_m302_c.glb'), after=NEW)
close('f30_arms', 'B_Pelvis', (0, .05, 0), ((0, 0), (-90, 0)), 1.40, size=(460, 560)); film('f30_reach', 'Attack', 'right', (12, 15, 18, 20, 22))
close('f31_club', 'Sword', (.05, -.05, .22), ((0, 0), (-90, 0)), .75); close('f32_armhole', 'B_Spine2', (0, -.05, 0), ((0, 0), (45, 0), (-45, 0)), .62)
