"""The motion check in numbers on the finished game mesh, every frame, measured from work/clips.npz alone (not from what the solvers report). gates.py [clips]. Depths in mm under the other surface; only the depth on its outer side counts.
First a self-test: a point put 5 mm under the skin must read 5 mm."""
import sys
from anim import *
import swordlib as SW
d = np.load(P / 'work/clips.npz'); ORDER = ['Standing', 'Walking', 'Jog', 'Sprint', 'Attack', 'Cast', 'Hit', 'Fidget', 'Death', 'Dead']; names = sys.argv[1:] or [c for c in ORDER if c + '|R' in d.files]; R0, p0 = d['Standing|R'][0], d['Standing|p'][0]; V0 = r.V
no = ~LIN_[F[:, 0]]; fc = lambda *b: F[np.isin(BASE[F[:, 0]], b) & no]; vv = lambda *b: np.nonzero(np.isin(BASE, b))[0]
SKINF = {'body': fc('Body', 'Boot', 'Fur', 'Cuirass', 'Belt')}; HEADF = fc('Head', 'Hair'); FLAPF = fc('FlapF', 'FlapB'); PADF = fc('Pad'); ARMX = np.maximum(ARM['L'], ARM['R'])
BODYF = fc('Body', 'Boot', 'Fur'); LEGSF = BODYF[(V0[BODYF][:, :, 2].max(1) < 1.02) & (ARMX[BODYF].max(1) < .3)]; ARMSF = {s: ARMFX for s, ARMFX in ((s, F[np.isin(BASE[F[:, 0]], ('Body', 'Glove')) & no & (V0[F][:, :, 0].mean(1) * k > .06) & (V0[F][:, :, 2].min(1) > 1.12)]) for s, k in (('L', 1), ('R', -1)))}
BB = np.vstack([np.eye(3), [[.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1 / 3] * 3]]); SV = np.vstack([SW.V, np.einsum('bk,fkc->fbc', BB, SW.V[SW.F]).reshape(-1, 3)]); BLADE = SV[SV[:, 2] > .055]
def dep(X, Y, f, lim=.06):
    """depth under the surface f; a point past an open rim is no depth, nor one further from the fur than the fur is thick (its tufts are open shells)"""
    dd, i, q, _, n = Tree(X, f).near(Y, lim); l = np.linalg.norm(n, axis=1) + 1e-9; so = ((Y - q) * n).sum(1) / l; fur = (BASE[f[np.maximum(i, 0), 0]] == 'Fur') & (dd > .025); return np.where((i < 0) | (so > 0) | (-so < .6 * dd) | fur, 0, dd)
