"""Mail shirt, yoke and belt of the bind pose for the beard to lie on (head.py): metres, x his left, front -y."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pose import *
q = np.isin(N, ('Hauberk', 'Yoke', 'Belt', 'Ring', 'Buckle')); i = np.full(len(V), -1); i[q] = np.arange(q.sum()); f = F[q[F].all(1)]
np.savez(P / 'work/claude/torso.npz', v=V[q] * [.001, -.001, .001], f=i[f][:, ::-1])
