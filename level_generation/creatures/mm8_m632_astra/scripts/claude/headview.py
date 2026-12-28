"""Clay pictures of an npz of dump.py: headview.py <npz> <out.png> <size> <cx,cy,cz> <az:el,...> [res] [part,part]"""
import sys, numpy as np
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from rast import *
Q = Path(__file__).resolve().parents[2] / 'work/claude'; A = sys.argv[1:]; d = np.load(Q / A[0]); only = A[6].split(',') if len(A) > 6 else None; V, F, C = [], [], []; n = 0
for k in d.files:
    if k.endswith('|v') and (only is None or any(k.startswith(x) for x in only)): b = k[:-2]; V.append(d[k]); F.append(d[b + '|f'] + n); C.append(d[b + '|c']); n += len(d[k])
V, F, C = np.vstack(V), np.vstack(F), np.vstack(C); C = np.clip(C, .04, 1) ** (1 / 2.2); C = np.where((C.max(1) < .3)[:, None], np.array([.80, .79, .76]) if 'light' in A[-1] else C, C); cells = []
for q in A[4].split(','): az, el = map(float, q.split(':')); cells.append(portrait(V, F, C, az, el, [float(x) for x in A[3].split(',')], float(A[2]), int(A[5]) if len(A) > 5 else 700))
sheet(cells, min(4, len(cells)), A[1])
