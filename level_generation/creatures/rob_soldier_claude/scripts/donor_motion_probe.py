"""Is a donor attack a thrust? For each named clip of an ABC (or GLB) donor: the right and left hand paths in the
body frame of the first frame (forward = +Z, up = +Y, metres scaled to the donor's pelvis height), and the weapon
socket path if one exists. A thrust: the leading hand travels forward far more than up/down or sideways at its peak
speed. Usage: donor_motion_probe.py <abc|glb> <clip> [<clip> ...]"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / 'audit_mm678_20261111' / 'fixes' / 'attack_tools'))
import donor_attack as DA  # noqa: E402

path = sys.argv[1]
D = DA.AbcSkeleton(path) if path.lower().endswith('.abc') else DA.Skeleton(Path(path))
names = list(D.idx)
sock = [n for n in names if any(k in n.lower() for k in ('weapon', 'socket', 'xbase', 'rhand', 'right'))]
print('nodes with weapon-like names:', sock[:8])
for clip in sys.argv[2:]:
    times = np.array(D.clip_times(clip))
    ts = np.linspace(times[0], times[-1], 49)
    W = [D.world(clip, t)[1] for t in ts]
    pel = np.array([D.pos(w, 'Bip01 Pelvis') for w in W])
    h = max(abs(pel[0][1]), 1e-6)
    out = [f'{clip}: {ts[-1]:.2f}s, pelvis y {h:.2f}']
    for j in ('Bip01 R Hand', 'Bip01 L Hand') + tuple(sock[:1]):
        if j not in D.idx:
            continue
        p = np.array([D.pos(w, j) for w in W]) - pel[0]
        v = np.diff(p, axis=0)
        i = int(np.argmax(np.linalg.norm(v, axis=1)))
        d = v[i] / max(np.linalg.norm(v[i]), 1e-9)
        rng = p.max(0) - p.min(0)
        out.append(f'{j[-6:]} range xyz {np.round(rng / h, 2)} peak dir xyz {np.round(d, 2)} at {ts[i]:.2f}s')
    print(' | '.join(out))
