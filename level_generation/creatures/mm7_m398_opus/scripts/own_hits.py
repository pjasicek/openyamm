"""own_hits.py: closest distance (mm) of sword and both arrows to his own body over every clip, and of the arms to trunk, head and legs. Surfaces are sampled about every 8 mm; the sword leaves out the hand that holds it, the arrows leave out the trunk they stick in."""
import json, struct, sys
from motion import *
from scipy.spatial import cKDTree
def glb(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]; V_, F_, o = [], [], 0
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = dict(SCALAR=1, VEC3=3)[a['type']]; return np.frombuffer(B, {5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in j['meshes']:
        for q in m['primitives']: x = acc(q['attributes']['POSITION']); V_.append(x); F_.append(acc(q['indices']).reshape(-1, 3).astype(int) + o); o += len(x)
    return np.concatenate(V_).astype(float), np.concatenate(F_)
def samples(v, f, h=.008):
    """Random points, one per h x h of surface, plus the corners of every triangle."""
    t = v[f]; ar = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; r = np.random.default_rng(1); I = r.choice(len(f), int(ar.sum() / h / h), p=ar / ar.sum()); a, b = r.random((2, len(I))); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]; c = np.arange(len(f)); return np.r_[I, c, c, c], np.concatenate([np.c_[a, b, 1 - a - b]] + [np.tile(e, (len(f), 1)) for e in np.eye(3)])
C_ = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); E = P / 'work/export'; c = np.load(P / 'work/clips.npz'); I, B = samples(V, FC); pn = np.array(PARTS)[part[FC[:, 0]]][I]
def is_(*q): return np.array([x.startswith(q) for x in pn])
hand = np.array([x.startswith(('Hand', 'Finger', 'Cuff', 'Rim.cuff')) and x.endswith('.R') for x in pn]); armR = hand | np.array([x.startswith(('Bone.ulna', 'Bone.radius', 'Bone.humerus', 'Lining.cuff')) and x.endswith('.R') for x in pn]); armL = np.array([x.startswith(('Hand', 'Finger', 'Cuff', 'Rim.cuff', 'Bone.ulna', 'Bone.radius', 'Lining.cuff')) and x.endswith('.L') for x in pn])
trunk = is_('Cuir', 'Rim.neck', 'Rim.arm', 'Rim.waist', 'Lining.cuir', 'Bone.ribs', 'Bone.breast', 'Bone.blade', 'Bone.collar', 'Bone.spine'); head_ = is_('Skull', 'Jaw', 'Helm', 'Rim.helm', 'Teeth'); legs = is_('Breech', 'Boot', 'Rim.boot', 'Bone.femur', 'Bone.tibia', 'Bone.patella', 'Bone.fibula', 'Lining.br', 'Lining.boot')
fr_ = armR & ~np.array([x.startswith('Bone.humerus') for x in pn]); PR = {}
for n, fn, skip in (('Sword', 'mm7_m398_sword_opus', hand), ('Arrows', 'mm7_m398_arrows_opus', trunk), ('ArrowsFlank', 'mm7_m398_arrows_flank_opus', trunk)): v, f = glb(E / (fn + '.glb')); i, b = samples(v, f); PR[n] = ((v[f][i] * b[:, :, None]).sum(1), ~skip)
print('samples', len(I), {k: len(v[0]) for k, v in PR.items()}, flush=True)
for name in sys.argv[1:] or sorted({k.split('|')[0] for k in c.files}):
    R, p = c[name + '|R'], c[name + '|p']; A = skin(R, p); out = {}
    for f in range(0, len(R), 1 if name in ('Attack', 'Hit') else 3):
        X_ = (A[f][FC][I] * B[:, :, None]).sum(1)
        def see(k, Y_, T_):
            d, j = cKDTree(X_[T_]).query(Y_); m = d.argmin()
            if d[m] < out.get(k, (9,))[0]: out[k] = (d[m], f, pn[np.where(T_)[0][j[m]]])
        for k, (v, keep) in PR.items(): a = ix[k]; q = v * (np.array([1, 1, 1.])); see(k, (R[f, a] @ q.T).T + p[f, a], keep)
        for k, a_ in (('armR', fr_), ('armL', armL)): see(k + '-trunk', X_[a_], trunk); see(k + '-head', X_[a_], head_); see(k + '-legs', X_[a_], legs)
    print(f'{name:9s}', ' | '.join(f'{k} {v[0] * 1000:.0f} f{v[1]} {v[2]}' for k, v in out.items()))
