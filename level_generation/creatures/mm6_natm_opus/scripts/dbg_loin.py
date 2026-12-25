"""What holds the front cloth away from the legs in Standing: joints at rest against the settled ones, and which points are pushed where."""
import sys
sys.argv = ['x']
from sim import *
q = np.load(TMP / 'sim_Standing.npz'); R, p = q['Standing|R'], q['Standing|p']; k, s, hF = NETS[1]; M = rel(R, s.par)[0]; hang = (s.X0 - Bp[s.par]) @ M.T + p[0, s.par]; print('hang (as modelled) middle chain', hang[1].round(3).tolist()); print('settled middle chain', q['X_1'][1].round(3).tolist()); print('left chain settled', q['X_1'][0].round(3).tolist(), 'right', q['X_1'][2].round(3).tolist())
VA = allv(R[:1], p[:1])[0]; T, hT = Tree(VA, BODY['loin']), Tree(VA, hF); BD = s.body(R[:1], p[:1])[0]
for nm, X in (('as modelled', hang), ('settled', q['X_1'])):
    Y = s.verts(X, M, BD); dd, i, a, _, nn = T.near(Y, .10); so = ((Y - a) * nn).sum(1); so = np.where(i < 0, 9, np.where(so < 0, -dd, dd)); o = np.argsort(so - s.need)[:8]; print(nm); [print('   point rest', s.V0[v].round(3).tolist(), 'now', Y[v].round(3).tolist(), 'fixed share', round(float(s.w0[v]), 2), 'distance mm', round(1e3 * float(so[v])), 'wanted', round(1e3 * float(s.need[v]), 1), 'from', BASE[BODY['loin'][i[v]][0]], 'way out', nn[v].round(2).tolist()) for v in o]
X = hang.copy(); print('one push from the modelled pose moves the joints by mm', (1e3 * np.linalg.norm(s.push(X, M, T, hT, .004, BD)[0] - X, axis=2)).round().tolist())
print('settling from the modelled pose:'); X = hang.copy(); Vl = X * 0; dt = 1 / 240; NEAR = 0
for q_ in range(121):
    X1 = X + Vl * dt + (np.array([0, 0, -9.8]) - s.drag * Vl) * dt * dt; X1[:, 0] = hang[:, 0]; X1 = s.solve(X1, hang, M, T, hT, .004, body=BD); Vl = (X1 - s.acc * .8 - X) / dt * .9; X = X1
    if q_ in (0, 1, 3, 10, 30, 60, 120):
        Y = s.verts(X, M, BD); dd, i, a, _, nn = T.near(Y, .10); so = ((Y - a) * nn).sum(1); so = np.where(i < 0, 9, np.where(so < 0, -dd, dd)); m = np.where((so < s.need) & (s.w0 <= .45), s.need - so, 0); v = m.argmax(); H = M @ s.hint; print('  step', q_, 'tips', X[:, -1].round(3).tolist(), 'pushes mm', (1e3 * np.linalg.norm(s.acc, axis=2)).round(1).max(0).tolist(), 'worst point', s.V0[v].round(2).tolist(), 'at', Y[v].round(3).tolist(), 'mm', round(1e3 * float(m[v]), 1), 'by', 'leg fur' if BODY['loin'][i[v]].max() >= PO else 'skin', 'out', nn[v].round(2).tolist())
