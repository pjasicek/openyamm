"""frames.py <level>=<shape.npz> ...: every frame of every clip from 11 sides, each level against LOD0 at half the pixel the game shows there: outline that differs (% of the body), pixels where one looks THROUGH him although LOD0 is closed there (two pixels inside), parts poked through others (shape.py), area of each part against LOD0"""
import collections, multiprocessing, sys; A = sys.argv[1:]; sys.argv[1:] = ['1']; import shape as S; from src import *
def one(a):
    q, step = a; out, xor, area, lost = S.pics((q, step, 4)); x0 = np.ascontiguousarray(S.posed(V, W, [q])[0]); x1 = np.ascontiguousarray(S.posed(S._J['x'], S._J['w'], [q])[0]); f0, f1 = np.ascontiguousarray(FC, np.int32), np.ascontiguousarray(S._J['f'], np.int32); part = np.zeros((2, len(S.G))); hole = []; at = np.zeros(len(FC), int)
    for v, d in enumerate(S.VIEWS):
        p = np.r_[x0, x1] @ d.reshape(3, 3)[1:].T; lo = np.ascontiguousarray(p.min(0) - step); w, h = (np.ptp(p, axis=0) / step + 4).astype(int); i0 = S.idmap(x0, f0, d, step, lo, w, h).reshape(h, w); a0 = S._J['g0'][i0]; a1 = S._J['g'][S.idmap(x1, f1, d, step, lo, w, h)].reshape(h, w); k = S.core(a0 >= 0, 4) & (a1 < 0); np.add.at(at, i0[k], 1); hole.append(int(k.sum())); part[0] += np.bincount(a0[a0 >= 0], minlength=len(S.G)); part[1] += np.bincount(a1[a1 >= 0], minlength=len(S.G))
    return q, 100 * xor / area, out.sum(1), part, max(hole), sum(hole), at
if __name__ == '__main__':
    ps = S.poses(True)
    for a in A:
        lv, f = a.split('='); lv = int(lv); m = dict(np.load(f)); S._J.update(x=m['v'], f=m['f'], g=S.gid(m['lab']), w=m['w'], g0=S.gid(FN))
        with multiprocessing.get_context('fork').Pool(16) as p: R = p.map(one, [(q, S.MM[lv] / 2000) for q in ps], 4)
        by = collections.defaultdict(list); [by[r[0][0]].append(r) for r in R]; print(f'LOD{lv} {len(m["f"])} triangles, {len(ps)} frames x {len(S.VIEWS)} views, numbers in shown pixels\n   outline differs %, mean / worst:', '; '.join(f'{k} {np.mean([r[1] for r in w]):.1f} / {max(r[1] for r in w):.1f}' for k, w in by.items()))
        w = sorted(((r[4] / 4, *r[0]) for r in R), reverse=True)[:4]; print(f'   looked through: {sum(r[5] for r in R) / 4 / len(ps) / len(S.VIEWS):.2f} px a view, worst view', w); at = sum(r[6] for r in R); c = collections.Counter(); [c.update({str(FN[i]): int(at[i])}) for i in np.flatnonzero(at)]; print('      where LOD0 shows', [(k, v // 4) for k, v in c.most_common(6)], [(V[FC[i]].mean(0).round(2).tolist(), str(FN[i]), int(at[i]) // 4) for i in np.argsort(-at)[:5]])
        for b, (n, o) in enumerate(S.BADP):
            w = sorted(((int(r[2][b]) / 4, *r[0]) for r in R), reverse=True); t = sum(z[0] for z in w)
            if t > 5: print(f'   {n} through {o}: {t:.0f} px in all, worst frames (all views)', w[:3])
        T = sum(r[3] for r in R); print('   area shown against LOD0:', {n: round(float(T[1][i] / max(T[0][i], 1)), 2) for i, (n, _) in enumerate(S.G)})
