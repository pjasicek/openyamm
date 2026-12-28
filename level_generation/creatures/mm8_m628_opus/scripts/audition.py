"""Donor clips on the proxy with the bow in his left hand -> work/aud.npz for film.py. The string goes to the draw hand whenever the donor holds it behind the grip. audition.py [family prefix ...]"""
import sys
from motion import *
keys = sorted(x.stem for x in (P / 'work/donors').glob('*.npz')); ask = sys.argv[1:] or ['att', 'sta', 'wal', 'run', 'hit', 'dea', 'fid']; O = {}
for k in keys:
    if not k.startswith(tuple(ask)): continue
    c = load(k); T = c['t'][-1]; n = round(T * 30) + 1; R, root = sample(c, np.arange(n) / 30); fam = k[:3]; root = root - [root[0, 0], root[0, 1], 0]
    if fam in ('wal', 'run'): root[:, :2] -= np.linspace(0, 1, n)[:, None] * (root[-1, :2] - root[0, :2])
    p = fk(R, root); floor(R, p, fam == 'dea'); Rb, pb = hold(R, p); h = p[:, HR] - R[:, HR, :, 0] * .085; q = np.einsum('nba,nb->na', Rb, h - pb); on = (q[:, 1] > .16) & (q[:, 1] < .75) & (np.abs(q[:, 0]) < .14) & (np.abs(q[:, 2] - .09) < .16); nk = np.where(on[:, None], np.c_[q[:, 0], np.clip(q[:, 1], .18, .62), q[:, 2]], np.nan) if fam == 'att' else np.full((n, 3), np.nan); s = string(R, p, Rb, pb, nk); O[k + '|v'] = skin(R, p, None, s).astype('f4')
    lift = np.ptp(p[:, 0, 2]); st = [np.linalg.norm(p[0, ix['B_L_Foot'], :2] - p[0, ix['B_R_Foot'], :2])]; f = p[:, [ix['B_L_Foot'], ix['B_R_Foot']]]; print(f'{k}: {T:.2f} s, string held {on.mean() * 100:.0f} %, draw up to {np.nanmax(nk[:, 1]) if on.any() and fam == "att" else 0:.2f} m, hips {p[:, 0, 2].min():.2f} to {p[:, 0, 2].max():.2f} m, feet apart up to {np.linalg.norm(f[:, 0, :2] - f[:, 1, :2], axis=1).max():.2f} m, hand to hand {np.linalg.norm(p[:, HL] - p[:, HR], axis=1).max():.2f} m')
np.savez(P / 'work/aud.npz', f=FC, m=g['m'], mats=g['mats'], **O)
