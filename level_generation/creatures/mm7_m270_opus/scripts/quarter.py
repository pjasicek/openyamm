"""Between the keys, as the game plays it: each joint's own turn (slerp) and shift (lerp) against its parent, at quarter steps. Staff: how far crystal and foot leave the straight way between two keys, steps, floor.
Eyes: visible pixels from nine sides at the in-between moments of every clip. quarter.py [eyes]"""
import os; [os.environ.setdefault(k_, '2') for k_ in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS')]
import json, struct, sys; from pathlib import Path
import numpy as np; from scipy.spatial.transform import Rotation as Ro
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); NM = [str(x) for x in g['names']]; c = np.load(P / 'work/clips.npz'); S, H, E = NM.index('Staff'), NM.index('B_Head'), NM.index('Eyes')
b = (P / 'export/mm7_m270.glb').read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])['nodes']; up = {j[k].get('name'): x.get('name') for x in j for k in x.get('children', [])}; PA = [NM.index(up[n]) if up.get(n) in NM else -1 for n in NM]
DOC = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]]); BIN = b[28 + struct.unpack('<I', b[12:16])[0]:]; import between; ORD = between.order(PA); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); ID = {x.get('name'): i for i, x in enumerate(j)}
def acc(i): a = DOC['accessors'][i]; v = DOC['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(BIN, '<f4', a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n).astype(float)
def fine(cl, q=4):
    """from the exported file: every track at quarter steps of a 30 Hz frame, as the engine samples it"""
    an = next(x for x in DOC['animations'] if x['name'] == cl); ch = {(x['target']['node'], x['target']['path']): an['samplers'][x['sampler']] for x in an['channels']}; end = max(acc(x['input'])[-1, 0] for x in an['samplers']); m = round(end * 30) * q; t = np.arange(m + 1) / q; A, b_ = np.empty((m + 1, len(NM), 3, 3)), np.empty((m + 1, len(NM), 3))
    for i in ORD:
        nd = ID[NM[i]]; v = {}
        for path in ('rotation', 'translation'):
            s_ = ch.get((nd, path))
            if s_ is None: v[path] = np.repeat(np.array([j[nd][path]], float), m + 1, 0); continue
            T, V = acc(s_['input'])[:, 0] * 30, acc(s_['output']); k = np.clip(np.searchsorted(T, t, 'right') - 1, 0, len(T) - 2); u = np.clip((t - T[k]) / (T[k + 1] - T[k]), 0, 1)[:, None]; v[path] = V[k] * (1 - u) + V[k + 1] * u
            if path == 'rotation': d = Ro.from_quat(V[k]).inv() * Ro.from_quat(V[k + 1]); v[path] = (Ro.from_quat(V[k]) * Ro.from_rotvec(d.as_rotvec() * u)).as_quat()
        X, x = Ro.from_quat(v['rotation']).as_matrix(), v['translation']; k = PA[i]; A[:, i], b_[:, i] = (X, x) if k < 0 else (A[:, k] @ X, b_[:, k] + np.einsum('nab,nb->na', A[:, k], x))
    s_ = ch.get((ID['Eyes'], 'scale'))
    if s_ is not None: T, V = acc(s_['input'])[:, 0] * 30, acc(s_['output']); assert s_['interpolation'] == 'LINEAR'; A[:, E] *= np.interp(t, T, V[:, 0])[:, None, None]
    return t, np.einsum('ba,njbc->njac', C, A), b_ @ C
ALL = ('Standing', 'Walking', 'Jog', 'Attack', 'Hit', 'Fidget', 'Death')
if 'eyes' not in sys.argv:
    for cl in ALL: t, R, p = fine(cl); print(cl, 'file against clips.npz at the keys, mm', round(float(np.abs(p[::4] - c[cl + '|p']).max() * 1000), 3), 'turn', round(float(np.abs(np.delete(R[::4] - c[cl + '|R'], E, 1)).max()), 5))
    print('parent of the staff', NM[PA[S]], '| of the eyes', NM[PA[E]])
    for cl in ALL:
        t, R, p = fine(cl); o = []
        for nm, y in (('crystal', .546), ('foot', -1.05)):
            w = p[:, S] + R[:, S, :, 1] * y; k = np.arange(0, len(t), 4); i0 = np.minimum((t).astype(int), len(k) - 2); u = (t - i0)[:, None]; off = np.linalg.norm(w - (w[k][i0] * (1 - u) + w[k][i0 + 1] * u), axis=1) * 1000; s = np.linalg.norm(np.diff(w, axis=0), axis=1) * 1000; key = np.repeat(np.linalg.norm(np.diff(w[k], axis=0), axis=1) * 250, 4)
            o.append(f'{nm}: off the straight way {off.max():.1f} mm at {t[off.argmax()]:.2f}; largest quarter step {s.max():.0f} mm at {t[s.argmax()]:.2f}, most against its share {np.max(s - key):.1f} mm at {t[np.argmax(s - key)]:.2f}; lowest z {w[:, 2].min() * 1000:.0f}')
        q = np.einsum('nba,nb->na', R[:, H], p[:, E] - p[:, H]); print(cl, '|', ' | '.join(o), '| eyes against the head, largest quarter step mm', round(float(np.linalg.norm(np.diff(q, axis=0), axis=1).max() * 1000), 2))
else:
    sys.argv = sys.argv[:1]; from multiprocessing import get_context; from quick import Scene; FULL = Scene(); FULL.c = dict(FULL.c); FULL.g = dict(FULL.g); T = {}
    VIEW = ('0/3', '45/20', '90/3', '135/20', '180/3', '-90/3', '0/80', '30/-25', '-30/-60')
    for cl in ALL: T[cl], FULL.c[cl + '|R'], FULL.c[cl + '|p'] = fine(cl)
    def one(a):
        cl, f = a; o = []
        for v in VIEW: FULL.shot(cl, f, v, '~B_Pelvis+0,0,.75', 2.4, 640, 2); n = np.array([FULL.PN[i] == 'Eye' for i in FULL.p] + [False] * 5001); o.append(int(n[FULL.ids].sum()))
        return cl, f, o
    J = [(cl, f) for cl in ALL for f in range(0, len(T[cl])) if f % 4 and (cl != 'Standing' or f % 24 == 2)]
    with get_context('fork').Pool(8) as po: Q = po.map(one, J, chunksize=8)
    for cl in ALL:
        q = [(T[cl][f], o) for a, f, o in Q if a == cl]; w = sorted(((n, round(float(t), 2), VIEW[i]) for t, o in q for i, n in enumerate(o) if n), reverse=True); print(cl, len(q), 'moments; eye pixels', sum(x[0] for x in w), 'worst', w[:3], *(['by side', dict(zip(VIEW, np.sum([o for _, o in q], 0).tolist())), 'from', min(x[1] for x in w), 'to', max(x[1] for x in w), 'front view', [o[0] for _, o in q][::4]] if cl == 'Fidget' else []))
