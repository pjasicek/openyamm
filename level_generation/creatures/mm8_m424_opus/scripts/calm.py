"""calm.py [--dry]: the head's travel in Walking and Running inside normal limits (opus_wave/HEAD_BOB.md; user, 2026-12-23). Takes both gaits from work/clips_raised.npz.
The hips hardly move sideways; the chest tipped from side to side and the neck added to it. Spine, chest and neck lean back against that swing, the head
takes back most of its own nod and tilt. Pelvis, legs, stride, clip length and the arms' own directions (swing, blade) stay; the hair is hung again.
Writes both gaits into work/clips.npz (after rest.py). Run with claude_shared/gltf_venv."""
import sys
from pathlib import Path
_s = Path(__file__).resolve().with_name('clips.py'); _a = sys.argv[1:]; _t = _s.read_text(); exec(_t.split('# --- standing')[0].replace('Path(__file__)', 'Path(_s)'))
old = dict(np.load(P / 'work/clips_raised.npz')); new = dict(np.load(P / 'work/clips.npz')); HD = ix['B_Head']
# side: head's sideways travel wanted (m); tilt, nod: share of the head's own tilt and nod that stays; neck: share of the correction that the neck takes too
SET = {'Walking': dict(side=None, tilt=.45, nod=.42), 'Running': dict(side=.050, tilt=.30, nod=1.)}
SH = {'B_Spine': .45, 'B_Spine1': 1., 'B_Neck': .75}
def yrot(a): return Ro.from_rotvec(np.outer(a, (0, 1, 0))).as_matrix()
def wrap(x, s): return gaussian_filter1d(x[:-1], s, axis=0, mode='wrap')[np.r_[0:len(x) - 1, 0]]
for c_, k in SET.items():
    o, op = old[c_ + '|R'], old[c_ + '|p']; R = o.copy(); root = op[:, 0]; n = len(o); th = np.zeros(n)
    if k['side']:
        x0 = op[:, HD, 0] - op[:, 0, 0]; mid = x0[:-1].mean(); goal = mid + (x0 - mid) * k['side'] / np.ptp(x0)
        for it in range(12):
            R = o.copy()
            for j, s_ in SH.items(): R[:, ix[j]] = yrot(th * s_) @ o[:, ix[j]]
            for s in 'LR': R[:, ix[f'B_{s}_Clavicle']] = yrot(th) @ o[:, ix[f'B_{s}_Clavicle']]
            p = fk(R, root); e = goal - (p[:, HD, 0] - p[:, 0, 0]); th = wrap(th + e / .56, .6)
        print(c_, 'trunk turned back by deg', np.degrees(th).round(1).tolist()[::2], 'left mm', round(1000 * float(np.abs(e).max()), 1))
    q = Ro.from_matrix(o[:, HD] @ BR[HD].T); e = q.as_euler('zxy'); m = e[:-1].mean(0); e2 = e.copy(); e2[:, 1] = m[1] + k['nod'] * (e[:, 1] - m[1]); e2[:, 2] = m[2] * .5 + k['tilt'] * (e[:, 2] - m[2]); R[:, HD] = Ro.from_euler('zxy', e2).as_matrix() @ BR[HD]
    R[-1] = R[0]; follow_ = [i for i, x in enumerate(NM) if x.startswith('Hair')]
    for i in follow_: R[:, i] = R[:, par[i]] @ BR[par[i]].T @ BR[i]
    p = fk(R, root)
    for h in ('HairL', 'HairB', 'HairR'): R = hang(R, p, h, True)
    R = lie(R, p, True); p = fk(R, root); new[c_ + '|R'], new[c_ + '|p'] = R, p; LEG = [i for i, x in enumerate(NM) if any(y in x for y in ('Thigh', 'Calf', 'Foot', 'Toe', 'Pelvis', 'Skirt'))]
    h = p[:, HD]; i16 = np.linspace(0, n - 1, 17).round().astype(int)[:16]; H = h[:-1, 2].mean() / 100
    print(c_, 'legs moved mm', round(1000 * float(np.abs(p[:, LEG] - op[:, LEG]).max()), 3), '; wrists moved at most cm', {s: round(100 * float(np.linalg.norm(p[:, ix[f'B_{s}_Hand']] - op[:, ix[f'B_{s}_Hand']], axis=1).max()), 1) for s in 'RL'}, '; loop closes', bool(np.abs(p[0] - p[-1]).max() < 1e-6))
    for t_, q_ in (('before', op[:, HD]), ('after', h)): print('  ', t_, 'side %', ((q_[i16, 0] - q_[:-1, 0].mean()) / H).round(1).tolist(), 'up %', ((q_[i16, 2] - q_[:-1, 2].mean()) / H).round(1).tolist())
if '--dry' not in _a: np.savez_compressed(P / 'work/clips.npz', **new); print('written')
