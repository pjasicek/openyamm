"""Donor numbers: peek.py ORC <clip>: hand, blade direction, feet, pelvis per frame."""
import sys, numpy as np
from pathlib import Path
d = np.load(Path(__file__).resolve().parents[1] / f'work/donor_{sys.argv[1]}.npz'); n = [str(x) for x in d['names']]; c = sys.argv[2]; i = n.index; R, p, t = d[c + '|R'], d[c + '|p'], d[c + '|t']; root = 'Bip01 Pelvis' if 'Bip01 Pelvis' in n else 'Bip01 Spine'; f2 = lambda v: ' '.join(f'{x:5.2f}' for x in v)
for k in range(0, len(t), int(sys.argv[3]) if len(sys.argv) > 3 else 1): print(f'{t[k]:.2f} RH {f2(p[k, i("Bip01 R Hand")])} y {f2(R[k, i("Bip01 R Hand")][:, 1])} | root {f2(p[k, i(root)])} | LF {f2(p[k, i("Bip01 L Foot")])} RF {f2(p[k, i("Bip01 R Foot")])} | head {f2(p[k, i("Bip01 Head")])} LH {f2(p[k, i("Bip01 L Hand")])}')
