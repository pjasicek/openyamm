"""Step 8: the four panels of the skirt are lifted just as far as the thighs under them need, frame by frame, smoothed in time (polar maps of trousers and cloth in the axes of the pelvis).
Collects all clips (clips1.npz and the chosen blow) -> work/claude/clips.npz"""
from solve import *
from kit import Rig
b = Rig(P / 'work/claude/rig.npz'); NA, NZ = 120, 44; Z0, Z1 = -.20, .06; AL = {'Front': 0, 'ApronL': 36, 'ApronR': -36, 'SkirtL': 82, 'SkirtR': -82, 'VentL': 130, 'VentR': -130, 'SkirtBack': 180}
from geo import cc
sel = np.isin(b.tag, ['Hose']); hf = b.f[sel]; hu = np.unique(hf); T3 = hf[(b.v[hf][:, :, 2].mean(1) > .55)]; BC = A([[1, 0, 0], [0, 1, 0], [0, 0, 1], [.5, .5, 0], [0, .5, .5], [.5, 0, .5], [.34, .33, .33]]); lf_ = b.f[b.tag == 'Lining']; q_ = b.v[lf_]; mid_ = (np.hypot(q_[:, :, 0], q_[:, :, 1] - b.v[np.unique(lf_)][:, 1].mean()) < .06) & (q_[:, :, 2] > .90); floor_ = np.unique(lf_[mid_.any(1)]); print('floor of the waist left out of the cloth:', len(floor_), 'points'); su = np.setdiff1d(np.unique(b.f[np.isin(b.tag, ['Lining', 'Hem', 'Skirt'])]), floor_); hem = np.isin(su, np.unique(b.f[b.tag == 'Hem'])); 
def loc(r, p, v): return (v - p[IX['B_Pelvis']]) @ r[IX['B_Pelvis']] + skel.rest()[IX['B_Pelvis']] * [0, 0, 0]
ZH = .018      # height of the hinge ring (lower rim of the belt) over the pelvis joint
def ring0():
    from scipy.ndimage import maximum_filter
    s = b.v[su] - rest_p[IX['B_Pelvis']]; i = ((np.arctan2(s[:, 0], -s[:, 1]) / (2 * np.pi) * NA).round().astype(int)) % NA; top = s[:, 2] > ZH - .03; g = np.zeros(NA); np.maximum.at(g, i[top], np.hypot(s[top, 0], s[top, 1])); g = maximum_filter(g, 9, mode='wrap'); return gf(g, 3, mode='wrap')
rest_p = skel.rest()
def need(r, p, gap=.004):
    """angle about the lower rim of the belt that is still missing for every panel joint in one frame, and the depth of the worst thigh point in front of the cloth"""
    from scipy.ndimage import maximum_filter
    v = b.skin(r, p); h = loc(r, p, (v[T3][:, None] * BC[None, :, :, None]).sum(2).reshape(-1, 3)); s = loc(r, p, v[su]); az = lambda q: ((np.arctan2(q[:, 0], -q[:, 1]) / (2 * np.pi) * NA).round().astype(int)) % NA
    def pol(q): i = az(q); x = np.hypot(q[:, 0], q[:, 1]) - RING[i] + .012; z = q[:, 2] - ZH; return i, np.hypot(x, z), np.arctan2(x, -z)
    i, rho, ph = pol(h); NR = 24; DR = .010; ir = (rho / DR).round().astype(int); ok = (ir < NR) & (rho > .045) & (ph < 2.4) & (ph > -1.2); H = np.full((NA, NR), -9.); np.maximum.at(H, (i[ok], ir[ok]), ph[ok]); H = maximum_filter(H, (1, 3), mode=('wrap', 'nearest'))
    i, rho, ps = pol(s); d = H[i, (rho / DR).round().astype(int).clip(0, NR - 1)] + (gap + .001 * hem) / np.maximum(rho, .03) - ps; d = np.where((rho < .05) | (d < 0) | (d > 3), 0, d); o = {}
    for j in AL: w = b.w[su, IX[j]]; k = w > .12; o[j] = np.degrees(np.max(d[k] * np.minimum(1, w[k] * 1.8), initial=0))
    return o, max(0, (d * rho).max() - gap)
