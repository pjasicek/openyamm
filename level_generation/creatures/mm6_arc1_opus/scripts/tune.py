"""Numeric tuning for the shot: tune.py via <seed> searches VIA0/VIA1 for the calmest string hand that stays off head, neck and quiver; tune.py str scans TW and the lean of the hit."""
import sys, io, contextlib
src = (__import__('pathlib').Path(__file__).parent / 'clips.py').read_text(); A, B_ = src.split("ANCHOR = np.array("); hd_ = B_.split('\n', 1)[0]; qt = lambda c: contextlib.redirect_stdout(io.StringIO())
with qt(0): exec(A + 'ANCHOR = np.array(' + hd_)
R0, r0 = R.copy(), root.copy()
def run():
    with qt(0): return shot(t, R0.copy(), r0.copy())
def turns(R, j): return np.degrees(np.linalg.norm(Ro.from_matrix(np.einsum('nji,njk->nik', R[:-1, j], R[1:, j])).as_rotvec(), axis=1))
if sys.argv[1] == 'via':
    rng = np.random.default_rng(int(sys.argv[2])); HB = ix['B_Head']; HV = np.nonzero(isp('Hair') | isp('Bodice') | (isp('Skin') & (V[:, 2] > 1.45)))[0][::6]; hv = np.nonzero(W[:, [ix['B_R_Hand']] + [ix[f'B_R_Finger{f}{i}'] for f in range(5) for i in ('', 1, 2)]].sum(1) > .5)[0][::5]
    def cost(x):
        global VIA0, VIA1
        VIA0, VIA1 = (x[0], tuple(x[1:4])), (x[4], tuple(x[5:8])); R_, rt, *_ = run(); p = fk(R_, rt); a, b = turns(R_, HR), turns(R_, ix['B_R_Forearm']); st = np.linalg.norm(np.diff(p[:, HR], axis=0), axis=1) * 1000; h, w_ = skin(R_, p, hv), skin(R_, p, HV); g_ = np.array([np.linalg.norm(h[f][:, None] - w_[f][None], axis=-1).min() for f in range(20)]) * 1000
        rl = rolls(R_)['R']; tw_ = rl[1] - rl[0]
        return .25 * max(0, tw_ - 200) + max(a[:20].max(), b[:20].max()) + .15 * max(0, st[:20].max() - 125) + 2.0 * np.maximum(0, 12 - np.r_[g_[2:9], g_[12:18]]).max() + .02 * (a[:20] ** 2).mean() ** .5, (a[:20].max(), b[:20].max(), st[:20].max(), g_.min(), tw_)
    x = np.array([VIA0[0], *VIA0[1], VIA1[0], *VIA1[1]]); best, info = cost(x); print('start', round(best, 1), np.round(info, 1)); sg = np.array([.02, .05, .05, .05, .02, .05, .05, .05])
    for i in range(170):
        y = x + rng.normal(size=8) * sg * (1 - .7 * i / 170); y[0] = np.clip(y[0], .10, .25); y[4] = np.clip(y[4], .40, .56); y[1] = min(y[1], -.12)
        try: c, q = cost(y)
        except Exception: continue
        if c < best: x, best, info = y, c, q
    print('BEST', round(best, 1), np.round(info, 1), 'VIA0', x[0].round(3), x[1:4].round(3).tolist(), 'VIA1', x[4].round(3), x[5:8].round(3).tolist())
else:
    for TW in np.arange(-.5, .51, .1): R_, rt, *_ = run(); bow_ride(R_); g_ = string_gap(R_, rt) if 'string_gap' in globals() else 0; print('TW', round(TW, 2), 'gap mm f36-50', np.round(g_[36:]).astype(int).tolist(), 'wrist', int(bend(R_, 'L')[36:].max()), 'turn', int(turns(R_, HL)[36:].max()))
