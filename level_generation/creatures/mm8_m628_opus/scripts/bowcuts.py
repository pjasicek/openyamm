"""Every bow part against every body part in one clip: edge cuts per frame (bowcuts.py <clip>)"""
import sys; C_=sys.argv[1]; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('bowcuts.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
d=np.load(P/f'work/fin_{C_}.npz'); q=skin(d['R'],d['p'],d['s']); names=sorted(set(PN)) if 'PN' in globals() else None
print('parts', names)
bow=[n for n in names if n.startswith('Bow.') and not n.startswith('Bow.Grip')]; body=[n for n in names if not n.startswith('Bow') and not n.startswith('Glove') and not (n.startswith('Bone.') and ('hand' in n.lower() or 'finger' in n.lower() or 'carp' in n.lower()))]
for b in bow:
    for o in body:
        A,B_=[np.array([i for i,x in enumerate(PN) if x==n]) for n in (b,o)]
        h=[(f,round(cross(q[f],F[A],F[B_])[0])) for f in range(len(q))]; h=[x for x in h if x[1]>0]
        if h: print(f'  {b} in {o}:', h)
