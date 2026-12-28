"""search.py <generations> <out.json> [start.json]: looks for the numbers of the blow (attack.json, "ax1") that turn the wrists least per frame, keep the hook on one smooth way behind the back
and let it sink on after the hit; the hit itself (frame, place, aim) is held. Evolution strategy over the keys between .5 and 1.25 s."""
import sys, json, os
os.environ['OPENBLAS_NUM_THREADS'] = os.environ['OMP_NUM_THREADS'] = '1'
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import attack as At, io, contextlib
from solve import *
from kit import clips as load
from multiprocessing import Pool
r0, p0 = [x[0] for x in load(P / 'work/claude/clips1.npz')['Standing']]; bv = np.load(P / 'work/claude/bill.npz')['v']; tv = bv[bv[:, 0].argmax()]
# name, key index, component, start offset sigma: every number is an offset to attack.json (or to the start file)
KEYS = [('swing', i, 1, 6.) for i in range(3, 9)] + [('pitch', i, 1, 5.) for i in range(4, 11)] + [('shift', i, c, .04) for i in (4, 5, 6, 7, 8, 9, 10) for c in (1, 2, 3)] + [('elbowL', i, c, .4) for i in (1, 2, 4, 5) for c in (1, 2, 3)] + [('elbowR', i, c, .4) for i in (5, 6, 7, 8) for c in (1, 2, 3)] + [('twist', i, 1, 6.) for i in (2, 3)] + [('bow', 2, 1, 4.)] + [('span', i, 1, .02) for i in (2, 3)]
def make(x, base):
    o = json.loads(json.dumps(base))
    for v, (k, i, c, s) in zip(x, KEYS): o[k][i][c] = o[k][i][c] + float(v) * s
    o['bow'][2][1] = float(np.clip(o['bow'][2][1], 0, 22)); o['twist'][2][1] = float(np.clip(o['twist'][2][1], 0, 45)); o['span'][2][1] = max(.19, o['span'][2][1]); o['span'][3][1] = max(.19, o['span'][3][1]); return o
