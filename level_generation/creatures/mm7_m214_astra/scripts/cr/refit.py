"""Last round (review of the finished model): moves of vertices, weights and new joints on the finished rig, without a change of the triangles - so UVs and paint stay. Runs after clear.py; shot.py follows.
Neck wider under the jaw and turned over four joints, elbow and bracer rim (elbow.json, solved by elbow.py), limbs of the bow with three joints each. refit.py: work/cr/rig_tall.npz -> work/rig.npz"""
import json, sys
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); LIMB = (.175, .300, .425)       # joints of a limb, m from the grip along the bow
def load(): return {k: v.copy() for k, v in np.load(P / 'work/cr/rig_tall.npz', allow_pickle=True).items()}
def tags(g): return np.array([str(x) for x in g['parts']])[g['part']], np.array([str(x) for x in g['mats']])[g['mat']]
def normals(g, vs):
    """new normals for the moved vertices: the old ones turned by the change of the faces round them"""
    F = g['f']; on = np.isin(F, vs).any(1); f = F[on]
    def raw(v):
        n = np.zeros_like(v); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, k], q) for k in range(3)]; return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    return raw
def neck(g, names):
    """the native neck is 56 px of 828 wide between jaw and collar (14 pixels of the bitmap), ours was 42: out to 53, at the back and side only - jaw, chin and throat stay. Weights from the height alone in the middle column"""
    PT, MT = tags(g); F = g['f']; sk = np.zeros(len(g['v']), bool); sk[np.unique(F[MT == 'Skin'])] = True; v = g['v']; x, y, z = v.T; ix = {n: i for i, n in enumerate(names)}; arm = g['w'][:, [ix[f'B_{s}_{n}'] for s in 'LR' for n in ('UpperArm', 'Pauldron')]].sum(1)
    on = sk & np.isin(PT, ('Neck', 'Head', 'Chest')) & (np.abs(x) < .10) & (z > 1.445) & (z < 1.575) & (y > -.050) & (y < .065) & (arm < .05)
    now = np.interp(z, [1.45, 1.46, 1.47, 1.48, 1.49, 1.50, 1.51, 1.52, 1.53, 1.54, 1.55, 1.56], [.110, .094, .0715, .0585, .048, .045, .044, .045, .0465, .0505, .0555, .060]); want = np.interp(z, [1.45, 1.46, 1.47, 1.48, 1.49, 1.50, 1.51, 1.52, 1.53, 1.54, 1.55, 1.56], [.110, .0955, .0785, .0685, .0615, .0572, .0555, .0550, .0552, .0565, .0580, .0605]); k = want / now
    k = 1 + (k - 1) * ss(-.030, .002, y); d = np.where(on, x * (k - 1), 0); v[:, 0] += d; return np.flatnonzero(np.abs(d) > 1e-5)
def collar(g, v0):
    """the collar goes out together with the neck, as far as the neck beside it: the two lie against each other as before and the cloth covers what it covered. Its two front edges stay where they were: the opening at the throat gets no wider. Pressing the neck in under the rim instead made it a funnel"""
    from scipy.spatial import cKDTree
    PT, MT = tags(g); F, v = g['f'], g['v']; d = v - v0; sk = np.unique(F[(MT == 'Skin') & np.isin(PT[F[:, 0]], ('Neck', 'Chest', 'Head'))]); sk = sk[(v0[sk, 2] > 1.42) & (v0[sk, 2] < 1.54)]; c = np.unique(F[np.isin(MT, ('Vest', 'Edge'))]); c = c[(v0[c, 2] > 1.42) & (np.abs(v0[c, 0]) < .16)]
    s, i = cKDTree(v0[sk]).query(v0[c], k=6); w = 1 / (s + .002) ** 2; w /= w.sum(1)[:, None]; m = np.einsum('nk,nkc->nc', w, d[sk[i]]) * (ss(.060, .016, s[:, 0]) * ss(-.030, .002, v0[c, 1]))[:, None]; v[c] += m; print('collar goes out by up to mm', round(1000 * float(np.linalg.norm(m, axis=1).max()), 1)); return c[np.linalg.norm(m, axis=1) > 1e-5]
