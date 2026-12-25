"""The head beside the raw sprite's and beside mm8_m424's (the dark elf already accepted), five views, same scale: headcmp.py [out] -> review/stopa/head_vs_sprite.png. 'high' adds the detailed head."""
import sys
from posed import *
from PIL import Image
import glblib
c = np.load(P / 'work/clips.npz'); R, p = c['Standing|R'][0], c['Standing|p'][0]; X = skin(R[None], p[None])[0]; PM = 840 / X[:, 2].max(); VW = ('front', 'qr', 'right', 'qbr', 'back'); H = 460; HALF = 88
a = Image.open(P / 'review/native_stand.png').convert('RGB'); top = [shot.np.asarray(a.crop((x - HALF, 330 - HALF, x + HALF, 330 + HALF)).resize((H, H), Image.LANCZOS)) for x in (326, 742, 1246, 1658, 2106)]
o = np.array([X[isp('Skin', 'Hair')][:, 0].mean(), 0, X[:, 2].max() - (330 - 265) / PM]); hd = isp('Skin', 'Hair'); o[1] = X[hd][:, 1].mean(); ms = meshes(R, p); w = 2 * HALF / PM
rows = [shot.hcat(top), shot.hcat([shot.small(shot.view(ms, shot.DIR[d], center=o, wide=w, h=2 * H, ao=10)) for d in VW])]
def turned(ms, a):                                         # straight views of the rest pose: the detailed head stands upright, not leaning
    return ms
if 'high' in sys.argv:
    h = np.load(WK / 'high/Skin.npz'); hi = [(h['v'], h['f'], h['m'])] + [m for n in sorted(f.stem for f in (WK / 'parts').glob('*.npz')) if n != 'Skin' for m in shot.parts([n])]; o2 = np.array([0, -.035, 1.632 - (330 - 265) / PM]); rows.append(shot.hcat([shot.small(shot.view(hi, shot.DIR[d], center=o2, wide=w, h=2 * H, ao=10)) for d in VW]))
if 'm424' in sys.argv:                                     # work/m424_stand.npz: his LOD0 in the stand, read from ../mm8_m424_opus/export (no picture in it)
    m = np.load(P / 'work/m424_stand.npz'); k = float(m['H']) / X[:, 2].max(); o4 = m['o'] - [0, 0, (330 - 265) / PM * k]; rows.append(shot.hcat([shot.small(shot.view([(m['v'], m['f'], m['m'])], shot.DIR[d], center=o4, wide=w * k, h=2 * H, ao=10)) for d in VW]))
shot.save(shot.vcat(rows), next((Path(x) for x in sys.argv[1:] if x.endswith('.png')), P / 'review/stopa/head_vs_sprite.png'))
