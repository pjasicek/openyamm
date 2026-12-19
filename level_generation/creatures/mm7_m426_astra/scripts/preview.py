"""Write the sampled joint curves and two clay primitives, then reopen the GLB for all review poses."""
from drape import *
from review import normals
preview=work/'m426_astra_preview.glb'
main=list(frames)[:9]
def glb(clips,path):
    g=Glb.__new__(Glb)
    g.bin=bytearray()
    nodes=[]
    g.json=dict(asset=dict(version='2.0',generator='OpenYAMM / Astra'),scene=0,scenes=[dict(nodes=[0,len(bones)])],
                nodes=nodes,animations=[],buffers=[{}],meshes=[],materials=[])
    def integer(data,kind):
        values=np.ascontiguousarray(data,np.uint16)
        g.bin+=b'\0'*(-len(g.bin)%4)
        views=g.json['bufferViews']
        views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=values.nbytes))
        g.bin+=values.tobytes()
        g.json['buffers'][0]['byteLength']=len(g.bin)
        acc=g.json['accessors']
        acc.append(dict(bufferView=len(views)-1,componentType=5123,count=len(values),type=kind))
        return len(acc)-1
    def node(k,b,pos,**kw):
        if b is not None:nodes[b].setdefault('children',[]).append(len(nodes))
        nodes.append(dict(name=k,translation=(C@pos*.001).tolist(),**kw))
        return len(nodes)-1
    for k in bones:
        b=parent[k]
        node('B_'+k,index(b) if b else None,base[k]-(base[b] if b else 0))
    node('M426',None,[0,0,0],mesh=0,skin=0)
    staff=node('Staff',index('L_Hand'),grip_offset,mesh=1,rotation=Rotation.from_matrix(C@staff_axes@C.T).as_quat().tolist())
    node('Socket_Staff_Head',staff,[0,0,382])
    for s,sign in sides:node('Socket_Palm_'+s[0],index(s+'Hand'),np.diag([sign,1,1])@basis@[0,-12,56])
    ibm=np.tile(np.eye(4),(len(bones),1,1))
    ibm[:,3,:3]=-origins@C.T*.001
    g.json['skins']=[dict(name='Bip01',skeleton=0,joints=list(range(len(bones))),
                          inverseBindMatrices=g.append_accessor(ibm,'MAT4'))]
    for name,v,t,labels in [('M426',bind,T,tags),('Staff',wand['v'],wand['tri'],wand['tag'])]:
        normal=np.zeros_like(v)
        np.add.at(normal,t,normals(v,t))
        attrs=dict(POSITION=g.append_accessor(v@C.T*.001,'VEC3'),NORMAL=g.append_accessor(unit(normal)@C.T,'VEC3'))
        if name=='M426':attrs.update(JOINTS_0=integer(J,'VEC4'),WEIGHTS_0=g.append_accessor(W,'VEC4'))
        primitives=[]
        g.json['meshes'].append(dict(name=name,primitives=primitives))
        head=np.isin(labels,'Face Lip Brow Lash Pupil Ear Earring Iris Eye Neck Hair'.split())
        for part,mask,grey in [('Body',~head,.36),('Head',head,.46)] if name=='M426' else [('Wand',~head,.29)]:
            mat=dict(name=part,pbrMetallicRoughness=dict(baseColorFactor=[grey,grey,grey,1],metallicFactor=0,roughnessFactor=.65))
            primitives.append(dict(attributes=attrs,indices=integer(t[mask].ravel(),'SCALAR'),material=len(g.json['materials'])))
            g.json['materials'].append(mat)
    for name in clips:
        p,r=bake(name)
        assert np.isfinite(p).all() and np.allclose(np.linalg.det(r),1)
        time=g.append_accessor(np.arange(len(p))/30,'SCALAR')
        channels=[]
        samplers=[]
        g.json['animations'].append(dict(name=name,channels=channels,samplers=samplers))
        for j,k in enumerate(bones):
            b=parent[k]
            inverse=r[:,index(b)].transpose(0,2,1) if b else np.broadcast_to(I,r[:,0].shape)
            loc=np.einsum('nij,nj->ni',inverse,p[:,j]-(p[:,index(b)] if b else 0))@C.T*.001
            q=Rotation.from_matrix(C@inverse@r[:,j]@C.T).as_quat()
            q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
            for what,data,kind in [('translation',loc,'VEC3'),('rotation',q,'VEC4')]:
                if np.allclose(data,nodes[j].get(what,[0,0,0,1]),atol=1e-7):continue
                channels.append(dict(sampler=len(samplers),target=dict(node=j,path=what)))
                samplers.append(dict(input=time,output=g.append_accessor(data,kind),interpolation='LINEAR'))
    g.write(path)
def reopen(path):
    model=Model(Glb(path))
    for name in model.clips:
        n=frames[name]
        times=np.arange(2*n+1)/60
        w=np.array([model.world(model.sample(name,t)) for t in times])
        p=w[:,:,:3,3]@C*1000
        r=C.T@w[:,:,:3,:3]@C
        vertices=np.array([skin_at(b,q,np.arange(len(V))) for q,b in zip(p,r)])
        staff=wand['v']@r[:,len(bones)+1].transpose(0,2,1)+p[:,len(bones)+1,None]
        # Independent check of inverse binds, handedness and world evaluation, including first and last.
        for j in [0,n,-1]:
            test=next(x for x,part in zip(model.skinned_positions(w[j]),model.primitives) if part['skinned'])[0]
            assert np.max(abs(test@C*1000-vertices[j]))<.01
        if name in loops:assert np.max(abs(vertices[0]-vertices[-1]))<.01
        print(name,len(vertices),vertices[:,:,2].min().round(1),staff[:,:,2].min().round(1),flush=True)
        np.savez(work/(name+'.npz'),v=vertices.astype('f'),staff=staff.astype('f'),p=p,r=r)
if __name__=='__main__':
    glb(sys.argv[1:] or main,preview)
    reopen(preview)
    if len(sys.argv)>1:sys.exit(0)
    audition=work/'auditions.glb'
    glb(list(frames)[9:],audition)
    reopen(audition)
