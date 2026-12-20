"""Motion-tested endpoint collapses with a fixed join around the separately sampled face."""
from study import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import ctypes,subprocess
D=W/'s4'
out=P/'review/s4'
bd=dict(np.load(D/'bound.npz'))
v=bd['v']*1000
head=bd['head']
face=np.isin(tags,'Face Lid Brow Beard Lip Eye Iris Pupil Lash Nostril'.split())
targets={1:[5000,4400,3800],2:[2200,2016,1500],3:[1200,1100,1000]}
def cut(close=False):
    t=np.ascontiguousarray(tri,'i')
    nv=len(v)+len(weapon['v'])
    graph=coo_matrix((np.ones(T.size),(T.ravel(),np.roll(T,1,1).ravel())),shape=(len(v),)*2)
    _,piece=connected_components(graph,directed=False)
    assert _==2
    part=np.r_[piece[T[:,0]],np.full(len(F),2)].astype('i')
    pts=[np.vstack((v,weapon['v']@axes[-1].T+heads[-1]))]
    rot=[np.tile(I,(nv,1,1))]
    for role in roles:
        actual=np.load(D/f'{role}_actual.npy')
        prop=np.load(W/f'{role}_prop.npy')
        for k,r in enumerate(data[role+'R']):
            if role in ('Standing','Dead','Fidget'):
                if k%10 and k!=len(actual)-1:continue
            elif role in ('Attack','Hit') and k%2:continue
            pts.append(np.vstack([actual[k],prop[k]]))
            rot.append(np.concatenate([np.einsum('ij,ijkl->ikl',weights,r[idx]),np.tile(r[-1],(len(weapon['v']),1,1))]))
    # Protect the fist's grip and face features. Do not spend most of LOD3 on the fingertips.
    price=np.ones(nv)
    price[t[labels=='Rivet']]=.045
    price[t[np.isin(labels,['Band','Dome','Crest','Rim'])]]=.62
    price[t[labels=='Coif']]=1.7
    price[t[labels=='Gold']]=1.7
    price[t[np.isin(labels,['Eye','Brow','Iris','Pupil','Lip'])]]=2.8
    price[t[np.isin(labels,['Dye','Panel','Lining','Blue'])]]=.64
    price[s['hands'][0]]=.56
    price[s['hands'][1]]=2.2
    # Keep the rim of the coif and the split on the skirt straight in the far silhouette.
    price[t[(labels=='Binding')&(t[:,0]<len(v))]]=9
    price[np.unique(T[(tags=='Arm')])]*=.53
    price[t[labels=='Buckle']]=.27
    price[len(v):]=-1
    price[v[:,2].argmax()]=-1
    # Keep opposed pads, knuckles and the thumb at the grip even on the last switch.
    for i,path in enumerate(s['paths']):
        for j in [1,-1]:
            price[path[j][0]]=-1
            if i>=5:price[path[j][len(path[j])//2]]=-1
    price[t[labels=='Beard']]*=1.6
    price[t[labels=='Face']]*=17
    for side in (-1,1):
        for tag in ['Eye','Iris','Brow']:
            pool=np.unique(T[tags==tag])
            pool=pool[v[pool,0]*side>0]
            price[pool[np.argmin(v[pool,1])]]=-1
    for side in (-1,1):
        for point in [[30, -90,1499],[14,-114,1438],[42,-85,1440],[80,-16,1600]]:
            price[norm(v-np.array(point)*[side,1,1]).argmin()]=-1
    for tag in ('Band','Dome','Coif'):
        price[t[labels==tag]]*=4
    price[np.intersect1d(T[head],T[~head])]=-1
    for panel in s['panels']:
        for row in panel[-1]:
            price[np.array(row)[[0,9,-1]]]=-1
    # Retain contacts with the ground in every clip.
    h=np.vstack([np.load(D/f'{k}_actual.npy')[:,:,2] for k in roles])
    near=h<h.min(1,keepdims=True)+2
    while len(near):
        j=near.sum(0).argmax()
        price[j]=-1
        near=near[~near[:,j]]
    # Use a distinct flag to allow only lengthwise simplification on the colour break.
    mid=np.unique(T[np.isin(tags,['Dye','Tabard','Panel','Blue'])])
    centre=mid[abs(v[mid,0])<1]
    price[centre[price[centre]>0]]=0
    if close:
        # Keep a continuous dye boundary and both pupils through the first switch.
        price[s['hands'][0]]=np.where(price[s['hands'][0]]<0,-1.,2.1)
        price[centre]=-1
        for sign in (-1,1):
            iris=np.unique(T[tags=='Pupil'])
            iris=iris[v[iris,0]*sign>0]
            for j in [0,2]:
                price[iris[np.argmin(v[iris,j])]]=price[iris[np.argmax(v[iris,j])]]=-1
    bands=labels.copy()
    for k,g in [('Face','Face Lid Eye Iris Pupil Brow Lash Nostril Lip'),('Steel','Plate Rim Lames Knuckle'),
                ('Helm','Crest Dome Band'),('Cloth','Blue Dye Tabard Panel')]:
        bands[np.isin(labels,g.split())]=k
    band=np.unique(bands,return_inverse=True)[1].astype('i')
    subprocess.run(['g++','-O3','-std=c++20','-shared','-fPIC',P/'scripts/cut4.cpp','-o',D/'cut.so'],check=True)
    fn=ctypes.CDLL(str(D/'cut.so')).cut
    fn.argtypes=[ctypes.c_int]*4+[ctypes.c_void_p]*10
    counts=np.arange(8500,850,-10,dtype='i')+len(F)
    if close:counts=counts[:566]
    result=np.empty((len(counts),len(t),3),'i')
    zones=np.zeros(nv,'i')
    zones[t[np.isin(labels,['Arm','Mail','Binding','Dye','Tabard'])]]=1
    zones[t[np.isin(labels,['Gusset','KneeMail','Gold','Strap','Plate','Rim'])]]=2
    zones[:len(v)][(v[:,2]>800)&(abs(v[:,0])>300)]=0
    zones[np.unique(T[head])]=3
    for panel in s['panels']:
        for row in panel:
            zones[np.array(row)]=0
    args=[np.array(pts),t,price,band,part,np.array([0,8,len(F)],'i'),counts,result,np.array(rot),zones]
    assert all(a.flags.c_contiguous for a in args)
    n=fn(nv,len(t),len(pts),len(counts),*[a.ctypes.data for a in args])
    print('steps',n,len(pts),flush=True)
    assert n>0
    np.save(D/('portrait.npy' if close else 'cuts.npy'),result[:n,:len(T)])

if __name__=='__main__':cut('close' in sys.argv)