def look(over):
    Body.easy = over.get('easy', 20)
    with contextlib.redirect_stdout(io.StringIO()): s, t = At.build('ax1', (r0, p0), skel.rest(), over=over)
    r, p = s.r, s.p; H = 1.74; o = {}; sw = IX['Sword']; tip = p[:, sw] + r[:, sw] @ tv; o['tip'] = tip; hd = p[:, IX['B_Head']] + r[:, IX['B_Head']] @ A([0, -.03, .09])
    for k, sg in (('L', 1), ('R', -1)):
        i = f'B_{k}_'; f = r[:, IX[i + 'Forearm']]; q = np.swapaxes(f, 1, 2) @ r[:, IX[i + 'Hand']]; o['j' + k] = np.r_[0, np.degrees(Ro.from_matrix(np.swapaxes(q[:-1], 1, 2) @ q[1:]).magnitude())]; fd = un(p[:, IX[i + 'Hand']] - p[:, IX[i + 'Forearm']]); o['b' + k] = np.degrees(np.arccos((fd * r[:, IX[i + 'Hand']][:, :, 1]).sum(1).clip(-1, 1))); o['v' + k] = np.r_[0, np.linalg.norm(np.diff(p[:, IX[i + 'Hand']], axis=0), axis=1) * 30 / H]
        for m in ('UpperArm', 'Forearm', 'ForearmTwist'): u = r[:, IX[i + m]]; o[m + k] = np.r_[0, np.degrees(Ro.from_matrix(u[1:] @ np.swapaxes(u[:-1], 1, 2)).magnitude())]
        a, b = p[:, IX[i + 'Forearm']], p[:, IX[i + 'Hand']]; u = np.clip(((hd - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1), 0, 1); o['h' + k] = np.linalg.norm(a + (b - a) * u[:, None] - hd, axis=1); o['e' + k] = a[:, 2] - p[:, IX[i + 'UpperArm'], 2]
    J = lambda m: p[:, IX[m]]; bx = bv[:, 0]; ends = [p[:, sw] + r[:, sw] @ A([x, 0, 0]) for x in (bx.min(), bx.max())]
    o['leg'] = np.minimum.reduce([np.minimum(seg(ends[0], ends[1], J(f'B_{k}_Thigh'), J(f'B_{k}_Calf')) - .125, seg(ends[0], ends[1], J(f'B_{k}_Calf'), J(f'B_{k}_Foot')) - .10) for k in 'LR'] + [seg(J(f'B_{h}_Forearm'), J(f'B_{h}_Hand') + r[:, IX[f'B_{h}_Hand']] @ A([0, .09, 0]), J(f'B_{k}_Thigh'), J(f'B_{k}_Calf')) - .150 for k in 'LR' for h in 'LR'])
    hp = p[:, sw][:, None] + (r[:, sw] @ np.array([[x, 0, 0] for x in np.linspace(bx.min(), .45, 22)]).T).swapaxes(1, 2); o['body'] = np.zeros(len(r))      # the wood against belly and chest: ellipses about the spine, 3 cm for the wood itself
    for j0, j1 in (('B_Pelvis', 'B_Spine'), ('B_Spine', 'B_Spine1'), ('B_Spine1', 'B_Spine2')):
        a = J(j0); d = J(j1) - a; L_ = np.linalg.norm(d, axis=1); d = d / L_[:, None]; q = hp - a[:, None]; t_ = (q * d[:, None]).sum(2); rx = r[:, IX[j0]][:, :, 0]; rx = un(rx - d * (rx * d).sum(1)[:, None]); ry = np.cross(d, rx); e = np.hypot((q * rx[:, None]).sum(2) / .205, (q * ry[:, None]).sum(2) / .165); o['body'] = np.maximum(o['body'], np.where((t_ > -.05) & (t_ < L_[:, None] + .03), (1 - e) * .165, 0).max(1))
    for k in 'LR':
        u = r[:, IX[f'B_{k}_UpperArm']] @ un(s.B[IX[f'B_{k}_Forearm']] - s.B[IX[f'B_{k}_UpperArm']]); rel = r[1:, IX[f'B_{k}_UpperArm']] @ np.swapaxes(r[:-1, IX[f'B_{k}_UpperArm']], 1, 2); sw_ = align(u[:-1], u[1:]); o['s' + k] = np.r_[0, np.degrees(Ro.from_matrix(np.swapaxes(sw_, 1, 2) @ rel).magnitude())]
    for k in 'LR':      # turn of the upper arm about itself over a tenth of a second, as the gate scan.py measures it
        a = un(p[:, IX[f'B_{k}_Forearm']] - p[:, IX[f'B_{k}_UpperArm']]); R_ = r[:, IX[f'B_{k}_UpperArm']]; q = Ro.from_matrix(R_[1:] @ np.swapaxes(R_[:-1], 1, 2)).as_rotvec(degrees=True); o['t' + k] = np.abs(np.convolve((q * a[:-1]).sum(1), np.ones(3), 'valid'))
    o['vt'] = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30 / H]; ax = r[:, sw][:, :, 0]; o['ax'] = ax; o['w'] = np.r_[0, np.degrees(np.arccos((ax[1:] * ax[:-1]).sum(1).clip(-1, 1)))]; o['s'] = s; hv = p[:, sw][:, None] + (r[:, sw] @ bv[::7].T).swapaxes(1, 2); o['zmin'] = hv[:, :, 2].min(1); o['hd'] = np.linalg.norm(hv - hd[:, None], axis=2).min(1); return o
def seg(a, b, c, d):
    """least distance between two segments, frame by frame"""
    s_ = np.linspace(0, 1, 13); p = a[:, None] + (b - a)[:, None] * s_[None, :, None]; q = c[:, None] + (d - c)[:, None] * s_[None, :, None]; return np.linalg.norm(p[:, :, None] - q[:, None], axis=3).min((1, 2))
