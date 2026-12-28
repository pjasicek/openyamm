"""last_clips.py: after panels.py, on work/claude/clips.npz: (1) a hand that slides or turns on the wood opens its fingers as far as it moves on it and closes again, in the attack and in Fidget;
(2) half of the forearm's turn into B_*_ForearmHinge. holds report: how far each closed hand still moves on the wood"""
from last_shape import *
from scipy.ndimage import maximum_filter1d
from remap import openhand
def on_wood(r, p, k):
    sg = 1 if k == 'L' else -1; j, h = IX['Sword'], IX[f'B_{k}_Hand']; g = p[:, h] + r[:, h] @ A([0, GRIP, -sg * PAD]); ax = r[:, j][:, :, 0]; t = ((g - p[:, j]) * ax).sum(1); d = np.linalg.norm(g - p[:, j] - ax * t[:, None], axis=1); hs = np.swapaxes(r[:, j], 1, 2) @ r[:, h]; return d < .008, t, np.unwrap(np.arctan2(hs[:, 2, 1], hs[:, 1, 1]))
def loosen(c, r, p, most=.38):
    b = Body(len(r)); b.r[:] = r; b.p[:] = p; n = len(r); other = np.zeros(n)
    for k in 'LR':
        on, t, a = on_wood(r, p, k); mv = np.abs(np.gradient(t)) / .008 + np.abs(np.degrees(np.gradient(a))) / 14.; mv[~on] = 0; u = np.clip(mv - .35, 0, 1); u = np.clip(gf(maximum_filter1d(u, 5, mode='nearest'), 1.2, mode='nearest'), 0, 1) * S(0, 3, np.arange(n)) * S(n - 1, n - 4, np.arange(n)); u[~on] = 0
        if c == 'Attack': u *= 1 - S(22, 23, np.arange(n)) * S(26, 25, np.arange(n)) * (.75 if k == 'R' else 1)      # tight at the hit
        u = u * (1 - .7 * other) if k == 'R' else u; other = u                 # never both hands open
        L = openhand(most, .5); h = r[:, IX[f'B_{k}_Hand']]; loc = {m: np.swapaxes(h, 1, 2) @ r[:, IX[m]] for m in N if m.startswith(f'B_{k}_Finger') and m != 'B_R_FingerBase'}; loc = {m: slerp(q, np.tile(L[m], (n, 1, 1)), u) if m in L else q for m, q in loc.items()}
        if u.max() > .02: [b.set(m, h @ q) for m, q in loc.items()]
        cl = u < .12; print(f'{c:9s}{k} open most {u.max():.2f} in frames {np.flatnonzero(u > .3).tolist()}; closed hand moves at most {np.abs(np.diff(t))[on[1:] & cl[1:] & cl[:-1]].max(initial=0) * 1e3:.1f} mm and {np.degrees(np.abs(np.diff(a)))[on[1:] & cl[1:] & cl[:-1]].max(initial=0):.0f} deg a frame')
    return b.r, b.p
if __name__ == '__main__':
    q = dict(np.load(W1 / 'clips.npz')); assert 'last' not in q, 'already done, run panels.py first'
    for c in sorted({k[:-2] for k in q if k.endswith('|R')}):
        r, p = q[c + '|R'].astype(float), q[c + '|p'].astype(float); r, p = loosen(c, r, p) if c in ('Attack', 'Fidget') else (r, p); q[c + '|R'], q[c + '|p'] = halfturn(r, p)
    j = IX['Sword']; w = Rig(W1 / 'bill.npz').v; low = (w @ q['Death|R'][-1, j].T + q['Death|p'][-1, j])[:, 2].min(); n = len(q['Death|R']); q['Death|p'][:, j, 2] -= (low - .003) * S(15, 21, np.arange(n)); print('dropped billhook lowered by mm', round((low - .003) * 1e3, 1))
    q['Dead|R'][:], q['Dead|p'][:] = q['Death|R'][-1], q['Death|p'][-1]      # also keeps the half turn on the same side of 180 degrees
    np.savez(W1 / 'clips.npz', **q); print('half turn set')
