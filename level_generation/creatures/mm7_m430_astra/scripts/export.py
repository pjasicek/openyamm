"""Write the clay probe with sampled local channels and a separate attachment. No production UV data."""
import struct
from motion import *
C=np.array([[1,0,0],[0,0,1],[0,-1,0.]])
colors=dict(Skull='a9ac95',Hair='bebcba',Underhair='545050',Temple='68625c',Ear='a9ac95',Void='0e0b0c',Socket='100c0d',Nose='1d1413',Mouth='6f6053',Lips='9c927d',
            Throat='a9ac95',Tendon='a9ac95',Ribs='a9ac95',Belt='523524',Ends='513320',Knot='5b3923',Lining='281f1c',
            Haft='211c1c',Guard='433d3b',Blade='b7bdc5',Blood='b30810',Pommel='302b2b')
def color(n):
    label=n[1:] if n[0] in 'RL' else ''
    return colors.get(n,dict(Inside='423329',Digit='a9ac95',Wrist='a9ac95',Palm='a9ac95',Nail='302a2a').get(label,'866e59'))
def acc(x,typ,fmt='f4',bounds=False):
    a=np.ascontiguousarray(x,dtype=fmt)
    assert np.isfinite(a).all()
    blob.extend(bytes(-len(blob)%4))
    views=doc['bufferViews']
    desc=dict(type=typ,componentType={'u1':5121,'u2':5123,'f4':5126}[fmt],bufferView=len(views),count=len(a))
    if bounds:desc.update(min=a.reshape(len(a),-1).min(0).tolist(),max=a.reshape(len(a),-1).max(0).tolist())
    views.append(dict(buffer=0,byteOffset=len(blob),byteLength=a.nbytes))
    blob.extend(a.tobytes());doc['accessors'].append(desc)
    return len(doc['accessors'])-1
def channel(a,input,i,k,v):
    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=i,path=k)))
    a['samplers'].append(dict(input=input,output=acc(v,'VEC4' if k=='rotation' else 'VEC3')))
def animate(nodes,body,knife):
    assert len(names)<=110
    # Keep the look pivots below the jaw. Rebase the animation with the same offsets.
    offsets={'B_Neck':[0,-.071,0], 'B_Head':[0,-.072,-.018]}
    pivots=rest.copy()
    for key,offset in offsets.items():pivots[names.index(key)]+=offset
    for i,k in enumerate(names):
        p=parent[i]
        nodes.append(dict(name=k,translation=(C@(pivots[i]-(pivots[p] if p>=0 else 0))).tolist()))
        if p>=0:nodes[p].setdefault('children',[]).append(i)
    ib=np.tile(np.eye(4),(len(names),1,1));ib[:,:3,3]=-pivots@C.T
    doc['skins']=[dict(joints=list(range(len(names))),skeleton=0,inverseBindMatrices=acc(ib.transpose(0,2,1),'MAT4'))]
    for clip in durations:
        t,r,v=animation(clip)
        if clip in ('Death','Dead'):
            # Ground the fall on actual surfaces, including the weapon.
            w=body['w'];x=body['v']
            for f,(M,y) in enumerate(zip(r,v)):
                z=(w@M[:,2]*x).sum(1)+w@(y[:,2]-(M[:,2]*rest).sum(1))
                d=names.index('Dagger')
                low=min(z.min(),(knife['v']@M[d,2]).min()+y[d,2])
                v[f,:,2]-=low
        for key,offset in offsets.items():
            i=names.index(key)
            v[:,i]+=r[:,i]@offset
        a=dict(name=clip,channels=[],samplers=[])
        at=acc(t,'SCALAR',bounds=True)
        for i,k in enumerate(names):
            p=parent[i]
            B=r[:,p].transpose(0,2,1) if p>=0 else np.eye(3)[None]
            q=Rotation.from_matrix(C@B@r[:,i]@C.T).as_quat()
            q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
            tr=np.einsum('fij,fj->fi',C@B,v[:,i]-(v[:,p] if p>=0 else 0))
            if abs(q[:,:3]).max()>1e-7:channel(a,at,i,'rotation',q)
            if np.max(abs(tr-nodes[i]['translation']))>1e-7:channel(a,at,i,'translation',tr)
        doc['animations'].append(a)
def chest_fit(v):
    # Tuck the lower ribs into the wrap. At the upper chest keep the exposed ridges
    # inside the V, and lower the cut of the covered shoulder under the collar.
    x,y,z=v.T
    t=np.interp(z,[1.34,1.395,1.425],[1,.42,0])
    side=np.interp(abs(x),[.018,.061,.101],[0,.66,1])
    y+=np.interp(y,[-.10,-.04],[1,0])*(.028*t+.017*side*np.interp(z,[1.375,1.43],[1,0]))
    z-=.028*np.interp(abs(x),[.054,.116],[0,1])*np.interp(z,[1.435,1.526],[1,0])
    return v
