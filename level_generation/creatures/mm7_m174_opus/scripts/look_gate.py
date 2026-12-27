"""The head turned to every corner of the binding's look limits (yaw 40, pitch 15), every frame, on the mesh: mask, skin and cap against the collar, rays and head against the mantle and hands.
Counts crossing edges (0 = nothing touches). look_gate.py; exit 1 if anything crosses."""
import sys, multiprocessing; import numpy as np, fast, contact
from contact import G, V, F, fb, HEADF, MF, start, gC
COLF, RAY = F[fb == 'Collar'], F[np.char.startswith(fb.astype(str), 'Ray')]; HD = np.concatenate([HEADF, F[np.isin(fb, ('Rim', 'Strap'))]]); ALL = np.concatenate([HD, RAY]); ED = {k: fast.edges(f) for k, f in dict(col=COLF, head=HD, ray=RAY).items()}; ME = {s: (lambda e: e[(e - start[f'Mantle.{s}'] >= 2 * gC).all(1)])(fast.edges(MF[s])) for s in 'LR'}; AF = F[np.isin(fb, ('Arm', 'Cuff'))]; AE = fast.edges(AF)
def one(a):
    c, lk = a; w = {}
    for f in range(0, G.n(c), 3 if c in ('Standing', 'Fidget') else 1):
        X = G.mesh(c, f, lk)
        for k, n in (('collar', fast.pierce(X, ED['head'], X, COLF).sum() + fast.pierce(X, ED['col'], X, HD).sum() + fast.pierce(X, ED['ray'], X, COLF).sum() + fast.pierce(X, ED['col'], X, RAY).sum()), ('mantle', sum(fast.pierce(X, ME[s], X, ALL).sum() + fast.pierce(X, ED['ray'], X, MF[s]).sum() for s in 'LR')), ('hands or arms', fast.pierce(X, AE, X, ALL).sum() + fast.pierce(X, ED['ray'], X, AF).sum())):
            if n: o = w.setdefault(k, [0, 0, 0]); o[0] += 1; o[1:] = max(o[1:], [int(n), f])
    return c, lk, w
if __name__ == '__main__':
    J = [(c, (y, p)) for c in ('Standing', 'Walking', 'Running', 'Attack', 'Cast', 'Fidget', 'Hit') for y in (0, 40, -40) for p in (0, 15, -15)]; bad = 0
    with multiprocessing.get_context('fork').Pool(5) as pool:
        for c, lk, w in pool.imap(one, J):
            for k, (n, e, f) in w.items(): bad += 1; print(f'{c} yaw {lk[0]} pitch {lk[1]} (+ = down): head or rays cross {k} in {n} frames, most {e} edges at f{f}')
    print('LOOK yaw 40 pitch 15:', f'{bad} cases' if bad else 'clean'); sys.exit(bool(bad))
