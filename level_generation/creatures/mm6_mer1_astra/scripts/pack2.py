"""pack2.py [maps folder] [out folder]: near model with the UVs of work/uv2, the maps of work/maps2, three tiers and all clips -> work/near/mm6_mer1.glb, mm6_mer1_club_astra.glb. Geometry, weights and clips come unchanged from export/."""
from parts import *
import sys,rast; from accepted import motion,reuse
MD=Path(sys.argv[1]) if len(sys.argv)>1 else P/'work/maps2'; OUT=Path(sys.argv[2]) if len(sys.argv)>2 else P/'work/near'; OUT.mkdir(parents=True,exist_ok=True); EXT='KHR_materials_variants'; TI=['mer1_a','mer1_b','mer1_c']; stops=json.loads((MD/'ramps.json').read_text())
FAR=__import__('os').environ.get('FAR')=='1'
def pack(body):
    global MD
    file='mm6_mer1.glb' if body else 'mm6_mer1_club_astra.glb'; clay=Glb(P/'export'/file); g=Glb.__new__(Glb); g.B=bytearray(); d=g.d={k:clay.d[k] for k in('asset','scene','scenes','nodes')}; d.update(meshes=[],accessors=[],bufferViews=[],buffers=[{}],materials=[],textures=[],images=[],samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)])
    if body:
        d['extensionsUsed']=[EXT]; d['extensions']={EXT:dict(variants=[dict(name=k) for k in TI])}; d['skins']=json.loads(json.dumps(clay.d['skins'])); d['skins'][0]['inverseBindMatrices']=g.add(clay.acc(clay.d['skins'][0]['inverseBindMatrices']),'MAT4'); d['animations']=[]; reuse(g)
    def tex(n):
        data=(MD/f'{n}.png').read_bytes(); g.B.extend(bytes(-len(g.B)%4)); d['images'].append(dict(name=n,mimeType='image/png',bufferView=len(d['bufferViews']))); d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(data))); g.B.extend(data); d['textures'].append(dict(source=len(d['images'])-1,sampler=0)); return dict(index=len(d['textures'])-1)
    pr=clay.d['meshes'][0]['primitives'][0]; at_=pr['attributes']; pos,nn=clay.acc(at_['POSITION']),clay.acc(at_['NORMAL']); F=clay.acc(pr['indices']).reshape(-1,3); prims=[]; done=np.zeros(len(F),int)
    for key in(['Body','Head'] if body else ['Club']):
        q=dict(np.load(P/f'work/uv2/{key}.npz')); ids=q['ids']; done[ids]+=1; assert np.allclose(pos[F[ids]],q['v'][q['f']]@C,atol=2e-6),key; u,ix=np.unique(np.c_[F[ids].ravel(),q['uv'].reshape(-1,2)],axis=0,return_inverse=True); vi=u[:,0].astype(int); a=dict(TEXCOORD_0=g.add(u[:,1:],'VEC2'),POSITION=g.add(pos[vi],'VEC3',mm=True),NORMAL=g.add(nn[vi],'VEC3'))
        if body:
            for n,t in(('JOINTS_0',5121),('WEIGHTS_0',5126)): a[n]=g.add(clay.acc(at_[n])[vi],'VEC4',t)
        pbr=dict(baseColorTexture=tex(key+'_basecolor'),metallicRoughnessTexture=tex(key+'_orm'),metallicFactor=0,roughnessFactor=1); no=tex(key+'_normal'); mask=tex('Body_mask') if key=='Body' else None; ms=[]
        for i in range(3 if mask else 1): e=dict(openyamm_specular_mask=True,openyamm_specular=1.); e.update(dict(openyamm_region_mask=mask,openyamm_region_ramps=[stops[i]]) if mask and i else {}); ms.append(len(d['materials'])); d['materials'].append(dict(name=f'{key}_{TI[i]}' if mask else key,pbrMetallicRoughness=pbr,normalTexture=no,extras=e))
        p=dict(attributes=a,indices=g.add(ix.reshape(-1,1),'SCALAR',5123),material=ms[0])
        if body: p['extensions']={EXT:dict(mappings=[dict(material=m,variants=[i] if len(ms)>1 else [0,1,2]) for i,m in enumerate(ms)])}
        prims.append(p)
    assert (done==1).all(); d['meshes']=[dict(clay.d['meshes'][0],primitives=prims)]; label=d['meshes'][0]['name']
    if FAR:                                                # far_mesh.py and far_bake.py: levels 1 to 3 with their own paint, then four shadow meshes
        LD=P/'work/lod'; keep=MD; d['materials'].append(dict(name='OpaqueShadow',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1))); sh=len(d['materials'])-1
        def level(z,uv,mats,name):
            z=dict(z); bk=LD/'backs.json'; bk=json.loads(bk.read_text()).get(name,[]) if bk.exists() else []      # backs.py: faces seen from behind through a slit get a reversed copy
            if bk and uv is not None: z['f']=np.vstack([z['f'],z['f'][bk][:,::-1]]); uv=np.concatenate([uv,uv[bk][:,::-1]])
            f=z['f']; fn=np.cross(z['v'][f[:,1]]-z['v'][f[:,0]],z['v'][f[:,2]]-z['v'][f[:,0]]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-15; own=np.where((z['n'][f]*fn[:,None]).sum(2).min(1)<-.05,np.arange(len(f)),-1); c=np.c_[f.ravel(),np.repeat(own,3)]; c=np.c_[c,uv.reshape(-1,2)] if uv is not None else c; u,ix=np.unique(c,axis=0,return_inverse=True); vi=u[:,0].astype(int); o_=u[:,1].astype(int); N_=np.where(o_[:,None]>=0,fn[o_],z['n'][vi])      # a face whose corner normals look the other way takes its own
            a=dict(POSITION=g.add((z['v'][vi]@C).astype('f4'),'VEC3',mm=True),NORMAL=g.add(N_@C,'VEC3'))
            if uv is not None: a['TEXCOORD_0']=g.add(u[:,2:],'VEC2')
            if body: w=z['w'][vi]; o=np.argsort(-w,axis=1)[:,:4]; t=np.take_along_axis(w,o,1).astype('f4'); o=np.where(t>0,o,0); a.update(JOINTS_0=g.add(o,'VEC4',5121),WEIGHTS_0=g.add(t/t.sum(1,keepdims=True),'VEC4',5126))
            p=dict(attributes=a,indices=g.add(ix.reshape(-1,1),'SCALAR',5123),material=mats[0])
            if body: p['extensions']={EXT:dict(mappings=[dict(material=m,variants=[i] if len(mats)>1 else [0,1,2]) for i,m in enumerate(mats)])}
            d['meshes'].append(dict(name=name,primitives=[p]))
        MD=LD/'maps'; o0='lod' if body else 'club'
        for i in (1,2,3):
            n=f'{o0}{i}'; pbr=dict(baseColorTexture=tex(n+'_basecolor'),metallicRoughnessTexture=tex(n+'_orm'),metallicFactor=0,roughnessFactor=1); no=tex(n+'_normal'); mask=tex(n+'_mask') if body else None; ms=[]
            for j in range(3 if body else 1): e=dict(openyamm_specular_mask=True,openyamm_specular=1.); e.update(dict(openyamm_region_mask=mask,openyamm_region_ramps=[stops[j]]) if mask and j else {}); ms.append(len(d['materials'])); d['materials'].append(dict(name=f'{label}_LOD{i}'+(f'_{TI[j]}' if body else ''),pbrMetallicRoughness=pbr,normalTexture=no,extras=e))
            level(np.load(LD/f'{n}.npz'),np.load(LD/f'uv_{n}.npy'),ms,f'{label}_LOD{i}')
        for i in range(4): level(np.load(LD/(f'shadow{i}.npz' if body else f'club{max(i,1)}.npz')),None,[sh],label+(f'_LOD{i}' if i else '')+'_Shadow')
        MD=keep; d['meshes'][0]['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7]); print(label,'levels',[d['accessors'][m['primitives'][0]['indices']]['count']//3 for m in d['meshes'][1:]])
    g.write(OUT/file); print(file,round((OUT/file).stat().st_size/1e6,1),'MB, triangles',len(F))
pack(True); pack(False)
