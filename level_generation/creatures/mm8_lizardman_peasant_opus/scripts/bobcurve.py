"""bobcurve.py [clips.npz ...]: head, pelvis, foot and spine curves at 16 points of Walk, Run, Sprint, in % of the head height."""
import sys; import numpy as np; from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); ix = {str(n): i for i, n in enumerate(g['names'])}
for f in sys.argv[1:] or [P / 'work/clips.npz']:
    c = np.load(f)
    for k in ('Walk', 'Run', 'Sprint'):
        p = c[k + '|p'].astype(float); n = len(p) - 1; i = np.linspace(0, n, 17)[:16]; at = lambda j, a: np.interp(i, np.arange(n + 1), p[:, ix[j], a]); H = p[:, ix['B_Head'], 2].mean() / 100; print('==', Path(f).parent.name, k, 'frames', n, 'head', (H * 100).round(3), 'loop', np.abs(p[0] - p[-1]).max().round(5))
        for lab, j, a in (('head up', 'B_Head', 2), ('spine1 up', 'B_Spine1', 2), ('pelvis up', 'B_Pelvis', 2), ('head side', 'B_Head', 0), ('neck side', 'B_Neck', 0), ('spine1 side', 'B_Spine1', 0), ('pelvis side', 'B_Pelvis', 0), ('foot L up', 'B_L_Foot', 2), ('foot R up', 'B_R_Foot', 2)): x = at(j, a) / H; print(f'{lab:12}', 'travel %4.1f' % np.ptp(x), ' '.join('%5.1f' % v for v in x - x.mean()))