START = .3
def fix(r, p, name='', loop=False, cap=102, rounds=14):
    r, p = r.copy(), p.copy(); i0 = IX['B_Pelvis']; [p.__setitem__((slice(None), IX[j]), p[:, i0] + r[:, i0] @ (rest_p[IX[j]] - rest_p[i0])) for j in AL]; n = len(r); worst0 = None; tot = np.zeros((n, len(AL))); pr = r[:, IX['B_Pelvis']]
    for j in AL: rel = np.swapaxes(pr, 1, 2) @ r[:, IX[j]]; r[:, IX[j]] = pr @ slerp(np.tile(np.eye(3), (n, 1, 1)), rel, START)      # a third of the swing the first round gave the cloth; the rest only where a thigh needs it
    for it in range(rounds):
        q = [need(r[i], p[i]) for i in range(n)]; M = A([[x[0][j] for j in AL] for x in q]); w = A([x[1] for x in q]); worst0 = w.max() if worst0 is None else worst0
        if M.max() < .4: break
        m = 'wrap' if loop else 'nearest'; from scipy.ndimage import maximum_filter1d; X_ = M[:-1] if loop else M; X_ = np.maximum(gf(maximum_filter1d(X_, 3, axis=0, mode=m), 1.1, axis=0, mode=m), 0); X_ = np.vstack([X_, X_[:1]]) if loop else X_; X_ = np.minimum(np.minimum(X_ * .85, 22), cap - tot); tot += X_
        for c, j in enumerate(AL): al = np.radians(AL[j]); d = A([np.sin(al), -np.cos(al), 0]); ax = np.cross(-Z, d); E = pr @ Ro.from_rotvec(np.radians(X_[:, c])[:, None] * ax).as_matrix() @ np.swapaxes(pr, 1, 2); r[:, IX[j]] = E @ r[:, IX[j]]
    w = A([need(r[i], p[i])[1] for i in range(n)]); print(f'{name:10s} thigh over cloth before {worst0 * 1e3:.0f} mm, left {w.max() * 1e3:.1f} mm at frame {w.argmax()}, largest lift {tot.max():.0f} deg'); return r, p
RING = ring0()
def ground(r, p, name=''):
    """nothing of the falling body goes through the floor: the whole body, then each arm about its shoulder, then the topknot about its root"""
    from scipy.ndimage import maximum_filter1d
    r, p = r.copy(), p.copy(); n = len(r); up = lambda x: gf(maximum_filter1d(x, 3, mode='nearest'), .8, mode='nearest'); tag = np.empty(len(b.v), object); tag[b.f.ravel()] = np.repeat(b.tag, 3); arm = {k: [i for m, i in IX.items() if m.startswith(f'B_{k}_') and any(q in m for q in ('UpperArm', 'Forearm', 'Hand', 'Finger'))] for k in 'LR'}; hair = [IX['HairRoot'], IX['HairTip']]
    sets = {k: b.w[:, arm[k]].sum(1) > .5 for k in 'LR'}; lock = np.isin(tag, ['Lock', 'Ring', 'Root']); rest_ = ~(sets['L'] | sets['R'] | lock); others = [i for i in range(len(N)) if i != IX['Sword']]
    dz = up(A([max(0, .003 - b.skin(r[i], p[i])[rest_, 2].min()) for i in range(n)])); p[:, others, 2] += dz[:, None]
    for sel, js, piv in ((sets['L'], arm['L'], IX['B_L_UpperArm']), (sets['R'], arm['R'], IX['B_R_UpperArm']), (lock, hair, hair[0])):
        for it in range(14):
            th = np.zeros(n); ax = np.tile(X * 1., (n, 1))
            for i in range(n):
                v = b.skin(r[i], p[i])[sel]; q = v[v[:, 2].argmin()]; d = q - p[i, piv]; miss = max(0, .003 - q[2])
                if miss > 0: ax[i] = un(np.cross(d, Z)); th[i] = min(.35, miss / max(.04, np.hypot(d[0], d[1])))
            if th.max() < .004: break
            on = th > 0; k0 = np.arange(n); ax = ax[[k0[on][np.abs(k0[on] - i).argmin()] for i in range(n)]]; E = Ro.from_rotvec(ax * up(th)[:, None]).as_matrix()
            for j in js: p[:, j] = p[:, piv] + np.einsum('nij,nj->ni', E, p[:, j] - p[:, piv]); r[:, j] = E @ r[:, j]
    print(name, 'body raised', (dz.max() * 1e3).round(0), 'mm'); return r, p
if __name__ == '__main__':
    g = np.load(P / 'work/claude/clips1.npz'); a = np.load(P / f'work/claude/try_{sys.argv[1] if len(sys.argv) > 1 else "ax1"}.npz'); o = {}
    for c in sorted({k.split('|')[0] for k in g.files}):
        s_ = a if c == 'Attack' else g; r, p = fix(s_[c + '|R'].astype(float), s_[c + '|p'].astype(float), c, c in ('Walking', 'Jog', 'Standing')); r, p = ground(r, p, c) if c == 'Death' else (r, p); o |= {c + '|R': r, c + '|p': p, c + '|s': g[c + '|s'] if c != 'Attack' else np.arange(len(r)) / 30}
    d = o['Death|R'][-1], o['Death|p'][-1]; o['Dead|R'][:], o['Dead|p'][:] = d; np.savez(P / 'work/claude/clips.npz', **o)
