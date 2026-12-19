"""Direct endpoint reductions with surface chart, feature and moving-contact constraints."""
from preview import *
import ctypes,time
lib=ctypes.CDLL(str(work/'collapse.so'))
groups=np.load(work/'parts.npy')
budgets=dict(head=[680,178],torso=[402,178],feet=[104,64],free=[52,32],
             fist=[64,40],cape=[314,158],chain=[32,12],skirt=[222,138])
parts=list(budgets)
uv=np.zeros((*T.shape,2),'f')
for key in ('head','body'):
    a=np.load(work/f'{key}_uv.npz')
    uv[a['which']]=a['uv']*[1,-1]+[0,1]
keys,idx,inv=np.unique(np.c_[T.ravel(),uv.reshape(-1,2).round(6)],return_index=True,return_inverse=True,axis=0)
uv=uv.reshape(-1,2)[idx].copy()
seams=np.bincount(keys[:,0].astype(int),minlength=len(bind)).astype('i')
hs=groups=='head'
verts=np.unique(T[hs])
seams[np.unique(T[~hs])]=0
grip=np.zeros_like(bind,'f')
grip[:,:2]=((bind-sec['base']-grip_offset)@staff_axes)[:,:2]
grip[np.unique(T[groups=='fist']),2]=1
def poses(step):
    q=[np.vstack([bind,wand['v']@staff_axes.T+sec['base']+grip_offset])]
    for k in main:
        f=np.load(work/f'{k}.npz')
        v=np.concatenate([f['v'],f['staff']],axis=1)
        q.extend(v[::step])
    # Lead with the ten review poses for the multi-pose quadrics.
    cases=[('Standing',0),('Walking',10),('Walking',30),('Jog',8),('Attack',20),('Attack',40),
           ('Cast',48),('Hit',22),('Death',48),('Dead',0)]
    samples=[]
    for k,i in cases:
        f=np.load(work/f'{k}.npz')
        samples.append(np.vstack([f['v'][i],f['staff'][i]]))
    return np.ascontiguousarray(q[:1]+samples+q[1:],'f')
def toe_bridges():
    # The camera resolves the ground through a toe cleft as a single black pixel.
    # Join the dorsal and plantar edges over the four clefts. Keep nail and tip vertices.
    toes=np.asarray(sec['toes'])
    root=toes[0,0]-30
    drop=[]
    add=[]
    for j in range(4):
        top=root+3*(j+1)
        drop.append(top+2)
        a,b=toes[j],toes[j+1]
        for offset in (12,6,0):
            drop.extend([a[2]-offset,b[5]-offset])
        for x,y,origin in [(a[1],b[0],top),(b[4],a[3],top+1)]:
            add.append([origin,x-12,y-12])
            for i in (12,6):
                add.extend([[x-i,x-i+6,y-i+6],[x-i,y-i+6,y-i]])
        add.extend([[a[1],a[3],b[4]],[a[1],b[4],b[0]]])
    mirror=np.arange(len(bind))
    mirror[sec['legs'][0]]=sec['legs'][1]
    toe_ids=np.arange(toes[0,0]-12,toes[-1,-1]+1)
    left=np.isin(T,toe_ids).any(1)&~np.isin(T,drop).any(1)
    add=np.vstack([T[left],add])
    add=np.vstack([add,mirror[add][:,::-1]])
    keep=~np.isin(T,np.r_[toe_ids,mirror[toe_ids]]).any(1)
    result=np.vstack([T[keep],add])
    edges=np.vstack([result[:,[k,(k+1)%3]] for k in range(3)])
    assert len(np.unique(edges,axis=0))==len(edges)
    assert 2*len(np.unique(np.sort(edges,axis=1),axis=0))==len(edges)+40
    return result,keep