AIM = np.array([9.4, 6.2, 4.4, 3.2, 2.4, 1.9, 1.7, 1.9])
def cost(o, ref):
    pos = lambda x: np.maximum(0, x); c = {}; k = slice(8, 42)
    c['jump'] = sum((pos(o['j' + s] - 27) ** 2).sum() + 6 * (pos(o['j' + s] - 32) ** 2).sum() for s in 'LR') * .35
    c['bend'] = sum((pos(o['b' + s] - 55) ** 2).sum() for s in 'LR') * .05
    c['arm'] = sum((pos(o[m + s] - 30) ** 2).sum() for s in 'LR' for m in ('UpperArm', 'Forearm')) * .4
    c['after'] = ((o['vt'][25:33] - AIM) ** 2 * [1, 1, 1, 1, 1, 1, .4, .1]).sum() * 9
    d = np.diff(o['tip'][:, 2]); c['sink'] = (pos(d[25:30] + .012) ** 2).sum() * 9e4 + (pos(.36 - o['zmin'][24:34]) ** 2).sum() * 6e4; c['side'] = pos(o['tip'][24:33, 0] - .95).sum() * 60 + (pos(o['tip'][26:32, 1] + 1.0)).sum() * 60
    c['hit'] = np.linalg.norm(o['tip'][24] - ref['tip'][24]) ** 2 * 5e4 + np.degrees(np.arccos((o['ax'][24] @ ref['ax'][24]).clip(-1, 1))) ** 2 * .25
    c['hand'] = sum((pos(o['v' + s] - 6.3) ** 2).sum() for s in 'LR') * 60 + pos(5.6 - max(o['vL'].max(), o['vR'].max())) ** 2 * 80; c['peak'] = pos(13. - o['vt'].max()) ** 2 * 25 + (24 - o['vt'].argmax()) ** 2 * 10 + pos(o['vt'][23] + .4 - o['vt'][24]) ** 2 * 12
    t = o['tip'][11:27]; c['loop'] = (np.diff(t[:11], 3, axis=0) ** 2).sum() * 1500; a = np.diff(o['tip'][13:22], axis=0); u = a / np.linalg.norm(a, axis=1)[:, None]; c['corner'] = (pos(np.degrees(np.arccos((u[1:] * u[:-1]).sum(1).clip(-1, 1))) - 38) ** 2).sum() * .05 + pos(1.6 - o['vt'][14:22]).sum() * 6
    q = o['tip'][23:37]; c['round'] = (np.diff(q, 3, axis=0)[2:] ** 2).sum() * 700; a = np.diff(q, axis=0)[1:]; u = a / np.linalg.norm(a, axis=1)[:, None]; c['corner2'] = (pos(np.degrees(np.arccos((u[1:] * u[:-1]).sum(1).clip(-1, 1))) - 42) ** 2 * np.minimum(1, np.linalg.norm(a[1:], axis=1) / .06)).sum() * .04
    c['body'] = (np.maximum(0, o['body'][3:46]) ** 2).sum() * 4e4
    c['leg'] = (pos(-o['leg'][16:44]) ** 2).sum() * 3e4; c['spin'] = sum((pos(o['s' + s] - 28) ** 2).sum() for s in 'LR') * .5 + sum((pos(o['t' + s] - 30) ** 2).sum() for s in 'LR') * 2
    c['head'] = sum((pos(ref['h' + s][3:40] - .004 - o['h' + s][3:40]) * (o['h' + s][3:40] < .24)).sum() for s in 'LR') * 900 + (pos(.17 - o['hd'][3:46]) ** 2).sum() * 2e4; c['elbow'] = sum((pos(o['e' + s][14:42] - np.maximum(ref['e' + s][14:42], .0)) ** 2).sum() for s in 'LR') * 900
    return c
