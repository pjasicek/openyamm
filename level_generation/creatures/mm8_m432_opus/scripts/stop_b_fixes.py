"""stop_b_fixes.py go: three small additions after the lead's review of STOP B, on corners that exist already; the UVs of everything else stay frozen. Run once, after buckle_backs.py; what it changes is kept in work/frozen/before_stop_b_fixes/.
1. a dark lid on the open top of each sole (the bright floor showed between boot and sole); it takes the slots of boot faces that lie flat inside the sole and are never seen, so the count stays
2. backs for the hair faces that were seen from inside through the slits between the locks
3. the socket `Spell`: 3 cm in front of the open palm, so that the player sees it on the middle of the palm at the release"""
import shutil, sys
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[1]; Z = P / 'work/frozen'
HAIR = [int(x) for x in (P / 'scripts/hair_backs.txt').read_text().split()]      # faces of the rig, from slit3.py
b = dict(np.load(Z / 'geo_Body.npz')); h = dict(np.load(Z / 'geo_Head.npz')); g = dict(np.load(Z / 'rig.npz')); c = dict(np.load(Z / 'clips.npz')); pn = [str(x) for x in g['parts']]; V = g['v']; mats = lambda q: q['mat'].astype(str)
assert len(b['f']) == 7683 and len(h['f']) == 3819, 'already done'
dark = np.flatnonzero((b['part'] == pn.index('Collar')) & (mats(b) == 'dark'))[0]; uv = b['uv'][dark].mean(0) + (b['uv'][dark] - b['uv'][dark].mean(0)) * .3
for s in 'LR':
    F = b['ri'][b['part'] == pn.index('Sole.' + s)]; e = {(t[i], t[(i + 1) % 3]) for t in F for i in range(3)}; nx = {a: d for a, d in e if (d, a) not in e}; pos = {tuple(V[i].round(5)): i for i in nx}
    pts = V[sorted(nx)]; print(s, 'open edges', len(nx), 'corners', len(pos))
    L = [next(iter(nx))]
    while nx[L[-1]] != L[0]: L.append(nx[L[-1]])
    assert len(L) == len(nx) == 24, 'one ring expected'
    L = L[::-1]; heel = int(np.argmax([V[i][1] for i in L])); L = L[heel:] + L[:heel]; T = []; i, j = 0, len(L)      # zigzag from heel to toe
    while j - i > 2:
        T.append((L[i], L[i + 1], L[j - 1])); i += 1
        if j - i > 2: T.append((L[i], L[j - 2], L[j - 1])); j -= 1
    T = np.array(T); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); print('  lid', len(T), 'faces, up', (n[:, 2] > 0).sum())
    assert (n[:, 2] > 0).all()
    k = np.flatnonzero(b['part'] == pn.index('Boot.' + s)); q = V[b['ri'][k]]; m = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); m /= np.linalg.norm(m, axis=1)[:, None]; ring = V[L][:, :2]
    rim = np.array([np.linalg.norm(ring[None] - x[:, None, :2], axis=2).min() for x in q]); lidz = np.array([V[L][np.argmin(np.linalg.norm(ring - x.mean(0)[:2], axis=1))][2] for x in q]); ok = (m[:, 2] < -.9) & (q[..., 2].max(1) < lidz + .001); o = k[ok][np.argsort(-rim[ok])][:len(T)]; print('  hidden boot faces', ok.sum(), 'taken', len(o))
    free = len(o); add = len(T) - free
    for a, t in zip(o, T): b['f'][a] = b['ri'][a] = t; b['uv'][a] = uv; b['n'][a] = [0, 0, 1]; b['part'][a] = pn.index('Sole.' + s); b['mat'][a] = 'dark'; b['lin'][a] = b['lin'][dark]; b['inner'][a] = b['inner'][dark]; g['f'][b['fid'][a]] = t; g['mat'][b['fid'][a]] = 'dark'
    if add:
        t = T[free:]; new = dict(f=t, ri=t, uv=np.tile(uv, (add, 1, 1)), n=np.tile([0, 0, 1.], (add, 3, 1)), part=np.full(add, pn.index('Sole.' + s)), mat=np.full(add, 'dark'), lin=np.full(add, b['lin'][dark]), inner=np.full(add, b['inner'][dark]), fid=np.arange(len(g['f']), len(g['f']) + add)); b = {x: (np.concatenate([v, new[x].astype(v.dtype)]) if x in new else v) for x, v in b.items()}; g['f'] = np.concatenate([g['f'], t]); g['mat'] = np.concatenate([g['mat'], np.full(add, 'dark').astype(g['mat'].dtype)])
at = {int(x): i for i, x in enumerate(h['fid'])}; k = np.array([at[x] for x in HAIR]); assert (h['part'][k] == pn.index('Hair')).all(); r = [0, 2, 1]
new = dict(f=h['f'][k][:, r], ri=h['ri'][k][:, r], uv=h['uv'][k][:, r], n=-h['n'][k][:, r], part=h['part'][k], mat=h['mat'][k], lin=h['lin'][k], inner=np.ones(len(k)), fid=np.arange(len(g['f']), len(g['f']) + len(k)))
g['f'] = np.concatenate([g['f'], new['ri']]); g['mat'] = np.concatenate([g['mat'], h['mat'][k].astype(g['mat'].dtype)]); h = {x: (np.concatenate([v, new[x].astype(v.dtype)]) if x in new else v) for x, v in h.items()}
nm = [str(x) for x in g['names']]; s_, j = nm.index('Spell'), nm.index('B_L_Hand'); H = g['handL']; new_p = H[0] + H[1] * .085 - H[2] * .010 + H[3] * .050; off = g['R'][j].T @ (new_p - g['pos'][j]); print('socket moved', np.linalg.norm(new_p - g['pos'][s_]).round(4)); g['pos'][s_] = new_p
for x in list(c):
    if x.endswith('|p'): c[x][:, s_] = c[x][:, j] + c[x[:-1] + 'R'][:, j] @ off
print('Body', b['f'].shape, 'Head', h['f'].shape, 'rig', g['f'].shape)
if 'go' in sys.argv:
    k = Z / 'before_stop_b_fixes'; k.mkdir(); [shutil.copy2(Z / f'{x}.npz', k) for x in ('geo_Body', 'geo_Head', 'rig', 'clips')]
    for x, d in (('geo_Body', b), ('geo_Head', h), ('rig', g), ('clips', c)): np.savez(Z / f'{x}.npz', **d)
    for x in ('Body', 'Head'): (P / f'work/raster_{x}_2048.npz').touch()      # the texels stay as they were
