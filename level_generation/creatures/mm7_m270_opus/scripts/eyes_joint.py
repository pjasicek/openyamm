"""The joint Eyes in every clip: it rides on the head, hidden in the vault; glow (0..1 per frame) carries the two red discs down and forward into the sockets. put(R, p, glow) -> R, p; run alone it adds the joint to clips that lack it."""
import json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; E, H = NM.index('Eyes'), NM.index('B_Head'); OUT = np.array(json.loads((P / 'work/eyes.json').read_text())['out'])
def way(k):
    """hidden at 0; to .35 down behind the closed back of the sockets, then straight forward through it; at rest the discs look up against the closed vault (nothing sees them from there; from below they are culled)"""
    k = np.clip(np.asarray(k, float), 0, 1); a = np.clip(k / .35, 0, 1); b = np.clip((k - .35) / .65, 0, 1); return np.stack([0 * k, .012 * a + (OUT[1] - .012) * b, OUT[2] * a], -1)
def put(R, p, glow=0.):
    n = len(R); glow = np.broadcast_to(glow, n); M = R[:, H] @ g['R'][H].T; at = g['pos'][E] - g['pos'][H] + way(glow)
    if R.shape[1] <= E: R, p = np.concatenate([R, R[:, :1]], 1), np.concatenate([p, p[:, :1]], 1)
    back = -np.pi / 2 * (1 - np.clip(glow / .30, 0, 1)); X = np.zeros((n, 3, 3)); X[:, 0, 0] = 1; X[:, 1, 1] = X[:, 2, 2] = np.cos(back); X[:, 2, 1] = np.sin(back); X[:, 1, 2] = -np.sin(back); R[:, E] = M @ X @ g['R'][E]; p[:, E] = p[:, H] + np.einsum('nab,nb->na', M, at); return R, p
if __name__ == '__main__':
    F = P / 'work/clips.npz'; c = dict(np.load(F)); k = [x[:-2] for x in c if x.endswith('|R')]
    for x in k: c[x + '|R'], c[x + '|p'] = put(c[x + '|R'], c[x + '|p'])
    t = F.with_name('clips_new.npz'); np.savez_compressed(t, **c); t.replace(F); print('Eyes added to', k)
