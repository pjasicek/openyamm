from draw import *
from collections import Counter
import csv
counts=Counter(parts[F[:-len(cf),0]])
print('Triangles',sum(counts.values()),len(cf),len(g.j['skins'][0]['joints']))
print('  '.join(f'{k} {n}' for k,n in counts.items()))
for a in g.j['animations']:
    c=a['name'];t,m=g.world(c)
    print(c,'keys',len(t),'duration',round(float(t[-1]),4))
    for s in 'RL':
        get=lambda k:m['B_'+s+'_'+k][:,:3,:3]
        ht=get('Hand'); q=get('ForearmTwist').transpose(0,2,1)@ht
        rot=Rot.from_matrix(q).as_rotvec()*180/np.pi
        step=Rot.from_matrix(q[:-1].transpose(0,2,1)@q[1:]).magnitude()*180/np.pi
        print(s,'wrist vs cuff peak xyz',abs(rot).max(0).round(1),'step',round(step.max(),2))
        if c=='Fidget' and s=='L':print(rot.round(1))
    if c=='Attack':
        d=m['B_Spine2'][:,:3,:3].transpose(0,2,1)
        for s in 'RL':
            el=m['B_'+s+'_Forearm'][:,:3,3]-m['B_'+s+'_UpperArm'][:,:3,3]
            print(s,'elbow y peak',el[:,1].max(),'local chest x',np.einsum('ijk,ik->ij',d,el)[:,0].round(2))
    if c=='Dead':
        from scipy.spatial import cKDTree
        v=frame(c,0)[0]*1000
        print('beard to front fleece',cKDTree(v[np.isin(parts,['edge','vest'])]).query(v[np.isin(parts,['beard','locks'])])[0].min())
        print('All min',[(str(tag),round(float(v[parts==tag,1].min()),1)) for tag in np.unique(parts) if v[parts==tag,1].min()<16])
