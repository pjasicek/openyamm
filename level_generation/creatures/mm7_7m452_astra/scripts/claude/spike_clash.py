"""spike_clash.py: how deep the tips and the upper halves of the bracer spikes go into anything but their own bracer and forearm, all clips, every frame (mm)."""
from solve import *
from kit import Rig, clips
from geo import Tree
b = Rig(P / 'work/claude/rig.npz'); h = np.load(P / 'work/claude/bill_high.npz'); st = {s: b.f[b.tag == 'Stud' + s].reshape(-1, 6, 3) for s in 'LR'}; ap = {s: np.array([np.bincount(x.ravel()).argmax() for x in t]) for s, t in st.items()}
arm = lambda s: b.w[:, [q for n, q in IX.items() if n.startswith(f'B_{s}_') and any(z in n for z in ('UpperArm', 'Forearm', 'Hand', 'Finger', 'Thumb'))]].sum(1)
W_ = {s: arm(s) for s in 'LR'}; worst = {}; bl = np.load(P / 'work/claude/bill.npz'); BV, BF = bl['v'], bl['f']
for c, (r, p) in clips(sys.argv[1]).items():
    w = (0, '', 0, ''); n5 = set(); free = 9; wb = (0, 0)
    for i in range(len(r)):
        v = b.skin(r[i], p[i]); TB = Tree(BV @ r[i, IX['Sword']].T + p[i, IX['Sword']], BF)
        for s in 'LR':
            own = (W_[s][b.f].min(1) > .3) | np.isin(b.tag, ['Cuff' + s, 'StudL', 'StudR']); F, G = b.f[~own], b.tag[~own]; a = v[ap[s]]; m = np.array([v[np.setdiff1d(x.ravel(), q)].mean(0) for x, q in zip(st[s], ap[s])]); X = np.vstack([a, (a + m) / 2]); d, k, cl, _, n = Tree(v, F).near(X, .06); free = min(free, d.min()); q, _, c2, _, n2 = TB.near(X, .3); z = np.where((((X - c2) * n2).sum(1) < 0) & (q < .05), q, 0); wb = max(wb, (float(z.max()), i)); e = np.where(d < .055, -((X - cl) * n).sum(1), 0); e = np.where(np.abs(e) > .7 * d, e, 0).clip(0, .03); j = e.argmax()
            if e[j] > w[0]: w = (e[j], str(G[k[j]]), i, s)
            if e[j] > .005: n5.add(i)
    print(f'{c:9s} deepest {w[0] * 1e3:.1f} mm in {w[1]} at frame {w[2]} (spike {w[3]}); frames over 5 mm: {sorted(n5)} of {len(r)}; nearest approach {free * 1e3:.0f} mm; in the billhook {wb[0] * 1e3:.1f} mm at frame {wb[1]}', flush=True)
