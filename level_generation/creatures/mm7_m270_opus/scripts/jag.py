"""Zigzag of the mail: how far each vertex stands off the middle of its two neighbours round the skirt, minus the same at rest; row by row, mm. jag.py [state folder]"""
import sys; from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; S = Path(sys.argv[1]) if len(sys.argv) > 1 else P / 'work'
g = dict(np.load(S / 'rig.npz', allow_pickle=True)); c = np.load(S / 'clips.npz'); PN = [str(x) for x in g['parts']]; O = np.nonzero(g['part'] == PN.index('Skirt'))[0].reshape(60, 10); V, W, BR, Bp = g['v'][O], g['w'][O], g['R'], g['pos']
def z(X): return np.linalg.norm(X - (np.roll(X, 1, -3) + np.roll(X, -1, -3)) / 2, axis=-1)
r0 = z(V)
for k in ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death'):
    R, p = c[k + '|R'], c[k + '|p']; A = np.einsum('fjab,jcb->fjac', R, BR); T = p - np.einsum('fjab,jb->fja', A, Bp); X = np.einsum('crj,fjab,crb->fcra', W, A, V, optimize=True) + np.einsum('crj,fja->fcra', W, T, optimize=True); d = np.maximum(z(X) - r0, 0) * 1000
    # alternation only: neighbours to opposite sides
    e = X - (np.roll(X, 1, 1) + np.roll(X, -1, 1)) / 2; alt = np.clip(-(e * np.roll(e, 1, 1)).sum(-1), 0, None) ** .5 * 1000
    print(f'{k:9s} hem p95 {np.percentile(d[:, :, 9], 95):5.1f} most {d[:, :, 9].max():5.1f} f{d[:, :, 9].max(1).argmax():2d} | alternating by row, p95', np.percentile(alt, 95, axis=(0, 1)).round(1), 'hem most', round(alt[:, :, 9].max(), 1))
