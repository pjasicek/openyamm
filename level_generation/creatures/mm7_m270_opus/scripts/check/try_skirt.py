"""Trial of the mail in one clip without touching work/clips.npz: try_skirt.py <clip> <name> key=value.. (SEAT=(..) TRAIL=(S,k,d0,d1,r0,t0,t1,t2,t3) KNEE=..) -> work/tmp/try_<name>/{clips,rig}.npz with the stand of work/clips.npz"""
import sys, ast; args = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.dont_write_bytecode = True; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import clips as C, numpy as np, mailskirt as MS, shutil; from pose import *
cl, name = args[:2]; kw = {a.split('=')[0]: ast.literal_eval(a.split('=', 1)[1]) for a in args[2:]}; old = dict(np.load(P / 'work/clips.npz')); z = P / f'work/tmp/body_{cl}.npz'
if kw.pop('fresh', 0) or not z.exists():
    b = C.CLIPS[cl]()
    if cl not in C.LOOP: C.close(b, (old['Standing|R'][0], old['Standing|p'][0]), 2)
    np.savez(z, R=b.R, p=b.pos(), v=getattr(b, 'speed', 0))
q = np.load(z); R, p, v = q['R'], q['p'], float(q['v']); n = len(R); t = np.arange(n) / FPS; T = kw.pop('TRAIL', None); MS.PAR.update(kw.pop('PAR', {}))
se = kw.pop('SEAT', None); MS.SEAT = (ss(se[0], se[1], t) * (1 - ss(se[2], se[3], t)), *se[4:]) if se else None; MS.KNEE = .012 if cl == 'Jog' else 0.; [setattr(MS, k, x) for k, x in kw.items()]
if T: MS.TRAIL = (ss(T[5], T[6], t) * (1 - ss(T[7], T[8], t)), *T[:5])
if cl in C.LOOP: X = MS.solve(R, p, 'loop', wind=(0, v * .6, 0))
else: st = np.load(P / 'work/settled.npy'); MS.PAR['fric'] = .22; X = MS.solve(R, p, 'once', st, st)
R, p = MS.fit(R, p, X, cl in C.LOOP); o = P / f'work/tmp/try_{name}'; o.mkdir(exist_ok=True); old[cl + '|R'], old[cl + '|p'] = R, p; np.savez(o / 'clips.npz', **old); shutil.copy(P / 'work/rig.npz', o / 'rig.npz'); np.save(o / 'cloth.npy', X)