def weights_neck(g, names):
    """chest -> neck -> twist joint -> head, spread evenly over the height of the neck: a turn of 77 degrees is then never more than 26 between two joints"""
    PT, MT = tags(g); ix = {n: i for i, n in enumerate(names)}; sk = np.zeros(len(g['v']), bool); sk[np.unique(g['f'][MT == 'Skin'])] = True; x, y, z = g['v'].T; W = g['w']; ch = [ix[n] for n in ('B_Neck', 'B_NeckTwist', 'B_Head')]; s0 = W[:, ch].sum(1); on = sk & np.isin(PT, ('Neck', 'Head', 'Chest')) & (W[:, ix['B_Neck']] > .001)
    hd = W[:, ix['B_Head']] / np.maximum(s0, 1e-9)          # 0 at the bottom of the column, 1 on the skull
    a = np.clip(hd, 0, 1) * 2; B = np.stack([np.clip(1 - a, 0, 1), 1 - np.abs(a - 1), np.clip(a - 1, 0, 1)], 1); W[np.ix_(on, ch)] = (B * s0[:, None])[on]; return np.flatnonzero(on)
def four(W): i = np.argsort(-W, 1)[:, 4:]; W = W.copy(); np.put_along_axis(W, i, 0, 1); W[W < .012] = 0; return W / W.sum(1)[:, None]
def bones(g):
    names = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(names)}; par, pos, R = list(g['parent'].astype(int)), list(g['pos']), list(g['R']); n0 = len(names); bo = ix['Bow']
    names.append('B_NeckTwist'); par.append(ix['B_Neck']); a, b = g['pos'][ix['B_Neck']], g['pos'][ix['B_Head']]; pos.append(a.copy()); R.append(g['R'][ix['B_Neck']].copy())
    for s, S in ((1, 'Top'), (-1, 'Bottom')):
        q = bo
        for i, l in enumerate(LIMB): names.append(f'Bow{S}Limb{i + 1}'); par.append(q); q = len(names) - 1; yl = limb_y(g, bo, s * l); pos.append(g['pos'][bo] + g['R'][bo] @ np.array([0, yl, s * l])); R.append(g['R'][bo].copy())
        par[ix['Bow' + S]] = q
    g['names'], g['parent'], g['pos'], g['R'] = np.array(names), np.array(par), np.array(pos), np.array(R); g['w'] = np.c_[g['w'], np.zeros((len(g['w']), len(names) - n0))]; return names
def limb_y(g, bo, z):
    PT, MT = tags(g); b = (PT == 'Bow'); q = (g['v'][b] - g['pos'][bo]) @ g['R'][bo]; o = np.argsort(np.abs(q[:, 2] - z))[:16]; k = np.polyfit(q[o, 2] - z, q[o, 1], 1); return float(k[1])
def bow(g, names):
    PT, MT = tags(g); ix = {n: i for i, n in enumerate(names)}; bo = ix['Bow']; b = np.flatnonzero(PT == 'Bow'); z = ((g['v'][b] - g['pos'][bo]) @ g['R'][bo])[:, 2]; W = np.zeros((len(b), len(names)))
    for s, S in ((1, 'Top'), (-1, 'Bottom')):
        t = s * z; js = [bo] + [ix[f'Bow{S}Limb{i + 1}'] for i in range(3)]; e = [ss(l - .055, l + .055, t) for l in LIMB]; on = t >= 0; sh = [1 - e[0], e[0] - e[1], e[1] - e[2], e[2]]
        for j, h in zip(js, sh): W[on, j] += np.maximum(h, 0)[on]
    g['w'][b] = W / W.sum(1)[:, None]
def elbow(g, names):
    f = P / 'scripts/cr/elbow.json'
    if not f.exists(): return np.array([], int)
    q = json.loads(f.read_text()); ix = {n: i for i, n in enumerate(names)}; out = []
    for s in 'LR':
        m = 1 if s == 'R' else -1
        for r in q: i = r['id' + s]; g['v'][i] += np.array(r['d']) * [m, 1, 1]; w = np.zeros(len(names)); [w.__setitem__(ix[f'B_{s}_{k}'], x) for k, x in r['w'].items()]; g['w'][i] = w; out.append(i)
    return np.array(out)
