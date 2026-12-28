"""clipcheck.py: numbers for the clip points of panel 1 (P3 to P9): old clips (work/panel1_keep) beside the new ones."""
from rt import *
r = Rig(); ix = r.ix; O, N = np.load(P / 'work/panel1_keep/clips.npz'), np.load(P / 'work/clips.npz'); part = np.array(r.PN)[r.part]; dom = np.array(r.NM)[r.W.argmax(1)]
def rate(R, j): return np.degrees(Ro.from_matrix(np.einsum('nij,nkj->nik', R[1:], R[:-1]).reshape(-1, len(r.NM), 3, 3)[:, ix[j]] if False else np.einsum('nij,nkj->nik', R[1:, ix[j]], R[:-1, ix[j]])).magnitude())
f0 = lambda a: ' '.join(f'{x:3.0f}' for x in a)
for lab, C in (('old', O), ('new', N)):
    R, p = C['Attack|R'], C['Attack|p']; print(f'{lab} Attack turn per frame into f16..28: left hand  {f0(rate(R, "B_L_Hand")[15:28])}\n    left forearm {f0(rate(R, "B_L_Forearm")[15:28])}'); [print(f'    right finger {k} tip {f0(rate(R, f"B_R_Finger{k}3")[20:32])}  (into f21..32)') for k in (2, 3, 4, 5)]
    print('    right palm at f22', p[22, ix['B_R_Hand']].round(3), 'chest turn', rate(R, 'B_Spine2')[18:24].round(0))
    for c, a, b in (('Cast', 20, 34), ('Death', 0, 26)): R, p = C[c + '|R'], C[c + '|p']; j = [ix[f'B_Goatee{i}'] for i in (1, 3)]; tip = p[:, j[1]] - .045 * R[:, j[1]][:, :, 0]; e = (tip - p[:, j[0]]); print(f'    {c} beard tip ahead of its root, mm: {f0(-e[a:b, 1] * 1000)}'); print(f'          turn per frame: {f0(rate(R, "B_Goatee3")[a:b])}')
    R, p = C['Death|R'], C['Death|p']; V = r.skin(R, p); tip = V[:, part == 'TailArrow'].mean(1); s = np.linalg.norm(np.diff(tip, axis=0), axis=1) * 1000; print('    Death arrow mm per frame', f0(s[:26])); sk = (part == 'Skin') & np.isin(dom, ['B_Head']); hn = np.char.find(part.astype(str), 'Horn') >= 0; print('    lowest head skin / horn at the end mm', round(float(V[-1, sk, 2].min() * 1000)), round(float(V[-1, hn, 2].min() * 1000)), '| lowest of all per frame', f0(V[:, :, 2].min(1) * 1000))
print('hit pose moved mm (right arm, trunk): ', {c: round(float(np.abs(O[c + '|p'][k] - N[c + '|p'][k])[[ix[x] for x in ('B_Pelvis', 'B_Spine2', 'B_Head', 'B_R_Hand')]].max() * 1000), 1) for c, k in (('Attack', 22), ('Cast', 24))})
