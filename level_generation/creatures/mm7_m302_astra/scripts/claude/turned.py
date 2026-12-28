"""turned.py <glb>: lesson 18, after mm7_m430_astra/claude/turned.py: share of the area of beard, vest hem, wool and vest that faces against its own skinned normals, every key of every clip (the game draws it dark or leaves it out); over 10 % = folded over"""
from ren import *
f = Fig(sys.argv[1], club=False); PARTS = dict(beard=['beard'], locks=['lock', 'tache'], hem=['edge'], armholes=['Larmhole', 'Rarmhole'], vest=['vest'], cap=['hook'], sleeves=['Lsleeve', 'Rsleeve']); tags = f.parts[f.F[:, 0]]; sel = {k: np.isin(tags, v) for k, v in PARTS.items()}; assert all(v.any() for v in sel.values()), {k: int(v.sum()) for k, v in sel.items()}
bad = 0
for clip, sec, fps in (('Standing', 1.8, 30), ('Walking', 1, 48), ('Jog', .7, 48), ('Attack', 1.5, 30), ('Fidget', 2.5, 30), ('Hit', .625, 30), ('Death', 1.2, 30), ('Dead', 0, 1)):
    n = round(sec * fps) + 1; r = {k: [] for k in sel}
    for i in range(n):
        X, N = f.pose(f.at(clip, i / fps)); t = X[f.F]; a = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); A = np.linalg.norm(a, axis=1); w = (a * N[f.F].sum(1)).sum(1) < 0
        for k, m in sel.items(): r[k].append(100 * A[m & w].sum() / A[m].sum())
    bad += sum(max(v) > 10 for v in r.values()); print(f'{clip:9s}{n:4d} keys | ' + ' | '.join(f'{k} {max(v):.1f}% at {int(np.argmax(v))}' for k, v in r.items()), flush=True)
print('PASSED: nothing over 10 %' if not bad else f'FAIL {bad} over 10 %')
