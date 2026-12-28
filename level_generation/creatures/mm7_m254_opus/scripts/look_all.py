"""The look over its whole range: look_all.py [clips.npz] [yaw=30] [pitch=12] [clip ...]: every frame of every clip, yaw in steps of 5, pitch in steps of 6 degrees, head and neck turned as the game does it. Deepest mm of head cloth in collar, in shoulders, of head in cloth; level = without a look."""
import os, sys
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from look import turned, through, like, skin
from motion import P
a_ = sys.argv[1:]; kw = dict(a.split('=') for a in a_ if '=' in a); f_ = next((a for a in a_ if a.endswith('.npz')), P / 'work/clips.npz'); C = dict(np.load(f_)); YL, PL = float(kw.get('yaw', 30)), float(kw.get('pitch', 12)); Y, Q = np.linspace(-YL, YL, int(round(YL / 5)) * 2 + 1), np.linspace(-PL, PL, 5)
T = dict(collar=(['HeadCloth'], ['Collar']), shoulders=(['HeadCloth'], like('ShoulderCap', 'UpperArm')), face=(['Head'], ['HeadCloth']))
def one(a):
    n, f = a; o = np.zeros((len(T), len(Y), len(Q)))
    for i, y in enumerate(Y):
        for j, q in enumerate(Q): R, p = turned(C[n + '|R'][f], C[n + '|p'][f], np.radians(y), np.radians(q)); x = skin(R[None], p[None])[0]; o[:, i, j] = [through(x, *t)[1] for t in T.values()]
    return o
if __name__ == '__main__':
    names = [a for a in a_ if '=' not in a and not a.endswith('.npz')] or ['Standing', 'Walk2', 'Running', 'Sprint', 'Attack', 'Hit', 'Fidget']
    with ProcessPoolExecutor(int(kw.get('jobs', 14))) as ex:
        for n in names:
            fs = range(0, len(C[n + '|R']), int(kw.get('step', 1))); O = np.array(list(ex.map(one, [(n, f) for f in fs], chunksize=1)))
            for k, t in enumerate(T):
                o = O[:, k]; m = o.max(0); f, i, j = np.unravel_index(o.argmax(), o.shape); print(f'{n:9s} {t:9s} level {o[:, len(Y) // 2, 2].max():3.0f} | deepest {o.max():3.0f} mm at f{list(fs)[f]} yaw {Y[i]:.0f} pitch {Q[j]:.0f} | by |yaw|', [int(max(m[i].max() for i in range(len(Y)) if abs(abs(Y[i]) - v) < .1)) for v in np.unique(np.abs(Y).round(1))], flush=True)
