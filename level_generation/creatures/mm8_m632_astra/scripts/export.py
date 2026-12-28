"""Write the two clay assets directly. Assert measured FK against the authored skin before review."""
from pose import *
from rast import vnorm
import json,struct
from fk import G
out=P/'export'
out.mkdir(exist_ok=True)
fac=1.4006/skin_pose(pose('Standing',0))[:,2].max()
axes=I[[0,2,1]]
def xyz(v):return (v@axes)*fac
def write(name,file,v,f,col,rig):
    buf=bytearray()
    mesh=dict(name=name)
    d=dict(asset=dict(version="2.0",generator="Astra / m632 clay"),scenes=[dict(nodes=[0])],scene=0,
           nodes=[dict(name=name,mesh=0)],meshes=[mesh],accessors=[],bufferViews=[],
           materials=[dict(name="Study",pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.79))])
    def acc(x,code=5126):
        x=a(x,{5126:'<f4',5123:'<u2'}[code])
        assert np.isfinite(x).all()
        while len(buf)%4:buf.append(0)
        i=len(d['accessors'])
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=x.nbytes))
        b=dict(bufferView=i,componentType=code,count=len(x),type={1:"SCALAR",3:"VEC3",4:"VEC4",16:"MAT4"}[x.shape[1]])
        if x.shape[1] in (1,3):b.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        d['accessors'].append(b);buf.extend(x.tobytes());return i
    vc=np.zeros((len(v),3))
    vc[f]=a([list(bytes.fromhex(c)) for c in col])[:,None,:]/255.
    assert vc.min()>0
    q=xyz(v);ff=f[:,::-1]
    normal=vnorm(q,ff)
    assert np.min(np.linalg.norm(normal,axis=1))>.99
    attr=dict(POSITION=acc(q),NORMAL=acc(normal),COLOR_0=acc(vc**2.2))
    mesh.update(primitives=[dict(attributes=attr,indices=acc(ff.reshape(-1,1),5123),material=0)])
    if rig:
        assert len(f)<=12000 and len(par)<=110 and W.shape[1]<=4 and np.allclose(W.sum(1),1)
        attr.update(JOINTS_0=acc(J,5123),WEIGHTS_0=acc(W))
        d['nodes'][0]['skin']=0;d['scenes'][0]['nodes'].append(1)
        ids={k:i+1 for i,k in enumerate(par)}
        for k,b in par.items():
            n=dict(name=k,translation=xyz(bind[k]-(bind[b] if b else 0)).tolist())
            d['nodes'].append(n)
            if b:d['nodes'][ids[b]].setdefault('children',[]).append(ids[k])
        ib=a([tr(-xyz(o)).T.flatten() for o in bind.values()])
        d.update(skins=[dict(name="Dwarf",skeleton=1,joints=list(ids.values()),inverseBindMatrices=acc(ib))],animations=[])
        for clip,duration in lengths.items():
            sam=[];ch=[]
            ts=np.linspace(0,duration,round(duration*60)+1);tm=acc(ts[:,None])
            world=[pose(clip,t) for t in ts]
            def channel(key,val):
                ch.append(dict(sampler=len(sam),target=dict(node=ids[k],path=key)))
                sam.append(dict(input=tm,output=acc(val),interpolation='LINEAR'))
            for k,b in par.items():
                z=a([np.linalg.solve(m[b],m[k]) if b else m[k] for m in world])
                delta=xyz(z[:,:3,3])
                if not np.allclose(delta,d['nodes'][ids[k]]['translation'],atol=1e-7):channel('translation',delta)
                r=axes@z[:,:3,:3]@axes
                if k=='Bolt':
                    sc=np.linalg.norm(r,axis=1)
                    if clip=='Attack':channel('scale',sc)
                    r/=sc[:,None,:]
                if not np.allclose(r,I,atol=1e-7):
                    q=Rotation.from_matrix(r).as_quat()
                    q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1.,1.))[:,None]
                    channel('rotation',q)
            d['animations'].append(dict(name=clip,samplers=sam,channels=ch))
    while len(buf)%4:buf.append(0)
    d['buffers']=[dict(byteLength=len(buf))]
    h=json.dumps(d,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4)
    pending=P/'work/tmp'/file.name
    pending.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(h)+len(buf),len(h),b'JSON')+h+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    pending.replace(file)
    print(file.name,len(v),'vertices',len(f),'triangles',file.stat().st_size,'bytes')
    if rig:
        g=G('',file)
        for clip in lengths:
            ts,ww=g.world(clip)
            for i in [0,len(ts)//2,-1]:
                m=pose(clip,ts[i])
                assert all(np.max(abs(ww[k][i,:3,3]-xyz(m[k][:3,3])))<2e-6 for k in par),clip
if __name__=='__main__':
    write("DarkDwarf",out/"mm8_m632.glb",V,F,colors,True)
    write("CrossbowWood",out/"mm8_m632_crossbow_astra.glb",bow,bf,bc,False)
    print(len(bind),'bones. Millimetre scale',fac)
    np.savez(P/'work/groups.npz',names=np.r_[N,bn],fac=fac)
