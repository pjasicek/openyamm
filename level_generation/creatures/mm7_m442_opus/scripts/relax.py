"""Spreads the change of weights where the clips tear the cloth: relax() looks for edges longer than LIM times their rest length in the
worst frames of work/clips.npz and evens out the weights around them; pinned vertices keep theirs, tied ones (cloth and lining) share theirs."""
import numpy as np
def relax(V, W, F, part, PT, clips, pos, Rb, pin, tie, parts, LIM=2.0, rounds=5, turns=24):
    ids = np.nonzero(np.isin(part, [PT.index(n) for n in parts]))[0]; loc = np.full(len(V), -1); loc[ids] = np.arange(len(ids)); f = loc[F[(loc[F] >= 0).all(1)]]; v = V[ids]; w = W[ids].copy(); w0 = w.copy(); pin = pin[ids]; names = part[ids]
    E = np.unique(np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); L0 = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); T = np.array([(loc[a], loc[b]) for a, b in tie if loc[a] >= 0 and loc[b] >= 0]).reshape(-1, 2)
    lab = np.arange(len(ids))
    for _ in range(60):
        n = lab.copy(); np.minimum.at(n, T[:, 0], lab[T[:, 1]]); np.minimum.at(n, T[:, 1], lab[T[:, 0]])
        if (n == lab).all(): break
        lab = n
    lab = np.unique(lab, return_inverse=True)[1]; cnt = np.bincount(lab)[:, None]; pin = np.bincount(lab, pin) > 0; pin = pin[lab]
    def share(x): a = np.zeros((len(cnt), x.shape[1])); np.add.at(a, lab, x); return (a / cnt)[lab]
    A, t = [], []
    for k in sorted({x.split('|')[0] for x in clips.files} - {'Dead'}): a = clips[k + '|R'] @ Rb.transpose(0, 2, 1); A.append(a); t.append(clips[k + '|p'] - np.einsum('fjab,jb->fja', a, pos))
    A, t = np.concatenate(A), np.concatenate(t)
    def ratio(fr):
        r = np.empty((len(fr), len(E)))
        for i, q in enumerate(fr): X = np.einsum('vj,jab,vb->va', w, A[q], v, optimize=True) + w @ t[q]; L = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); r[i] = L / np.maximum(L0, .004) * (L - L0 > .010)
        return r
    def norm(x): x = np.maximum(x, 0); o = np.argsort(x, 1)[:, :-4]; np.put_along_axis(x, o, 0, 1); x[x < .01] = 0; return x / x.sum(1)[:, None]
    for rd in range(rounds):
        r = ratio(range(len(A))); m = r.max(0); print('relax', rd, {PT[p]: round(float(m[names[E[:, 0]] == p].max()), 2) for p in np.unique(names)}, 'edges over', LIM, int((m > LIM).sum()))
        if m.max() <= LIM or rd == rounds - 1: break
        fr = np.unique(np.concatenate([r.argmax(0)[m > LIM], np.argsort(r.max(1))[-8:]])); fr = fr[np.argsort(r[fr].max(1))[-24:]]
        for _ in range(turns):
            m = ratio(fr).max(0); bad = m > LIM * .95
            if not bad.any(): break
            h = np.zeros(len(ids)); h[np.unique(E[bad])] = 1
            for _ in range(2): q = h.copy(); np.maximum.at(q, E[:, 0], h[E[:, 1]] * .6); np.maximum.at(q, E[:, 1], h[E[:, 0]] * .6); h = q      # two rings round the tear take part
            l = 1 / np.maximum(L0, .002); a = np.zeros_like(w); s = np.zeros(len(ids)); np.add.at(a, E[:, 0], w[E[:, 1]] * l[:, None]); np.add.at(a, E[:, 1], w[E[:, 0]] * l[:, None]); np.add.at(s, E[:, 0], l); np.add.at(s, E[:, 1], l)
            h = (h * .5 * ~pin)[:, None]; x = share(w * (1 - h) + a / s[:, None] * h); x = norm(x); w = np.where(pin[:, None], w0, x)
    # single edges that stay long because their two ends keep different sets of four joints: bring both ends together, keep only what makes the worst edge shorter
    fr = np.arange(len(A)); r = ratio(fr); m = r.max(0); top = m.max()
    for it in range(40):
        i = int(np.argmax(np.where(m > LIM * 1.17, m, 0)))
        if m[i] <= LIM * 1.17: break
        a_, b_ = E[i]; keep = w.copy(); x = w.copy(); mid = (w[a_] + w[b_]) / 2
        for q in (a_, b_):
            if not pin[q]: x[lab == lab[q]] = x[q] * .5 + mid * .5
        near = np.nonzero(np.isin(E[:, 0], (a_, b_)) | np.isin(E[:, 1], (a_, b_)))[0]; w = np.where(pin[:, None], w0, norm(x)); r = ratio(fr); n = r.max(0)
        if n[near].max() >= m[near].max() - .005: w = keep; m[i] = 0; continue
        m = n
    m = ratio(fr).max(0); print('relax, single edges', round(float(top), 2), '->', {PT[p]: round(float(m[names[E[:, 0]] == p].max()), 2) for p in np.unique(names)})
    W[ids] = w; return W
