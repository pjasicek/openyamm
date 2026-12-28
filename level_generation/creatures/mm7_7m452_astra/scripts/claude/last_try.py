"""last_try.py [out.npz]: builds the blow and measures it without cloth: box in front, butt and shaft against trunk, wrists, slip of the hands"""
import attack as At
from solve import *
from kit import Rig, clips as load
import last_path
from geo import Tree
def measure(path, show=True):
    b = Rig(P / 'work/claude/rig.npz'); r, p = load(path)['Attack']; tip, bad = last_path.main(path, True); f = b.f[np.isin(b.tag, ['Doublet', 'Belt', 'Buckle', 'Skirt', 'Hem'])]; fs = b.f[np.isin(b.tag, ['Skin', 'Hose', 'BootL', 'BootR'])]; w = Rig(P / 'work/claude/bill.npz'); j = IX['Sword']; hv = w.v[np.unique(w.f[w.tag == 'Haft'])]; x = np.linspace(hv[:, 0].min(), hv[:, 0].max(), 24); a = np.arange(8) * np.pi / 4; pts = np.concatenate([np.stack([np.full(8, q), .0165 * np.cos(a), .0165 * np.sin(a)], 1) for q in x]); o = []
    for i in range(12, 49):
        V = b.skin(r[i], p[i]); q = pts @ r[i, j].T + p[i, j]; d = Tree(V, f).signed(q, .2); row = [i, tip[i].round(2).tolist(), bad[i], round(float(d.min() * 1e3)), round(float(x[d.argmin() // 8]), 2)]
        for k, sg in (('L', 1), ('R', -1)):
            h = r[i, IX[f'B_{k}_Hand']]; g = p[i, IX[f'B_{k}_Hand']] + h @ A([0, GRIP, -sg * PAD]); fo = un(p[i, IX[f'B_{k}_Hand']] - p[i, IX[f'B_{k}_Forearm']]); hs = r[i, j].T @ h; row += [round(float((g - p[i, j]) @ r[i, j][:, 0]), 2), round(float(np.degrees(np.arctan2(hs[2, 1], hs[1, 1])))), round(float(np.degrees(np.arccos(np.clip(fo @ h[:, 1], -1, 1)))))]
        o.append(row)
    if show: print('fr barb(x,y,z) box | trunk mm at x | L along roll bend | R along roll bend'); [print(q) for q in o]
    return o
if __name__ == '__main__':
    r0, p0 = [x[0] for x in load(P / 'work/claude/clips1.npz')['Standing']]; s, t = At.build('ax1', (r0, p0), skel.rest()); out = P / 'work/claude/try_ax1.npz'; np.savez(out, **{'Attack|R': s.r, 'Attack|p': s.p, 'Attack|s': t}); measure(out)
