"""chin.py: how deep (mm) the jaw goes into the neck rim when the head is turned as the game does (neck and head share the turn; ActorModelAim) in every clip that lets him look; + = depth, - = air."""
from motion import *
from scipy.spatial import cKDTree
c = np.load(P / 'work/clips.npz'); pn = np.array(PARTS)[part]; jaw = np.isin(pn, ['Jaw', 'Teeth.low', 'Skull']); rim = np.array([x.startswith('Rim.neck') for x in pn]); nk, hd = ix['B_Neck'], ix['B_Head']; RAD = 1.95 * .00955 * 1.03
for name, f in (('Standing', 0), ('Walking', 5), ('Fidget', 33)):
    R, p = c[name + '|R'][f], c[name + '|p'][f]; A = skin(R[None], p[None])[0]; q = A[rim].reshape(-1, 6, 3).mean(1); q = np.concatenate([q + (np.roll(q, -1, 0) - q) * t for t in np.linspace(0, 1, 8, endpoint=False)]); T = cKDTree(q); print(name, 'yaw across 0 15 30 45, pitch down 0 6 12 18 25')
    for s in (1, -1):
        for yaw in (0, 15, 30, 45):
            o = []
            for pit in (0, 6, 12, 18, 25):
                Y_ = lambda k: rv(np.array([0, 0, 1.]) * math.radians(s * yaw * k)) @ rv(np.array([1., 0, 0]) * math.radians(pit * k)); X_ = (A[jaw] - p[nk]) @ Y_(.5).T + p[nk]; h = (p[hd] - p[nk]) @ Y_(.5).T + p[nk]; X_ = (X_ - h) @ Y_(.5).T + h; o.append(round((RAD - T.query(X_)[0].min()) * 1000))
            print('  ', s * yaw, o)
