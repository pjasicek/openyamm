from common import *
from glblib import Glb
a=np.load(W/'shape.npz',allow_pickle=True)
v=a['v']*.001
f=a['f']
n=a['n']; tags=a['tags']; mats=a['mats']
bones=a['bones'].item(); names=list(bones)
par={k:p for k,(p,x) in bones.items()}
bind={k:np.array(x,dtype=float) for k,(p,x) in bones.items()}
j=np.zeros((len(v),4),np.uint16);w=np.zeros_like(j,float)
for i,d in enumerate(a['w']):
    for t,(key,value) in enumerate(d.items()):
        j[i,t]=names.index(key);w[i,t]=value
assert np.max(abs(w.sum(1)-1))<1e-5
palette=dict(suede='c6b8a0',skin='dbaf90',hair='80563c',knit='51826b',hide='926956',fleece='efe6d2',leather='705040',stud='ddd9ce',dark='30201d',sole='402f29',white='ddd4c6',iris='416375')
def write(clips):
    model.parent.mkdir(exist_ok=True)
    g=Glb.__new__(Glb);g.B=bytearray()
    g.d=d=dict(asset=dict(version='2.0',generator='Astra / Blender'),buffers=[{}],accessors=[],bufferViews=[],scenes=[dict(nodes=[0,len(names)])],scene=0,nodes=[],meshes=[],materials=[],animations=[])
    arm=[]
    for k in names:
        arm.append(dict(name=k,translation=((bind[k]-bind.get(par[k],0))*.001).tolist()))
        if par[k]:arm[names.index(par[k])].setdefault('children',[]).append(names.index(k))
    ib=np.tile(np.eye(4),(len(names),1,1));ib[:,3,:3]=-np.array(list(bind.values()))*.001
    d['skins']=[dict(joints=list(range(len(names))),inverseBindMatrices=g.add(ib,'MAT4'),skeleton=0)]
    d['nodes']=arm+[dict(name='Dwarf',mesh=0,skin=0)]
    prim=[]; order=[]
    for mi,(m,color) in enumerate(palette.items()):
        ix=np.where(mats==m)[0];order.extend(ix)
        q=f[mats[f[:,0]]==m];assert (mats[q]==m).all()
        d['materials'].append(dict(name=m,pbrMetallicRoughness=dict(baseColorFactor=[*((np.frombuffer(bytes.fromhex(color),dtype=np.uint8)/255.)**2.2).tolist(),1],metallicFactor=0,roughnessFactor=.84)))
        attr=dict(POSITION=g.add(v[ix],'VEC3',mm=True),NORMAL=g.add(n[ix],'VEC3'),JOINTS_0=g.add(j[ix],'VEC4',5123),WEIGHTS_0=g.add(w[ix],'VEC4'))
        prim.append(dict(attributes=attr,material=mi,indices=g.add(np.searchsorted(ix,q).ravel(),'SCALAR',5123)))
    d['meshes']=[dict(name='Dwarf',primitives=prim)]
    np.save(W/'tags.npy',tags[order])
    for c,(times,poses) in clips.items():
        ti=g.add(times,'SCALAR',mm=True);an=dict(name=c,samplers=[],channels=[])
        for i,k in enumerate(names):
            local=[(pose[par[k]][1].T@(pose[k][0]-pose[par[k]][0]),pose[par[k]][1].T@pose[k][1]) if par[k] else pose[k] for pose in poses]
            q=Rot.from_matrix([x[1] for x in local]).as_quat()
            for u in range(1,len(q)):
                if q[u]@q[u-1]<0:q[u]*=-1
            for key,arr,kind in [('rotation',q,'VEC4'),('translation',np.array([x[0] for x in local])*.001,'VEC3')]:
                if key=='translation' and np.allclose(arr,arm[i]['translation'],atol=1e-7):continue
                an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=i,path=key)))
                an['samplers'].append(dict(input=ti,output=g.add(arr,kind),interpolation='LINEAR'))
        d['animations'].append(an)
    assert len(names)<=110 and len(f)<=12000,(len(names),len(f))
    g.write(model)
    print(model,len(f),len(names))
