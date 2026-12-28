"""posed.py <out> <clip:frame> <cell> <cols> <view,...> [colour] [nobill] [high]: the game mesh (or the dense parts) in a pose, grey, magenta where a back face shows.
view = az:el:x:y:z:size  or  az:el:<joint>:size (centred on a joint)"""
from solve import *
from kit import Rig, clips, COL
from geo import view, sheet, tri
import os; SRC = P / {'1': 'work', 'A': 'work/stop_a_state'}.get(os.environ.get('OLD'), 'work/claude')      # OLD=1: the state handed over, OLD=A: STOP A
b, w = Rig(SRC / 'rig.npz'), Rig(SRC / 'bill.npz'); a = sys.argv[1:]; opt = a[5:]; c, i = a[1].split(':'); r, p = clips(SRC / 'clips.npz')[c]; r, p = r[int(i)], p[int(i)]; IX = b.i; js = IX['Sword']
G = lambda t: (np.array(COL.get(t, (.6, .6, .6))) ** .8 if 'colour' in opt else np.array((.56, .56, .56)))
if 'high' in opt:
    d = np.load(P / 'work/claude/high.npz'); hb = np.load(P / 'work/claude/bill_high.npz'); V, F, Cc, o = [], [], [], 0; M = r @ np.swapaxes(b.R, 1, 2) if hasattr(b, 'R') else None
    for n in sorted({k.split('|')[0] for k in d.files}): f = tri(d[n + '|f']); v = b.skin(r, p, d[n + '|v'], d[n + '|w']); V.append(v); F.append(f + o); o += len(v); Cc.append(np.tile(G(n), (len(f), 1)))
    for n in ('Haft', 'Blade', 'Iron'): f = tri(hb[n + '|f']); v = hb[n + '|v'] @ r[js].T + p[js]; V.append(v); F.append(f + o); o += len(v); Cc.append(np.tile(G(n), (len(f), 1)))
else: V = [b.skin(r, p)] + ([] if 'nobill' in opt else [w.v @ r[js].T + p[js]]); F = [b.f] + ([] if 'nobill' in opt else [w.f + len(b.v)]); Cc = [np.array([G(t) for t in b.tag])] + ([] if 'nobill' in opt else [np.array([G(t) for t in w.tag])])
V, F, Cc = np.vstack(V), np.vstack(F), np.vstack(Cc); cells = []
for q in a[4].split(','):
    q = q.split(':'); az, el = float(q[0]), float(q[1])
    if len(q) == 4: at, s = p[IX[q[2]]], float(q[3])
    else: at, s = tuple(map(float, q[2:5])), float(q[5])
    cells.append(view(V, F, Cc, az, el, tuple(at), s, int(a[2]), wh=.75, cull=True))
sheet(cells, int(a[3]), a[0]); print('PICTURE', a[0])
