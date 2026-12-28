"""Lowest point of each foot over the floor per frame (mm) and its speed against the ground (mm per frame), solved clips: solelow.py Walk=1.36 Run=2.34"""
import sys; A_=sys.argv[1:] or ['Walk=1.36','Run=2.34']; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('solelow.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
for a in A_:
    c,st=a.split('='); d=np.load(P/f'work/fin_{c}.npz'); q=skin(d['R'],d['p'],d['s']); n=len(q); v=float(st)/(n-1)
    for s in 'LR':
        m=np.nonzero(W[:,[IX[f'B_{s}_Foot'],IX[f'B_{s}_Toe0']]].sum(1)>.98)[0]; m=m[V[m,2]<.03]; z=q[:,m,2]; k=z.argmin(1); lo=z.min(1)*1000; sp=[np.hypot(*(q[(f+1)%(n-1),m[k[f]],:2]-q[f,m[k[f]],:2]-[0,v]))*1000 for f in range(n-1)]
        print(c,s,'low',lo.round().astype(int).tolist(),'\n      way',np.round(sp).astype(int).tolist())