def strap(g, names):
    """the skin under the shoulder straps moves with the strap that hides it and lies 5 mm deeper there: with its own weights a triangle came through when the arm is raised"""
    from scipy.spatial import cKDTree
    PT, MT = tags(g); F = g['f']; v = g['v']; sk = np.unique(F[MT == 'Skin']); sk = sk[(np.abs(v[sk, 0]) > .058) & (np.abs(v[sk, 0]) < .150) & (v[sk, 2] > 1.405)]; vt = np.unique(F[(MT == 'Vest') & (v[F].mean(1)[:, 2] > 1.38)]); d, k = cKDTree(v[vt]).query(v[sk], 3); n = g['n'][vt[k[:, 0]]]; under = ((v[sk] - v[vt[k[:, 0]]]) * n).sum(1) < .004; near = d[:, 0] < .030; a = sk[under & near]; d, k = d[under & near], k[under & near]
    w = 1 / np.maximum(d, 1e-4); w = w / w.sum(1)[:, None]; W = (g['w'][vt[k]] * w[:, :, None]).sum(1); g['w'][a] = W; g['v'][a] -= g['n'][a] * .005; e = np.array([1732, 1733]); g['v'][e] += g['n'][e] * .0045; a = np.r_[a, e]; print('skin under the straps', len(a), a.tolist()); return a
def vanes(g, names):
    """the feathers of the arrow in the hand begin 34 mm before the nock instead of 20: room for the two fingers on the string. Their front ends stay"""
    PT, MT = tags(g); F = g['f']; ar = names.index('Arrow'); i = np.unique(F[(PT[F[:, 0]] == 'Arrow.live') & (MT == 'fletch')]); q = (g['v'][i] - g['pos'][ar]) @ g['R'][ar]; a, b = q[:, 2].min(), q[:, 2].max(); q[:, 2] = np.interp(q[:, 2], [a, b], [a + .014, b]); g['v'][i] = g['pos'][ar] + q @ g['R'][ar].T; return i
def teeth(g):
    """the ivory teeth hang from the fur of the waistband, not below it"""
    PT, MT = tags(g); i = np.unique(g['f'][MT == 'Tooth']); g['v'][i, 2] += .010; return i
def main(out=P / 'work/rig.npz', parts=('neck', 'elbow', 'strap', 'vanes', 'teeth', 'bow')):
    g = load(); raw = normals(g, np.arange(len(g['v']))); v0 = g['v'].copy(); n0 = raw(v0); names = bones(g); mv = []
    if 'neck' in parts: mv.append(neck(g, names)); mv.append(collar(g, v0)); weights_neck(g, names)
    if 'elbow' in parts: mv.append(elbow(g, names))
    if 'strap' in parts: mv.append(strap(g, names))
    if 'vanes' in parts: mv.append(vanes(g, names))
    if 'teeth' in parts: mv.append(teeth(g))
    if 'bow' in parts: bow(g, names)
    g['w'] = four(g['w']); mv = np.unique(np.concatenate(mv)); near = np.unique(g['f'][np.isin(g['f'], mv).any(1)]); n1 = raw(g['v'])
    a, b = n0[near], n1[near]; c = np.cross(a, b); d = (a * b).sum(1); K = np.zeros((len(near), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -c[:, 2], c[:, 1], c[:, 2], -c[:, 0], -c[:, 1], c[:, 0]; Q = np.eye(3) + K + K @ K / np.maximum(1 + d, 1e-6)[:, None, None]; g['n'][near] = np.einsum('nij,nj->ni', Q, g['n'][near]); g['n'][near] /= np.linalg.norm(g['n'][near], axis=1)[:, None]
    np.savez(out, **g); print('REFIT joints', len(names), 'moved', len(mv), 'by up to mm', round(1000 * float(np.linalg.norm(g['v'] - v0, axis=1).max()), 1), 'triangles', len(g['f'])); return g
if __name__ == '__main__': main()
