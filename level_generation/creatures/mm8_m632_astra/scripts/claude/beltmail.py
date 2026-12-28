"""Does mail or lining show in front of the belt? Pixels (mm2) of skirt or hauberk seen on the belt's band, from 12 directions; the band is measured in the pelvis' own frame. beltmail.py [clip:t,...]"""
import sys
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
from pose import *
from rast import view
nm = N[F[:, 0]]; is_b = nm == 'Belt'; is_m = np.isin(nm, ['Scales', 'Mantle', 'Apron', 'Hauberk']); keep = is_b | is_m; fk = F[keep]; mk = is_m[keep]; top = (0, None)
fr = [(q.split(':')[0], float(q.split(':')[1])) for q in sys.argv[1].split(',')] if len(sys.argv) > 1 else [(c, t) for c in lengths for t in np.arange(0, lengths[c], .09 if c in strides else .15)]; worst = {}
for c, t in fr:
    m = pose(c, t); v = skin_pose(m); x = np.c_[v[:, 0], -v[:, 1], v[:, 2]]; o = m[B][:3, 3]; b = 0; k = None
    for az in range(0, 360, 30):
        kw = dict(az=az, at=(o[0], -o[1], o[2] + 60), size=620, res=310, ss=1, buffers=True); al = view(x, fk[:, ::-1], **kw)[1]; on = view(x, F[is_b][:, ::-1], **kw)[1] >= 0; h = (al >= 0) & on; h[h] = mk[al[h]]; q = h.sum() * 4
        if q > b: b, k = q, az
    if b > worst.get(c, (-1,))[0]: worst[c] = (b, round(float(t), 2), k)
print('mail before the belt, worst frame of each clip: mm2, second, azimuth'); [print(f'  {c:9s}', w) for c, w in worst.items()]
