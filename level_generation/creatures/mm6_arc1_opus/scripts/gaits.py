"""Auditions gait donors on her body: gaits.py key[:T] ... -> work/gaits.npz and the stride of each."""
import sys, io, contextlib
src = (__import__('pathlib').Path(__file__).parent / 'clips.py').read_text().split('# --- the shot')[0]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
CL.clear(); INFO.clear()
for a in sys.argv[1:]:
    k, T = (a.split(':') + [''])[:2]
    try: gait(k, k, T=float(T) if T else None, fl='low', swing=.25)
    except Exception as e: print(k, 'fails', repr(e)); continue
    s = skin(CL[k + '|R'], CL[k + '|p'], SOLE); o = []
    for sd in (1, -1): i = np.nonzero(V[SOLE][:, 0] * sd > 0)[0]; z = s[:, i, 2]; lo = z.min(1); kk = (lo[:-1] < .035) & (lo[1:] < .035); vy = np.array([s[f + 1, i[z[f].argmin()], 1] - s[f, i[z[f].argmin()], 1] for f in range(len(s) - 1)]) * 30; o.append((round(float(kk.mean()), 2), round(float(np.median(vy[kk])), 2)))
    print(k, INFO[k]['s'], 's; contact, m/s', o, 'stride m', round(np.mean([x[1] for x in o]) * INFO[k]['s'], 2), 'low', INFO[k]['low mm'])
np.savez_compressed(P / 'work/gaits.npz', **CL)
