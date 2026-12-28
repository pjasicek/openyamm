"""bare.py: bare skin of the trunk in every second frame of every clip from eight directions, before the round (work/before_export) and now. Pixels at equal scale; hip = skin moved by pelvis or upper thigh near the hip joint, trunk = skin moved by spine and clavicles."""
import sys
from stage import *
def run(D, tag):
    g = sorted(Path(D).glob('*.glb')); body = next(x for x in g if x.name == 'mm6_natf.glb' or ('blade' not in x.name and 'shield' not in x.name)); s = Stage(body, {}); out = {}
    for clip in ('Standing', 'Fidget', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Cast', 'Death', 'Dead'):
        s.load(clip); own = np.array([str(o) for o in s.own]); lab = np.array([str(o) for o in s.labels]); n = len(s.R) if hasattr(s, 'R') else None
        k = 0
        while True:
            try: v = s.pose(k)
            except Exception: break
            V, F, c = s.scene(k, keep=[]); skin = lab == 'Skin'; hj = [s.point(f'B_{q}_Thigh', k) for q in 'LR']
            near = np.min([np.linalg.norm(v - h, axis=1) for h in hj], 0) < .125
            hip = skin & ((own == 'B_Pelvis') | (np.char.find(own, 'Thigh') >= 0) & near); tr = skin & np.isin(own, ['B_Spine', 'B_Spine1', 'B_Spine2', 'B_L_Clavicle', 'B_R_Clavicle'])
            col = np.zeros((len(v), 3)); col[:] = (0, 0, 1); col[hip] = (1, 0, 0); col[tr] = (0, 1, 0); h = t = 0
            for az in range(0, 360, 45):
                a = np.asarray(photo(view(V, F, col, az=az, el=0, at=tuple(s.point('B_Spine1', k)), size=1.1, res=260, ss=1, wh=1))).astype(int); m = a.max(2) > 25; h += int((m & (a[..., 0] > 2 * a[..., 1]) & (a[..., 0] > 2 * a[..., 2])).sum()); t += int((m & (a[..., 1] > 2 * a[..., 0]) & (a[..., 1] > 2 * a[..., 2])).sum())
            out[clip, k] = (h, t); k += 1
    return out
import os
BEFORE = P / os.getenv('NATF_BEFORE', 'work/before_export'); print('before:', BEFORE)
a = run(BEFORE, 'before'); b = run(P / 'export', 'now'); print('clip      frames   hip skin before / now (mean)  worst frame    trunk skin before / now')
for clip in dict.fromkeys(k[0] for k in b):
    ks = [k for k in b if k[0] == clip and k in a]
    if not ks: print(clip, 'no common frames'); continue
    A = np.array([a[k] for k in ks]); B = np.array([b[k] for k in ks]); w = np.argmax(B[:, 0] - A[:, 0]); print(f'{clip:9s} {len(ks):4d}   {A[:,0].mean():7.0f} / {B[:,0].mean():7.0f}     frame {ks[w][1]:3d}: {A[w,0]} / {B[w,0]}     {A[:,1].mean():7.0f} / {B[:,1].mean():7.0f}    largest growth of one frame: hip {(B[:,0]-A[:,0]).max()}, trunk {(B[:,1]-A[:,1]).max()}, both together {(B.sum(1)-A.sum(1)).max()}')
