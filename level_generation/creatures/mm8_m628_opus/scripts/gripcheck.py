"""Bow in the hands, solved clips: deepest thumb/finger point inside grip hull and gap to the ring (left), and the twin strings against the draw fingers in Attack f16-26: least distance string centre to finger mesh points, mm. gripcheck.py [clips]"""
import sys; CL_=sys.argv[1:] or ['Standing','Walk','Run','Attack','Hit','Death','Fidget']; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('gripcheck.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
for c in CL_:
    d=np.load(P/f'work/fin_{c}.npz'); q=skin(d['R'],d['p'],d['s']); out={}
    for nm,B_ in (('ring',('Bow.Ring',)),('riser',('Bow.Riser',)),('grip',('Bow.Grip',))): out[nm]=max(cross(q[f],fs('Bone.finger0'),fs(*B_))[0] for f in range(len(q)))
    print(c,'thumb cuts, edge mm:',{k:round(float(v)) for k,v in out.items()})
    if c=='Attack':
        from scipy.spatial import ConvexHull
        S_=fs('Bow.String'); res=[]
        for f in range(15,27):
            row=[]; X=q[f][S_].reshape(-1,3) if q[f].ndim==2 else q[f][S_]; tri=q[f][S_] if q[f].ndim==2 else q[f][S_]; k=np.random.default_rng(0).dirichlet([1,1,1],60); pts=np.einsum('kc,tcx->ktx',k,tri).reshape(-1,3)
            for d_ in range(5):
                m=0
                for j_ in ('','1','2'):
                    v=np.nonzero(W[:,IX[f'B_R_Finger{d_}{j_}']]>.9)[0]
                    if len(v)>5: e=ConvexHull(q[f][v]).equations; m=min(m,(pts@e[:,:3].T+e[:,3]).max(1).min())
                row.append(round(-m*1000,1))
            res.append(row)
        print('  string inside fingers (thumb..little), mm deep, f15-26:',res)
        print('  string cuts in draw fingers f14-27:',[round(cross(q[f],fs('Bow.String'),fs('Glove.finger','Glove.hand'))[0]) for f in range(14,28)])
