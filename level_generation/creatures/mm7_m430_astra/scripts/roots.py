"""Stitch the exported material boundaries by position. Detect open or detached skin."""
from contacts import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
if 's5' in sys.argv:
    s=np.load(P/'work/surface0.npz')
    assert np.array_equal(points[:,:3][faces]@C.T,s['v'][s['f']])
    points[:,:3][faces]=revised(0,s)[s['f']]@C
x=motion('Standing')[1](0)
for label,materials in [('chest to crown',head+' Throat Tendon Ribs'),('left hand',lh+' LWrist'),('right hand',rh+' RWrist'),('cowl','Wrap RSleeve LSleeve RCuff LCuff RInside LInside')]:
    f=group(materials)[1]
    v,i=np.unique(points[f.ravel(),:3],axis=0,return_inverse=True)
    t=i.reshape(-1,3)
    e=np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]))
    edge,counts=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    n=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))),directed=False,return_labels=False)
    print(label,len(v),'vertices',len(t),'faces',n,'components',np.sum(counts!=2),'nonmanifold edges')
    assert n==1 and (counts==2).all()
for k,j,n in [('RTails','RCuff RInside',3),('LTails','LCuff LInside',3),('Hair',head+' Underhair',9),('Underhair',head,1),('Temple',head+' Hair Underhair',4),('Knot','Belt Ends',1)]:
    ids=np.flatnonzero(verts==k)
    b=group(j)
    print(k,'to',j,'in mm')
    for s in np.split(ids,n):
        f=faces[np.isin(faces,s).all(1)]
        hit=test(x,(s,f,fast.edges(f)),b)
        d,_=fast.nearest(x[s],x,b[1],.05)
        print(round(float(d.min()*1000),2),hit[0]>0,end=' / ')
        assert hit[0]>0
    print()
print('Palm to hilt in mm',fast.nearest(x[verts=='RPalm'],x,faces[labels=='Haft'],.05)[0].min()*1000)
