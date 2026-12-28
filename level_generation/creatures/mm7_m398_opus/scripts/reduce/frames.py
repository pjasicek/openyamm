"""frames.py <level>=<shape.npz> ...: every frame of every clip from 8 sides, each level against LOD0 at the pixel size at which the game shows the level: outline that differs (% of the body), and parts that come through others (bone through cloth, skull through helmet, rib body through plate; pixels, worst frames)"""
import sys, ctypes, collections; from pathlib import Path; from multiprocessing import Pool; import numpy as np
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); A = sys.argv[1:]; sys.argv[1:] = ['1']; import shape as S
G = (('cloth', 'Breeches|Lining.breeches'), ('thigh', 'Bone.femur'), ('knee', 'Bone.patella|Sinew.knee'), ('plate', 'Cuirass'), ('ribs', 'Bone.(core|ribs|breast|spine|blade|collar)|Lining.cuirass'), ('helmet', 'Helm|Rim.helm|Lining.helm'), ('skull', 'Skull'), ('jaw', 'Jaw|Teeth|Lining.mouth|Sinew.jaw'), ('rims', 'Rim'), ('upper arm', 'Bone.humerus'), ('boot', 'Boot|Lining.boot'), ('shin', 'Bone.(tibia|fibula)'), ('cuff', 'Cuff|Lining.cuff|Bone.(ulna|radius)'), ('hand', 'Hand|Finger'), ('neck', 'Bone.neck'))
g = lambda lab: np.array([next(i for i, (_, r) in enumerate(G) if S.re.match(r, str(n))) for n in lab] + [-1]); I = {n: i for i, (n, _) in enumerate(G)}; mm = {1: 3.8, 2: 9.5, 3: 23.7}; L = S.lib('idmap'); V8 = []
for az in range(0, 360, 45): z, e = np.radians(az), np.radians(8 if az % 90 else 2); d = -np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)]); u = S.unit_(np.cross(d, [0, 0, 1])); V8.append(np.ascontiguousarray(np.concatenate([d, u, np.cross(u, d)])))
def view(x, f, d, step, lo, w, h): o = np.zeros(w * h, np.int32); L.idmap(S.ptr(x), S.ptr(f), len(f), S.ptr(d), ctypes.c_double(step), S.ptr(lo), int(w), int(h), S.ptr(o)); return o
BAD = (('thigh', 'cloth'), ('knee', 'cloth'), ('skull', 'helmet'), ('ribs', 'plate'), ('shin', 'boot'), ('upper arm', 'plate'), ('upper arm', 'cuff'), ('neck', 'plate'))
def one(a):
    q, lv, f = a; r = np.load(f); step = mm[lv] / 1000 / 2; x0 = np.ascontiguousarray(S.posed(S.V, S.W, [q])[0], float); x1 = np.ascontiguousarray(S.posed(r['v'], r['w'], [q])[0], float); f0 = np.ascontiguousarray(S.FC, np.int32); f1 = np.ascontiguousarray(r['f'], np.int32); g0, g1 = g(S.FN), g(r['lab']); area = xor = 0; bad = collections.Counter(); part = np.zeros((2, len(G)))
    for d in V8:
        p = np.r_[x0, x1] @ d.reshape(3, 3)[1:].T; lo = np.ascontiguousarray(p.min(0) - step); w, h = (np.ptp(p, axis=0) / step + 4).astype(int); a0, a1 = g0[view(x0, f0, d, step, lo, w, h)], g1[view(x1, f1, d, step, lo, w, h)]; area += (a0 >= 0).sum(); xor += ((a0 >= 0) != (a1 >= 0)).sum(); part[0] += np.bincount(a0[a0 >= 0], minlength=len(G)); part[1] += np.bincount(a1[a1 >= 0], minlength=len(G)); im0, im1 = a0.reshape(h, w), a1.reshape(h, w)
        for n, m in BAD:
            k = im1 == I[n]
            near = im0 == I[m]; core = near.copy()
            for _ in range(3): core = core & np.roll(core, 1, 0) & np.roll(core, -1, 0) & np.roll(core, 1, 1) & np.roll(core, -1, 1)      # one and a half shown pixels inside the covering part
            bad[(n, m)] = max(bad[(n, m)], int((k & core).sum()) / 4)
    return q, 100 * xor / area, dict(bad), part
S.CLP = {k: S.CLP[k] for k in S.CLP.files}
if __name__ == '__main__':
    ps = [q for q in S.poses(True) if q[0]] + [('Dead', i) for i in range(1) if 'Dead|R' in S.CLP]
    for a in A:
        lv, f = a.split('='); lv = int(lv)
        with Pool(8) as p: R = p.map(one, [(q, lv, f) for q in ps], 4)
        by = collections.defaultdict(list); [by[q[0]].append((x, q[1])) for q, x, _, _ in R]; print(f'LOD{lv} {f.split("/")[-1]}: outline differs, % of the body, mean and worst frame:', '; '.join(f'{k} {np.mean([v[0] for v in w]):.1f} / {max(w)[0]:.1f} f{max(w)[1]}' for k, w in by.items()))
        for b in BAD: w = sorted(((r[2][b], *r[0]) for r in R), reverse=True)[:3]; print(f'   {b[0]} through {b[1]}: worst (shown pixels in one view)', [(round(x, 1), k, i) for x, k, i in w], 'frames over 2 px:', sum(r[2][b] > 2 for r in R))
        T = sum(r[3] for r in R); print('   area shown against LOD0:', {n: round(T[1][i] / max(T[0][i], 1), 2) for i, (n, _) in enumerate(G)})
