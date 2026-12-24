"""clip_seconds.py <glb>: every clip's seconds in the GLB (all samplers) = clips.npz (its own '|s', else frames at 30 fps) = the duration clips.py asks for. The gait gate and the game read the GLB."""
import sys; from pathlib import Path; import numpy as np; sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb
P = Path(__file__).resolve().parents[1]; WANT = dict(Standing=3.0, Walking=1.0, Running=.8, Sprint=.5, Attack=1.7, Hit=.9, Death=61 / 30, Dead=1.0, Fidget=3.6)
c = np.load(P / 'work/frozen/clips.npz'); g = Glb(sys.argv[1]); bad = 0; assert {a['name'] for a in g.d['animations']} == set(WANT)
for a in g.d['animations']:
    n = a['name']; e = [float(g.acc(i)[-1, 0]) for i in {s['input'] for s in a['samplers']}]; f = float(c[n + '|s']) if n + '|s' in c.files else (len(c[n + '|R']) - 1) / 30; ok = max(abs(x - WANT[n]) for x in e + [f]) < 1e-3; bad += not ok; print(n, 'GLB %.4f npz %.4f table %.4f' % (max(e), f, WANT[n]), 'ok' if ok else 'WRONG')
print('CLIP SECONDS', 'FAIL' if bad else 'OK'); sys.exit(bad)
