"""Private, untextured animation check file. No runtime exports."""
from motion import *
def local(M):
    q=M.copy()
    q[...,1:,:,:]=np.linalg.inv(M[...,parents[1:],:,:])@M[...,1:,:,:]
    q[...,0,:3,:]=C.T@M[...,0,:3,:]
    q[...,:3,3]*=.001
    return q
def build():
    np.savez(W/'rig.npz',names=names,bind=bind,parents=parents,joints=joints,weights=weight,v=V,tri=tri,
             tags=tags,body=weights.argmax(1),wood=wood,staff=pfaces)
    (W/'clips.json').write_text(json.dumps(clips))
    if "prepare" in sys.argv:return
    b=Glb.__new__(Glb)
    b.bin=bytearray()
    b.json=j=dict(asset=dict(version='2.0'),buffers=[{}],scenes=[dict(nodes=[0,len(names)])],
                  scene=0,nodes=[],meshes=[],animations=[])
    def acc(v,k='VEC3',integer=False):
        if not integer:return b.append_accessor(v,k)
        a=np.asarray(v,'<u2')
        b.bin+=bytes(-len(b.bin)%4)
        j.setdefault('bufferViews',[]).append(dict(buffer=0,byteOffset=len(b.bin),byteLength=a.nbytes))
        b.bin+=a.tobytes()
        j.setdefault('accessors',[]).append(dict(bufferView=len(j['bufferViews'])-1,componentType=5123,count=len(a),type=k))
        return len(j['accessors'])-1
    # The independent B_Staff mesh uses glTF +Y up, the Blender prop uses +Z.
    # Convert the attachment basis and the socket together, including inverse binds.
    rest=bind.copy()
    for node in ('B_Staff','Socket_Staff_Head'):
        rest[index[node],:3,:3]=C
    for i,m in enumerate(local(rest)):
        node=dict(name=names[i],translation=m[:3,3].tolist(),rotation=Rot.from_matrix(m[:3,:3]).as_quat().tolist())
        links=np.flatnonzero(parents==i).tolist()
        if links:node['children']=links
        j['nodes'].append(node)
    j['nodes'].append(dict(name='Sorcerer',mesh=0,skin=0))
    bb=rest.copy()
    bb[:,:3]=C.T@bb[:,:3]
    bb[:,:3,3]*=.001
    j['skins']=[dict(joints=list(range(len(names))),skeleton=0,
                     inverseBindMatrices=acc(np.linalg.inv(bb).transpose(0,2,1),'MAT4'))]
    pos=V@C*.001
    a,b0,c=pos[tri].transpose(1,0,2)
    raw=np.cross(b0-a,c-a)
    nn=np.array([np.bincount(tri.ravel(),np.repeat(r,3),minlength=len(V)) for r in raw.T]).T
    nn/=np.maximum(1e-10,np.linalg.norm(nn,axis=1)[:,None])
    attrs=dict(POSITION=acc(pos),NORMAL=acc(nn),JOINTS_0=acc(joints,'VEC4',True),WEIGHTS_0=acc(weight,'VEC4'))
    j['meshes'].append(dict(name='Sorcerer',primitives=[dict(attributes=attrs,indices=acc(tri.ravel(),'SCALAR',True))]))
    for name in clips:
        G=np.load(W/(name+'_bake.npy'))
        np.save(W/(name+"_half.npy"),G)
        t=acc(np.arange(len(G))/60,'SCALAR')
        a=dict(name=name,samplers=[],channels=[])
        L=local(G@rest)
        for i in range(len(names)):
            scale=np.linalg.norm(L[:,i,:3,:3],axis=1)
            r=Rot.from_matrix(L[:,i,:3,:3]/scale[:,None,:]).as_quat()
            r[1:]*=np.cumprod(np.where((r[1:]*r[:-1]).sum(1)<0,-1,1))[:,None]
            for k,v in [('translation',L[:,i,:3,3]),('rotation',r),('scale',scale)]:
                # Reset death-only stretch when Blender switches directly to another action.
                if k=='scale' and np.allclose(v,1) and not names[i].endswith('_6'):continue
                a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=i,path=k)))
                a['samplers'].append(dict(input=t,output=acc(v,'VEC'+str(v.shape[1]))))
        events={'Attack':.75,'Cast':.85,'Strike':.60}
        if name in events:a['extras']=dict(impact_s=events[name])
        j['animations'].append(a)
    path=W/'check.glb'
    b.write(path)
    m=Model(Glb(path))
    for role in clips:
        g=np.load(W/(role+'_bake.npy'))
        t=len(g)//2
        v=m.skinned_positions(m.world(m.sample(role,t/60)))[0][0]@C.T*1000
        assert np.max(abs(v-skinning(g[t])))<.01
        for k in (0,t,len(g)-1):
            world=m.world(m.sample(role,k/60))
            prop=apply(world[index['B_Staff']],wood@C*.001)@C.T*1000
            assert np.max(abs(prop-apply(g[k,index['B_Staff']]@bind[index['B_Staff']],wood)))<.01
if __name__=='__main__':build()
