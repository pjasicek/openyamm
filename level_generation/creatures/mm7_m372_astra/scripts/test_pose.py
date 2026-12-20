"""Crossings, exposed limbs, elbow and wrist diagnostics for the skinned mesh."""
from bind import *
from review import draw,normals,sheet,camera
import sys,ctypes
from collections import Counter,defaultdict
fn=ctypes.CDLL(str(work/'overlap.so')).overlaps
fn.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int]
use=~np.isin(tags,['Pupil','Iris','Limbus','Eye','Brow','Bead','Lip','Lash','Nostril','Necklace','Seam'])
ids=np.flatnonzero(use)
tri=np.ascontiguousarray(T[ids],np.int64)
def hits(v):
    v=np.ascontiguousarray(v,float)
    pairs=np.empty((8000,2),np.int32)
    n=fn(v.ctypes.data,tri.ctypes.data,len(tri),pairs.ctypes.data,len(pairs))
    assert n>=0
    return ids[pairs[:n]]
def group(i,j):
    a,b=sorted([tags[i],tags[j]])
    if a in ('Gold','Cord','Stone','Bodice','Skirt') and b in ('Cord','Skirt','Gold','Stone','Bodice') and a!=b:return
    if a in ('Gold','Hair','Face','Neck','Skin','Bodice','Sleeve','Roll') and b in ('Roll','Veil inside'):return
    if (a,b) in [('Gold','Hair'),('Gold','Skin'),('Gold','Gold'),('Cord','Cord'),('Bodice','Veil')]:return
    return a+'/'+b
def overview(role,q,count=7):
    angles=[0,90]
    pics=[]
    fall=role in ('Death','Dead')
    for angle in angles:
        for f in np.linspace(0,len(q)-1,count).round().astype(int):
            v=q[f]
            c=[0,320 if fall else 0,850]
            pics.append(draw(v,T,normals(v,T),tone,camera(angle),c,260 if fall else 205,302,.114 if fall else .155,ss=1)[0])
    sheet('../work/'+role,pics,count)

if __name__=='__main__':
    data=np.load(work/'motion.npz')
    for role in sys.argv[1:] or ['Standing','Walk2','Jog','Fidget','Hit','Death']:
        xx=data[role+'X']*1000;rr=data[role+'R']
        q=np.stack([skin(x,r) for x,r in zip(xx,rr)])
        result=defaultdict(list)
        for f,v in enumerate(q):
            if role=='Standing' and f%20:continue
            groups=Counter(group(i,j) for i,j in hits(v))
            for k,n in groups.items():
                if k:result[k].append((f,n))
        print(role,np.round([q[:,:,2].min(),q[:,:,2].min(1).max()]),' '.join('%s=%d (%d..%d x%d)'%(k,len(seq),seq[0][0],seq[-1][0],max(n for f,n in seq)) for k,seq in sorted(result.items())),flush=True)
        overview(role,q)