def export(label,file,count):
    global blob,doc
    blob=bytearray()
    doc=dict(asset=dict(version='2.0',generator='OpenYAMM Wight clay'),scene=0,scenes=[],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[])
    nodes=doc['nodes'];body=label=='Wight'
    if body:
        doc['animations']=[]

    roots=[0] if body else []
    mat={}
    for level in range(count):
        d=np.load(P/f'work/{label}{level}.npz')
        v,f,m,w=(d[k] for k in ('v','f','m','w'))
        if body and level in (1,2,3):
            from far import replace
            v,f,m,w=replace(level,v,f,m,w)
        m=m.astype('U20')
        if not body:m[(m=='Blade')&(v[f,2].mean(1)<-.274)]='Blood'
        if body:
            if level:
                # A collapse can blend six rails. Interpolate the four enclosing
                # rails again so weight truncation cannot tear the flattened skirt.
                ix=np.unique(f[np.isin(m,['Skirt','Lining'])])
                x,y,z=1000*v[ix].T
                h=[0,180,405,670,900,1040]
                t=np.clip(.5+y/980,0,1)
                w[ix]=0
                for j,hat in enumerate(np.eye(len(h))):
                    g=np.interp(z,h,hat)
                    if j==5:w[ix,names.index('B_Pelvis')]=g
                    else:
                        w[ix,names.index(f'Skirt{j}0')]=g*(1-t)
                        w[ix,names.index(f'Skirt{j}1')]=g*t
            skin=np.unique(f[np.isin(m,'Skull Ear Socket Nose Lips Mouth Throat Ribs Tendon'.split())])
            v[skin]=chest_fit(v[skin])
            # Preserve room for the back of the skull at the corner of the look envelope.
            trim=np.unique(f[m=='Wrap'])
            u,y,z=v[trim].T
            v[trim,2]-=.033*np.clip((y+.015)/.08,0,1)*np.clip((z-1.473)/.062,0,1)
            from crown import fit
            v,f,m,w=fit(level,v,f,m,w)
            if not level:
                assert len(f)<=12000
                animate(nodes,{'v':v,'w':w},np.load(P/'work/Knife0.npz'))
        # A collapsed tube can leave coplanar opposite triangles. Remove those before averaging.
        keys,ind,num=np.unique(np.sort(f,axis=1),axis=0,return_inverse=True,return_counts=True)
        keep=(num[ind.ravel()]==1)&(np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-12)
        f,m=f[keep],m[keep]
        if level>=4:
            from far import orient_shadow
            orient_shadow(v,f)
        n=np.zeros_like(v)
        raw=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        raw/=np.maximum(1e-14,np.linalg.norm(raw,axis=1)[:,None])
        for j in range(3):np.add.at(n,f[:,j],raw)
        weak=np.linalg.norm(n,axis=1)<1e-8
        for j in range(3):n[f[weak[f[:,j]],j]]=raw[weak[f[:,j]]]
        n/=np.maximum(1e-12,np.linalg.norm(n,axis=1)[:,None])
        nm=label+('' if not level else '_LOD'+str(level) if level<4 else '_Shadow_LOD'+str(level-4))
        mesh=dict(name=nm,primitives=[])
        if level==0:
            mesh['extras']=dict(openyamm_lods=[1,2,3])
            if body:mesh['extras']['openyamm_shadow_lods']=[4,5,6,7]
        for k in np.unique(m) if level<4 else ['Shadow']:
            tri=f[m==k] if level<4 else f
            ix,inv=np.unique(tri.ravel(),return_inverse=True)
            at=dict(POSITION=acc(v[ix]@C.T,'VEC3',bounds=True),NORMAL=acc(n[ix]@C.T,'VEC3'))
            if body:
                j=np.argsort(-w[ix])[:,:4]
                wt=np.take_along_axis(w[ix],j,axis=1)
                at.update(JOINTS_0=acc(j,'VEC4','u1'),WEIGHTS_0=acc(wt/wt.sum(1)[:,None],'VEC4'))
            if k not in mat:
                mat[k]=len(mat)
                rgb=(np.array(list(bytes.fromhex(color(k))))/255.)**2.2
                doc['materials'].append(dict(name=k,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],metallicFactor=0,roughnessFactor=.89)))
            mesh['primitives'].append(dict(attributes=at,indices=acc(inv,'SCALAR','u2'),material=mat[k]))
        doc['meshes'].append(mesh)
        if level==0:
            roots.append(len(nodes))
            node=dict(name=label,mesh=0)
            if body:node['skin']=0
            nodes.append(node)
    doc['scenes'].append(dict(nodes=roots))
    blob.extend(bytes(-len(blob)%4));doc['buffers']=[dict(byteLength=len(blob))]
    s=json.dumps(doc,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
    (P/'export'/file).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(blob),len(s),b'JSON')+s+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
if __name__=='__main__':
    export('Wight','mm7_m430.glb',8)
    export('Knife','mm7_m430_dagger_astra.glb',4)