def pts(X, idx_faces): return np.einsum('bk,fkc->fbc', BB, X[idx_faces]).reshape(-1, 3)
if __name__ == '__main__':
    X = r.skin(R0[None], p0[None])[0]; q = X[LEGSF]; c_ = q.mean(1); n_ = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n_ /= np.linalg.norm(n_, axis=1)[:, None] + 1e-12; t_ = dep(X, c_ - n_ * .005, LEGSF); print('self-test: 5 mm under the skin reads', round(1e3 * float(np.median(t_)), 2), 'mm, 5 mm outside reads', round(1e3 * float(np.median(dep(X, c_ + n_ * .005, LEGSF))), 2))
    INF = {'plates in arms': None, 'flaps in legs': fc('FlapF', 'FlapB'), 'scabbard': fc('Scabbard', 'ScabbardGold'), 'sheath': fc('Sheath', 'SheathGold'), 'hair in plates/body': vv('Hair', 'Locks')}
    BCF = fc('Body', 'Cuirass'); HI = INF['hair in plates/body']; HR0 = dep(V0, V0[HI], BCF, .03); HR1 = dep(V0, V0[HI], PADF, .02); print('at rest: hair under the skin mm', round(1e3 * HR0.max(), 1), 'in the plates', round(1e3 * HR1.max(), 1))
    for c in names:
        R, p = d[c + '|R'], d[c + '|p']; VX = r.skin(R, p); n = len(VX); KR, Kp = d[c + '|KR'], d[c + '|Kp']; w = {}
        def add(k, m, f):
            o = w.setdefault(k, [0, 0, 0]); m = round(1e3 * float(m), 1); o[2] += m > 2
            if m > o[0]: o[0], o[1] = m, f
        for f in range(n):
            X = VX[f]
            for s in 'LR':
                for g, q in (('body', CORE), ('head', HEADF)): add(f'hand{s}/{g}', dep(X, X[HV[s]], q).max(), f); add(f'forearm{s}/{g}', dep(X, X[FORE[s]], q).max(), f)
                PF = F[(PT[F[:, 0]] == 'Pad.' + s)]; add('plate' + s + ' in arm beyond rest', (dep(X, pts(X, PF), ARMSF[s]) - dep(V0, pts(V0, PF), ARMSF[s])).max(), f)
            add('handL/armR', dep(X, X[HV['L']], FA['R']).max(), f); add('scale pieces in legs', dep(X, pts(X, FLAPF), LEGSF).max(), f)
            sc, sh = pts(X, INF['scabbard']), pts(X, INF['sheath']); top = p[f, ix['B_Scabbard1']], p[f, ix['B_Sheath1']]; add('scabbard in body', dep(X, sc[np.linalg.norm(sc - top[0], axis=1) > .08], CORE[~np.isin(BASE[CORE[:, 0]], ('FlapF', 'FlapB', 'Scabbard', 'ScabbardGold', 'ScabbardStone', 'Sheath', 'SheathGold', 'SheathStone'))]).max(), f); add('sheath in body', dep(X, sh[np.linalg.norm(sh - top[1], axis=1) > .08], CORE[~np.isin(BASE[CORE[:, 0]], ('FlapF', 'FlapB', 'Scabbard', 'ScabbardGold', 'ScabbardStone', 'Sheath', 'SheathGold', 'SheathStone'))]).max(), f)
            HI = INF['hair in plates/body']; add('hair in body beyond rest', (dep(X, X[HI], BCF, .03) - HR0).max(), f); add('hair in plates beyond rest', (dep(X, X[HI], PADF, .02) - HR1).max(), f)
            B = BLADE @ KR[f].T + Kp[f]
            for k, q in (('body', CORE), ('head', HEADF), ('arm L', FA['L']), ('scale pieces', FLAPF)): add('sword/' + k, dep(X, B, q).max(), f)
        print(f'== {c} {n} frames; [mm, worst frame, frames over 2 mm]:', {k: v for k, v in w.items() if v[0] > .5}); z = VX[..., 2]; lo = lambda a: (round(1e3 * float(a.min()), 1), int(a.argmin())); zk = np.stack([(SV @ KR[f].T + Kp[f])[:, 2].min() for f in range(n)])
        print('   lowest mm @frame: body', *lo(z[:, SOLID].min(1)), 'scale pieces', *lo(z[:, vv('FlapF', 'FlapB')].min(1)), 'sheaths', *lo(z[:, vv('Scabbard', 'ScabbardGold', 'Sheath', 'SheathGold')].min(1)), 'hair', *lo(z[:, vv('Hair', 'Locks')].min(1)), 'sword', *lo(zk), '; highest low point', round(1e3 * float(z[:, SOLID].min(1).max()), 1), 'under the floor:', {str(b): round(1e3 * float(z[:, BASE == b].min()), 1) for b in np.unique(BASE) if z[:, BASE == b].min() < -.001})
        rel_ = np.stack([R[:, r.par[i]].transpose(0, 2, 1) @ R[:, i] if r.par[i] >= 0 else R[:, i] for i in range(len(NM))], 1); T_ = rel_[:-1].transpose(0, 1, 3, 2) @ rel_[1:]; al = np.degrees(np.arccos(np.clip((np.trace(T_, axis1=2, axis2=3) - 1) / 2, -1, 1))); ch = np.array([x.startswith(('B_Flap', 'B_Hair', 'B_Scab', 'B_Sheath', 'B_Pad', 'Sword')) for x in NM]); o = []
        for m in (~ch, ch): a_ = np.where(m[None], al, 0); k = np.unravel_index(a_.argmax(), a_.shape); o += [round(float(a_.max()), 1), NM[k[1]], int(k[0])]
        b = {s: bend_of(R, s) for s in 'LR'}; print('   largest joint step deg', o, '; wrist back', {s: (round(float(v[0].min())), round(float(v[0].max()))) for s, v in b.items()}, 'side', {s: (round(float(v[1].min())), round(float(v[1].max()))) for s, v in b.items()})
        kd = {s: knee_dir(p, s, R) for s in 'LR'}; o = {}
        for s in 'LR': a_ = (kd[s][0] - kd[s][1] + 180) % 360 - 180; on = z[:, np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0]].min(1) < .012; on &= kd[s][2] > .012; o[s] = (f'{a_[on].min():.0f}..{a_[on].max():.0f}' if on.any() else '-')
        print('   knee against its planted foot, degrees from above (+ her left):', o)
        if c in ('Standing', 'Hit', 'Fidget', 'Cast', 'Attack', 'Death'): print('   feet move mm', {s: round(1e3 * float(np.linalg.norm(p[:, ix[f'B_{s}_Toe0']] - p[0, ix[f'B_{s}_Toe0']], axis=1).max()), 1) for s in 'LR'})
        S_ = r.skin(R0[None], p0[None])[0]; e = lambda q: round(1e3 * float(np.linalg.norm(VX[q] - S_, axis=1).max()), 1)
        if c in ('Attack', 'Cast', 'Hit', 'Fidget', 'Death'): print('   start / end against Standing mm', e(0), '-' if c == 'Death' else e(-1))
        def jerk(idx, bone):
            q = np.einsum('nba,nvb->nva', R[:, ix[bone]], VX[:, idx] - p[:, None, ix[bone]])
            if n < 4: return '-'
            v_ = np.linalg.norm(np.diff(q, axis=0), axis=2); a_ = np.linalg.norm(np.diff(q, 2, axis=0), axis=2); return ('per frame', round(1e3 * float(v_.max()), 1), int(v_.max(1).argmax()), 'change of it', round(1e3 * float(a_.max()), 1), int(a_.max(1).argmax()))
        print('   largest move mm in the frame of its bone: hair', *jerk(vv('Hair', 'Locks'), 'B_Head'), '; front piece', *jerk(vv('FlapF'), 'B_Pelvis'), '; back piece', *jerk(vv('FlapB'), 'B_Pelvis'), '; plates', *jerk(vv('Pad'), 'B_Spine1'), '; scabbard', *jerk(vv('Scabbard'), 'B_Pelvis'))
        if c in ('Walking', 'Jog', 'Sprint', 'Standing'): print('   loop mm', round(1e3 * float(np.linalg.norm(VX[0] - VX[-1], axis=1).max()), 2))
