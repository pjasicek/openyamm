"""Donors on our own body beside the finished clip and the installed one, from the victim's eyes, three-quarter and side -> review/stopB/clay/5_donors_<clip>.png (names stay in work/donor_clips.json)"""
import sys
from strip import *
from oldglb import Glb
r = Rig(); G = Glb('/home/pjasicek/github/OpenYAMM/assets_source/worlds/mm8/models/mm8_m612.glb'); o = np.load(P / 'work/clips.npz'); D = json.loads((P / 'work/donor_clips.json').read_text())['audition']
print({k: donor(r, k).clips for k in {x[1] for v in D.values() for x in v}}) if '-l' in sys.argv else None
for c, L in D.items():
    C = []
    for az in (0, -40, -90):
        for lab, k, clip in L:
            if clip not in donor(r, k).clips: print('no clip', lab, clip); continue
            R, root, t = donor(r, k).get(clip); root = root - [root[0, 0], root[0, 1], 0]; C += cells(r, R, root, list(np.linspace(0, len(t) - 1, 8).round().astype(int)), az, 4, res=330, size=2.3, wh=1., label=lab + ' ')
        R, p = o[c + '|R'], o[c + '|p']; C += cells(r, R, p[:, 0], [0, 8, 14, 18, 20, 22, 25, 34], az, 4, res=330, size=2.3, wh=1., label='our clip ')
        for k in (0, 8, 14, 22, 28, 31, 40, 48):
            X, F, _ = G.verts(c, k / 30); im = Image.fromarray((np.clip(rast.view(X, F, np.full((len(F), 3), .62), az, 4, (0, 0, .85), 2.3, 330, wh=1., ss=2)[:, :, :3], 0, 1) * 255).astype('u1')); ImageDraw.Draw(im).text((4, 3), f'installed {k}', fill=(255, 255, 0)); C.append(np.asarray(im) / 255.)
    rast.sheet(C, 8, P / f'review/stopB/clay/5_donors_{c}.png')