def f(a): x, base, ref = a; o = look(make(x, base)); return sum(cost(o, ref).values()) + .15 * (x ** 2).sum()
def table(o):
    print('fr  tip                 | vt   vL   vR  | turn | jumpL R | bendL R | upper L R | fore L R')
    for i in range(10, 42): print(f"{i:2d} {o['tip'][i].round(2)}  | {o['vt'][i]:4.1f} {o['vL'][i]:4.1f} {o['vR'][i]:4.1f} | {o['w'][i]:3.0f} | {o['jL'][i]:3.0f} {o['jR'][i]:3.0f} | {o['bL'][i]:3.0f} {o['bR'][i]:3.0f} | {o['UpperArmL'][i]:3.0f} {o['UpperArmR'][i]:3.0f} | {o['ForearmL'][i]:3.0f} {o['ForearmR'][i]:3.0f}")
    print('wood in the body', (o['body'] * 1e3).round(0)[20:40], 'tenth of a second', o['tL'].max().round(1), o['tR'].max().round(1), 'spin', o['sL'].max().round(1), o['sR'].max().round(1)); print('largest jump', o['jL'].max().round(1), 'at', o['jL'].argmax(), o['jR'].max().round(1), 'at', o['jR'].argmax(), 'hand speed', o['vL'].max().round(1), o['vR'].max().round(1))
if __name__ == '__main__':
    gen, out = int(sys.argv[1]), sys.argv[2]; T = At.T; b0 = {**T['all'], **T['ax1']}; ref = look({}); ref.pop('s'); base = json.loads(json.dumps({**b0, **(json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else {})}))
    if gen == 0: o = look(base); table(o); print({k: round(float(v), 1) for k, v in cost(o, ref).items()}); np.savez(P / 'work/claude/try_lab.npz', **{'Attack|R': o['s'].r, 'Attack|p': o['s'].p, 'Attack|s': np.arange(49) / 30}); sys.exit()
    rng = np.random.default_rng(int(os.environ.get('SEED', 1))); n = len(KEYS); lam = 32; mu = 10; w = np.log(mu + .5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); m = np.zeros(n); C = np.ones(n); sig = float(os.environ.get('SIG', .5)); mue = 1 / (w ** 2).sum(); cs = (mue + 2) / (n + mue + 5); ds = 1 + cs; cc = 4 / (n + 4); c1 = 2 / ((n + 1.3) ** 2 + mue) * (n + 2) / 3; cm = min(1 - c1, 2 * (mue - 2 + 1 / mue) / ((n + 2) ** 2 + mue) * (n + 2) / 3); ps = pc = np.zeros(n); chi = np.sqrt(n) * (1 - 1 / (4 * n)); best = (1e18, None)
    with Pool(10) as pool:
        for g in range(gen):
            z = rng.standard_normal((lam, n)); x = m + sig * z * np.sqrt(C); x[0] = m; c = np.array(pool.map(f, [(q, base, ref) for q in x], chunksize=1)); k = np.argsort(c)
            if c[k[0]] < best[0]: best = (c[k[0]], x[k[0]].copy()); Path(out).write_text(json.dumps(make(best[1], {q: base[q] for q in {**{kk[0]: 0 for kk in KEYS}, 'spread': 0, 'loop': 0, 'easy': 0} if q in base})))
            y = (x[k[:mu]] - m) / sig; yw = w @ y; m = m + sig * yw; ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mue) * yw / np.sqrt(C); hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * g + 2)) < (1.4 + 2 / (n + 1)) * chi; pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * mue) * yw; C = (1 - c1 - cm) * C + c1 * pc ** 2 + cm * (w @ y ** 2); sig *= np.exp(cs / ds * (np.linalg.norm(ps) / chi - 1))
            if g % 5 == 0 or g == gen - 1: print(g, c[k[0]].round(1), best[0].round(1), sig.round(3), flush=True)
