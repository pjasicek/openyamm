"""push.py: which small extra turn of the right hair lock clears the raised right sleeve best (Attack). Prints the depth in mm per frame for each turn (axis turn in the head frame, radians)."""
import sys; s = open(__file__.replace('push.py', 'gate.py')).read(); exec(s[:s.index('for cl in clips:')])
R, p = c['Attack|R'], c['Attack|p']; iH, i = NM.index('B_Head'), NM.index('Hair_R'); hm = G['hair']; from mathutils import Matrix
def rv_(q): q = Vector(q); return np.array(Matrix.Rotation(q.length, 3, q.normalized() if q.length else Vector((1, 0, 0))))
FR = [6, 7, 8, 9, 10, 11, 12, 23, 24, 25, 26, 31, 32, 33]; C_ = [(x, y, 0) for x in (-.25, 0, .25) for y in (-.3, 0, .15, .3, .45)] + [(0, .15, .3), (0, .15, -.3), (.35, .3, 0)]
for q in C_:
    r = []
    for f in FR:
        Rf = R[f].copy(); H = Rf[iH] @ BR[iH].T; Rf[i] = H @ rv_(q) @ H.T @ Rf[i]; A = Rf @ BR.transpose(0, 2, 1); t = p[f] - np.einsum('jab,jb->ja', A, B); v = np.einsum('vj,jab,vb->va', W, A, V, optimize=True) + W @ t; T = tree(v, fs(hm))
        r.append((round(depth(v[G['sleeveR']], T)), round(depth(v[G['handR']], T)), round(depth(v[hm], tree(v, fs(G['face']))))))
    print('PUSH', q, 'sleeve', [x[0] for x in r], 'hand', max(x[1] for x in r), 'hair in face', max(x[2] for x in r))