def staff(l,prior):
    xyz=np.ascontiguousarray(wand['v'],'f')
    t=(wand['tri'] if prior is None else prior['wand']).astype('i').copy()
    initial=t.copy()
    cost=np.ones(len(xyz),'f')
    z=xyz[:,2]
    cost[(z>100)&(z<300)]=.18
    cost[(z>300)&(np.abs(xyz[:,0])>29)]=.45
    cost[np.unique(wand['tri'][wand['tag']=='Crystal'])]=2
    cost[z>426]=4
    cost[np.argmin(z)]=-1
    # Retain opposite ends of a straight shaft through the palm.
    for height in [-60,77]:
        ring=np.flatnonzero(abs(z-height)<.01)
        cost[ring[::2]]=-1
    left=np.array([0,len(t)-([112,44] if prior is None else [100,32])[l-2]],'i')
    args=[xyz,t,np.ones(len(t),'i'),left,cost,np.zeros_like(t),uv,np.zeros(len(xyz),'i'),np.zeros_like(xyz),np.empty((len(xyz),2),"i")]
    n=lib.simplify(len(xyz),len(t),len(t),1,*[ctypes.c_void_p(a.ctypes.data) for a in args])
    print('wand',l,n,flush=True)
    np.savez(work/f'wandpath{l}.npz',history=args[-1][:(len(t)-n)//2],start=initial,end=t)
    return t[t[:,0]>=0]
def run(l,v):
    start=time.time()
    prior=dict(np.load(work/f'cuts{l}.npz')) if 'again' in sys.argv else None
    stick=staff(l,prior)
    geometry,keep=toe_bridges()
    regions=np.r_[groups[keep],np.repeat('feet',len(geometry)-keep.sum())]
    category=np.array([parts.index(z) for z in regions],'i')
    t=np.vstack([geometry,stick+len(bind)]).astype('i')
    bias=np.ones(len(bind),'f')
    def emphasis(mask,k):
        i=np.unique(T[mask])
        bias[i]=np.maximum(bias[i],k)
    x,y,z=bind.T
    bias[verts]=.25
    emphasis(tags=='Face',3)
    emphasis(np.isin(tags,['Brow','Eye','Lip','Lash','Iris','Pupil']),9)
    emphasis(tags=='Ear',.4)
    bias[verts[(y[verts]<-78)&(z[verts]>1500)]]*=4
    bias[seams>1]*=2
    for label,q in [('Belt',2),('Gold',1.8),('Inlay',4),('Border',3),('Foot',1.4)]:
        emphasis(tags==label,q)
    bias[np.ravel(sec['hole'])]=4
    bias[np.argmax(z)]=-1
    for k in ['cloak','lining']:
        a=np.array(sec[k])
        bias[a[7,9:18]]=5
    # Retain Stage 5 face samples at the first far switch.
    if l==2:
        keep_head=np.unique(np.load(work/'stage5/cuts2.npz')['head'])
        feature=ids('Face','Eye','Lip','Lash','Brow','Neck','Pupil','Iris')
        bias[np.intersect1d(keep_head,feature)]=-1
        bias[np.setdiff1d(feature,keep_head)]=.02
    else:
        bias[verts]=1
        bias[ids('Ear','Earring')]=.04
        bias[ids('Lip','Lash','Iris','Eye','Pupil','Brow')]=.14
    # Keep neighbouring cuts welded where paint sets meet.
    # Let the shared shoulder edge shrink along the cut. Protect its two UV sides.
    edges=np.intersect1d(verts,np.unique(T[~hs]))
    seams[edges]=2
    bias[edges]=.18
    bias[np.isin(np.arange(len(z)),np.unique(T[groups=='cape']))&(z>1360)]*=5
    if l==2:bias[(y<-90)&(z>1510)&(abs(x)<65)]*=3
    bias[np.array(sec['neck'])[0,[0,3,-3]]]=-1
    bias[np.array(sec['neck'])[2,[0,4,-4]]]=-1
    bias[np.intersect1d(ids('Face'),ids('Neck'))]*=2
    # Retain the chain ends against both collar points.
    tips=ids('Chain')
    bias[tips[abs(x[tips])>66]]=-1
    if l<3:bias[tips[(abs(x[tips])>19)&(z[tips]<1393)]]*=4
    # The hidden open rim of the lining can reduce onto the hem, never up the outer skirt.
    bias[np.array(sec['gown'])[-1,::3]]=-1
    bias[np.array(sec['gown'])[-1]]*=7
    # Bracket both sets of toes and the backs of the heels.
    for sign in (-1,1):
        foot=ids('Foot')
        foot=foot[x[foot]*sign>0]
        bias[foot[np.argmin(y[foot])]]=-1
        bias[foot[np.argmax(y[foot])]]=-1
        bias[foot[np.argmax(sign*x[foot])]]=-1

    # The fall flattens the cloak against the ground. Keep both border rails.
    for layer in ('cloak','lining'):
        a=np.array(sec[layer])
        bias[a[5:,[0,-1]]]=-1
        bias[a[5:,[1,-2]]]=180 if l==2 else 4
        bias[a[11:]]=np.where(bias[a[11:]]<0,-1,8)
        bias[a[-1,::3]]=-1
    bias[np.array(sec['gown'])[-1]]=-1
    bias[ids('Leg')]=.06
    bias[ids('Foot')]=1.
    bias[ids('Cuff')]=5
    # Retain the turn of the inner hem when the falling pose faces the camera.
    rim=np.unique(T[tags=='Lining'])
    bias[rim]=-1
    # Cover the maximal animated heights, including the tilted head in the fall.
    top=v[:,:sec['head'],2]
    frame=np.arange(len(v))
    while frame.size:
        enough=top[frame]>=top[frame].max(1)[:,None]-[3.,9.][l-2]
        support=enough.sum(0).argmax()
        bias[support]=-1
        frame=frame[~enough[:,support]]
    if l==3:
        # The isolated earring and clasp loops are subpixel at the last switch.
        skip=np.r_[np.isin(tags[keep],['Earring','Chain']),np.zeros(len(regions)-keep.sum(),bool)]
        keep[keep]=~skip[:keep.sum()]
        geometry=geometry[~skip]
        regions=regions[~skip]
        category=category[~skip]
        t=np.vstack([geometry,stick+len(bind)]).astype('i')
    if l==2:bias[3972]=-1
    target=np.array([budgets[k][l-2] for k in parts],'i')
    source=np.zeros_like(geometry,'i')
    source[:keep.sum()]=inv.reshape(-1,3)[keep]
    if prior is not None:
        # Retry different local fans only on the current accepted subset of LOD0.
        regions=np.concatenate([np.repeat(k,len(prior[k])) for k in parts])
        geometry=np.vstack([prior[k] for k in parts])
        t=np.vstack([geometry,stick+len(bind)]).astype('i')
        category=np.array([parts.index(z) for z in regions],'i')
        lookup={(int(k[0]),*np.round(coord,6)):i for i,(k,coord) in enumerate(zip(keys,uv))}
        chart=np.load(work/f'head{l}.npz')['uv']
        source=np.zeros_like(geometry,'i')
        source[:len(chart)]=np.array([lookup[(int(v),*np.round(c,6))]
                         for v,c in zip(prior['head'].ravel(),chart.reshape(-1,2).astype('f'))]).reshape(-1,3)
        bias[bias>0]=1.
        if 'alternate' in sys.argv:
            bias*=np.random.default_rng(426+len(geometry)).uniform(.18,2,len(bias))
        bias[rim]=1.
        bias[rim[-40:]]=-1
        target=np.array([606,360,80,40,52,268,22,180] if l==2 else [138,150,56,30,38,146,0,123],'i')
    left=np.bincount(category,minlength=len(parts)).astype('i')-target
    original=source.copy()
    history=np.full((len(bind),2),-1,"i")
    previous=t[:len(geometry)].copy()
    args=[v,t,category,left,bias,source,uv,seams,grip,history]
    assert all(a.flags.c_contiguous for a in args)
    n=lib.simplify(v.shape[1],len(t),len(geometry),len(v),*[ctypes.c_void_p(a.ctypes.data) for a in args])
    print('level',l,'triangles',n,dict(zip(parts,(target+left).tolist())),round(time.time()-start,1),flush=True)
    t=t[:len(geometry)]
    active=t[:,0]>=0
    np.savez(work/f'path{l}.npz',history=history[history[:,0]>=0],start=previous,regions=regions,
             end=t,original=original,stick=stick,source=source)
    data={k:t[active&(regions==k)] for k in parts}
    data['wand']=stick
    np.savez(work/f'cuts{l}.npz',**data)
    a=source[active&(regions=='head')]
    assert (a>=0).all() and (keys[a,0]==data['head']).all()
    np.savez(work/f'head{l}.npz',uv=uv[a])
if __name__=='__main__':
    v=poses(int(sys.argv[1]))
    for l in map(int,[s for s in sys.argv[2:] if s.isdigit()] or [2,3]):run(l,v)
