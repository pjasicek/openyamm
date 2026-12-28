"""Clay pictures of a parts npz (bind pose, mm): partview.py <npz> <out.png> <h|l> <size> <cx,cy,cz> <az:el,...> [res]"""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from rast import *
Q = Path(__file__).resolve().parents[2] / 'work/claude'; A = sys.argv[1:]; d = np.load(Q / A[0]); h = 'h' if A[2] == 'h' else ''; V, F, C = [], [], []; n = 0
col = lambda k, m: np.array([[.83, .82, .79], [.35, .24, .15], [.05, .04, .04]])[np.minimum(m, 2)] if k.startswith('Eye') else np.tile([.67, .42, .29] if k.startswith('Skin') else [.80, .79, .76], (len(m), 1))
for k in sorted({x.split('|')[0] for x in d.files}): v = d[f'{k}|{h}v'].astype(float); f = d[f'{k}|{h}f']; m = d[f'{k}|{h}m'] if f'{k}|{h}m' in d.files else np.zeros(len(f), int); V.append(v * [1, -1, 1]); F.append(f[:, ::-1] + n); C.append(col(k, m)); n += len(v)
V, F, C = np.vstack(V), np.vstack(F), np.vstack(C); at = np.array([float(x) for x in A[4].split(',')]) * [1, -1, 1]; cells = []
for q in A[5].split(','): az, el = map(float, q.split(':')); cells.append(portrait(V / 1000, F, C, az, el, at / 1000, float(A[3]) / 1000, int(A[6]) if len(A) > 6 else 640))
sheet(cells, min(4, len(cells)), A[1])
