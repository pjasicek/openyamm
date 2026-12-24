"""which parts are off at the ends of the clips, and how the planted feet move (per frame: ball and heel, height and shift)."""
from anim import *
d = np.load(P / 'work/clips.npz'); S = r.skin(d['Standing|R'][:1], d['Standing|p'][:1])[0]
def parts(e):
    o = {}
    for q in sorted(set(PT)):
        m = 1000 * float(e[PT == q].max())
        if m > 1: o[str(q)] = round(m, 1)
    return dict(sorted(o.items(), key=lambda t: -t[1])[:9])
for c in ('Attack', 'Hit', 'Fidget', 'Death', 'Jog2', 'Sprint', 'Walk2', 'Walking'):
    X = r.skin(d[c + '|R'], d[c + '|p'])
    if c in ('Attack', 'Hit', 'Fidget', 'Death'):
        print(c, 'start', parts(np.linalg.norm(X[0] - S, axis=1)), 'end', parts(np.linalg.norm(X[-1] - S, axis=1)) if c != 'Death' else '')
    else: print(c, 'loop', parts(np.linalg.norm(X[0] - X[-1], axis=1)))
for c in ('Hit', 'Attack', 'Fidget'):
    X = r.skin(d[c + '|R'], d[c + '|p'])
    for s in 'LR':
        I = np.nonzero(SOLE & np.char.endswith(PT, '.' + s))[0]; y = X[0, I, 1]; ball = I[np.argsort(y)[:len(I) // 3]]; heel = I[np.argsort(-y)[:len(I) // 5]]
        f = lambda J: [(round(1000 * float(np.linalg.norm((X[k, J] - X[0, J]).mean(0)[:2])), 1), round(1000 * float((X[k, J] - X[0, J]).mean(0)[2]), 1)) for k in range(0, len(X), 3 if len(X) < 60 else 10)]
        print(c, s, 'ball (shift, lift) mm', f(ball)); print(c, s, 'heel', f(heel))
