"""Reduce the closed authored surface, keeping each surviving point's original binding."""
from palette import *
import ctypes
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

source=W/'before_lodcut'
work=W/'lodcut'
out=R/'lods_4c'
work.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
actor='mm6_nobl_astra.glb'
sword='mm6_nobl_sword_astra.glb'
targets={1:[4200,3600,3000],2:[2000,1700,1400],3:[1100,900,750]}
base=Glb(source/actor)
bound=np.load(W/'bound.npz')
t=bound['tri'].astype('i')
tags=bound['tag'].astype('<U16')
head=bound['head']
sections=json.loads((W/'sections.json').read_text())
attrs={}
uv=np.zeros((len(t),3,2))
norm=np.zeros((len(t),3,3))
for i,pr in enumerate(base.json['meshes'][0]['primitives']):
    f=base.accessor(pr['indices']).astype(int).reshape(-1,3)
    for k,j in pr['attributes'].items():
        a=base.accessor(j)
        if k in ('TEXCOORD_0','NORMAL'):
            (norm if k=='NORMAL' else uv)[head==i]=a[f]
        else:
            q=attrs.setdefault(k,np.zeros((6019,a.shape[1]),a.dtype))
            q[t[head==i]]=a[f]
            assert np.array_equal(q[t[head==i]],a[f])
v=attrs['POSITION']@C.T*1000
assert np.max(abs(v-np.load(W/'bind4.npy')*1000))<.001
graph=coo_matrix((np.ones(t.size),(t.ravel(),np.roll(t,1,1).ravel())),shape=(len(v),)*2)
_,piece=connected_components(graph,directed=False)
part=piece[t[:,0]]
assert len(np.unique(part))==23 and np.all(piece[t]==part[:,None])
tags[(tags=='Gold')&(part==0)]='Cuff'
tags[(tags=='Lining')&(part==11)]='Mantle'
tags[(tags=='Lining')&(part==10)]='Cape'
tags[(tags=='Lining')&np.isin(part,[8,9])]='Panel'

def motion():
    m=Model(base)
    frames=[]
    worlds=[]
    for name in m.clips:
        end=round(m.clip_times(name)[-1],6)
        for time in np.r_[np.arange(int(np.ceil(end*30)))/30,end]:
            frames.append((name,time))
            worlds.append(m.world(m.sample(name,time)))
    world=np.array(worlds)
    mat=world[:,m.joints]@m.inverse_binds
    np.savez(work/'poses.npz',clips=[k for k,s in frames],times=[s for k,s in frames],
             matrices=mat,socket=world[:,next(j for j,n in enumerate(base.json['nodes']) if n.get('name')=='Sword')])
    return np.load(work/'poses.npz')

def deform(a,mat):
    pos=a['POSITION'].astype(float)
    w=a['WEIGHTS_0'].astype(float)
    joint=a['JOINTS_0'].astype(int)
    w/=w.sum(1,keepdims=True)
    b=np.column_stack([pos,np.ones(len(pos))])
    return np.array([np.einsum('nk,nkij,nj->ni',w,m[joint,:,:][:,:,:3],b)@C.T*1000 for m in mat])

def reduce():
    poses=motion()
    mat=poses['matrices']
    p=deform(attrs,mat)
    np.save(work/'posed.npy',p)
    rotations=np.empty((len(p)+1,len(v),3,3))
    rotations[0]=np.eye(3)
    for i,m in enumerate(mat,1):
        rotations[i]=C@np.einsum('nk,nkij->nij',attrs['WEIGHTS_0'],m[attrs['JOINTS_0'].astype(int),:3,:3])@C.T
    # Weight a cut by the visibility of the removed corner. Use millimetres for plane costs.
    x,y,z=v.T
    weights=np.ones(len(v))
    for k,scale in dict(Mantle=1.2,Hair=4.2,Face=10.,Sleeve=1.8,Tunic=.7,Hand=.9,Cord=5.,
                        Cape=.21,Steel=.9,Collar=.5,Moustache=5.,Stock=.25).items():
        weights[t[tags==k]]=scale
    weights[t[np.isin(tags,['Brow','Lash','Eye','Pupil','Iris'])]]=38.
    weights[t[np.isin(tags,['Sash','Belt'])]]=2.8
    weights[(piece==0)&(x>350)&(z<976)]*=.12
    weights[(piece==0)&(x< -350)&(z<976)]*=1.25
    weights[(piece==0)&(z>475)&(z<610)]*=2.6
    weights[(piece==0)&(abs(x)>240)&(z>1070)&(z<1220)]*=1.7
    weights[(piece==0)&(y>0)&(z<450)]*=.55
    weights[(piece==10)&(z<330)]=2.6
    weights[np.isin(piece,[12,18])]=4.
    weights[np.array(sections["rope"])[:,[1,3]]]=15
    weights[np.array(sections["mantle"])[-1]]=12
    weights[t[(tags=="Sash")&(v[t,1].mean(1)<-30)]]=9.
    weights[np.isin(piece,[4,7,9,13,14,15,16,17,19,20,21,22])]=.38
    weights[np.isin(piece,[3,6])]=.75
    # Keep a sample of each narrow band even on the last switch (neck insert, trim and both eyes).
    for tag,i in [('Neck',0),('Gold',1),('Iris',1)]:
        keys=np.where((tags==tag)&(head==i))[0]
        centres=v[t[keys]].mean(1)
        for side in (-1,1):
            area=np.linalg.norm(np.cross(v[t[keys,1]]-v[t[keys,0]],v[t[keys,2]]-v[t[keys,0]]),axis=1)
            k=keys[np.argmax(area*(centres[:,0]*side>0))]
            weights[t[k]]=1.e9
    # Lower costs for edges inside a colour band. Protect both the hem and the slung belt.
    bands=tags.copy()
    bands[np.isin(tags,['Eye','Iris','Pupil','Lash','Brow','Lip'])]='Face'
    bands[np.isin(tags,['Boot','Sole'])]='Shoe'
    _,band=np.unique(bands,return_inverse=True)
    band=band.ravel().astype('i')
    from subprocess import run
    run(['g++','-O3','-std=c++20','-shared','-fPIC',P/'scripts/cut4c.cpp','-o',work/'cut.so'],check=True)
    fn=ctypes.CDLL(str(work/'cut.so')).cut
    fn.argtypes=[ctypes.c_int]*4+[ctypes.c_void_p]*9
    counts=np.array(sum(targets.values(),[]),'i')
    result=np.empty((len(counts),len(t),3),'i')
    minimum=np.array([0,14,16,6,6,16,6,6,16,12,50,62,12,4,4,4,4,4,10,4,4,12,4],'i')
    def execute():
        frames=np.ascontiguousarray(np.concatenate([v[None],p]))
        args=[frames,t,weights,band,part,minimum,counts,result,rotations]
        assert all(a.flags.c_contiguous for a in args)
        n=fn(len(v),len(t),len(frames),len(counts),*[a.ctypes.data for a in args])
        assert n==len(counts),n
    execute()
    for count,f in zip(counts,result):
        assert (f[:,0]>=0).sum()==count
        print(count,flush=True)
        np.save(work/f'faces{count}.npy',f)

if __name__=='__main__':reduce()
