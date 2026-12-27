"""wrap_check.py [clips file] [clips]: on the drawn mesh of every frame: samples of the inner layer that lie in front of the outer one, samples of the cloth with a leg in front of them, and the speed of the cloth against the pelvis"""
import sys; A_ = sys.argv[1:]; f_ = A_.pop(0) if A_ and A_[0].endswith('.npz') else 'clips.npz'; sys.argv[1:] = []
from drape import *
def main():
    d = np.load(P / 'work' / f_)
    for c in A_ or ['Standing', 'Walk2', 'Jog', 'Sprint', 'Attack', 'Hit', 'Fidget', 'Death']:
        R, p = d[c + '|R'], d[c + '|p']; Vb = bodies(R, p); V = tt(Vb[:, SKI]); X = np.stack([p[:, SKB[c_]] for c_ in range(C)], 1); X = tt(np.concatenate([X, X[:, :, -1:] + np.einsum('ncab,cb->nca', R[:, SKB[:, -1]] @ BR[SKB[:, -1]].transpose(0, 2, 1)[None], SK[:, 4] - SK[:, 3])[:, :, None]], 2)); N = outward(X); lay, leg, dl, dg = [], [], [], []
        for f in range(len(R)):
            x = (V[f][II] * IB[..., None]).sum(1); nn = tnorm((N[f][II] * IB[..., None]).sum(1)); m = ray(x, -nn, V[f][OF_], .025 if c == 'Death' else .06, 1)[0]; lay.append(int((m > .0005).sum())); dl.append(round(1000 * float(m.max().clamp(min=0)), 1)); x = (V[f][SI] * SB[..., None]).sum(1); nn = tnorm((N[f][SI] * SB[..., None]).sum(1)); m = ray(x, nn, Vb[f][LGA], .085, 1)[0]; leg.append(int((m > .0005).sum())); dg.append(round(1000 * float(m.max().clamp(min=0)), 1))
        M = R[:, PEL]; L = np.einsum('nba,nvb->nva', M, V.numpy() - p[:, PEL][:, None]) * 1000; s_ = np.diff(L, axis=0); sp = np.linalg.norm(s_, axis=2); dot = (s_[1:] * s_[:-1]).sum(2); rev = ((dot < -.3 * sp[1:] * sp[:-1]) & (np.minimum(sp[1:], sp[:-1]) > 4)).mean(1) * 100
        print(f'== {c}: inner layer in front of the outer, samples of {len(II)}: {sum(lay)} worst mm {max(dl)}; leg before the cloth, of {len(SI)}: {sum(leg)} worst mm {max(dg)}; frames', [(f, a, b) for f, (a, b) in enumerate(zip(lay, leg)) if a or b][:40]); print('   95 % speed mm', np.percentile(sp, 95, axis=1).round().astype(int).tolist(), '\n   fastest      ', sp.max(1).round().astype(int).tolist(), '\n   turning back %', rev.round().astype(int).tolist())
main()
