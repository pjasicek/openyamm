"""How far the left arm and hand reach through the inside face of the buckler, along the buckler's own axis: dbg_arm.py [clips file]"""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; s = (P / 'scripts/clips.py').read_text(); s = s[:s.index("# ---- Standing")].replace('__file__', repr(str(P / 'scripts/clips.py'))); fn = sys.argv[1] if len(sys.argv) > 1 else 'clips_body'; sys.argv = ['x', 'Standing']; exec(s)
import gearlib as GL
d = np.load(P / f'work/{fn}.npz'); vs = np.r_[HV['L'], FORE['L']]; j = ix['Buckler']; O = GL.OCT * .97
for c in sorted({k.split('|')[0] for k in d.files if k.endswith('|R')}):
    R, p = d[c + '|R'], d[c + '|p']; q = np.einsum('nva,nab->nvb', r.skin(R, p, vs) - p[:, j][:, None], R[:, j]); e = np.roll(O, -1, 0) - O; cr = e[:, 0] * (q[..., None, 1] - O[:, 1]) - e[:, 1] * (q[..., None, 0] - O[:, 0]); ins = (cr < 0).all(-1) | (cr > 0).all(-1); dep = np.where(ins, q[..., 2] - (GL.dish(q[..., :2]) - .006), -9); f, v = np.unravel_index(dep.argmax(), dep.shape)
    print(f'{c:9s} deepest mm {1e3 * dep.max():6.1f} frame {f} at', q[f, v].round(3).tolist(), 'joint', NM[int(r.W[vs[v]].argmax())], 'frames over 1 mm', int((dep.max(1) > .001).sum()), 'of', len(R))
