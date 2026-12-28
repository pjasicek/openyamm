"""Write the clay checkpoint or the textured GLBs. Same world-to-local conversion as the pirate, with a free socket in Death."""
from motion import *
import struct
E=P/'export'
E.mkdir(exist_ok=True)
def write(g,clips=None):
    doc=dict(asset=dict(version='2.0',generator='OpenYAMM m438 Astra'),scene=0,scenes=[{'nodes':[0]}],
             meshes=[],nodes=[],accessors=[],bufferViews=[],materials=[{'name':'Clay',
             'pbrMetallicRoughness':dict(metallicFactor=0,roughnessFactor=.86)}])
    data=bytearray()
    def acc(x,kind,dtype='f4'):
        a=np.ascontiguousarray(x,dtype)
        assert np.isfinite(a).all()
        data.extend(bytes(-len(data)%4))
        v=dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes)
        data.extend(a.tobytes())
        rec=dict(componentType={'u1':5121,'u2':5123,'f4':5126}[dtype],type=kind,count=len(a),bufferView=len(doc['bufferViews']))
        if kind in ('VEC3','SCALAR'):
            b=a.reshape(len(a),-1)
            rec.update(min=b.min(0).tolist(),max=b.max(0).tolist())
        doc['bufferViews'].append(v);doc['accessors'].append(rec)
        return len(doc['accessors'])-1
    final="--final" in sys.argv
    if not final:attr=dict(POSITION=acc(g['v']@C,'VEC3'),NORMAL=acc(unit(g['n'])@C,'VEC3'),COLOR_0=acc(g['c'],'VEC3'))
    part='Sword' if not clips else 'Zombie'
    node=dict(name=part,mesh=0)
    if clips:
        if not final:attr.update(JOINTS_0=acc(g['j'],'VEC4','u1'),WEIGHTS_0=acc(g['w'],'VEC4'))
        node['skin']=0
        par=bind['parent']
        def local(p,r):
            q=C.T@r@C;x=p@C
            a=q[:,par].swapaxes(-1,-2)
            a[:,0]=np.eye(3)
            d=x-x[:,par];d[:,0]=x[:,0]
            return (a@d[...,None])[...,0],a@q
        x,q=local(bind['p'][None],bind['r'][None])
        inv=np.tile(np.eye(4),(len(names),1,1))
        inv[:,:3,:3]=(C.T@bind['r']@C).transpose(0,2,1)
        inv[:,:3,3]=-(inv[:,:3,:3]@(bind['p']@C)[:,:,None])[:,:,0]
        doc['skins']=[dict(name='ZombieRig',skeleton=0,joints=list(range(len(names))),
            inverseBindMatrices=acc(inv.transpose(0,2,1).reshape(-1,16),'MAT4'))]
        for j,k in enumerate(names):
            n=dict(name='Sword' if k=='Sword' else 'B_'+k,translation=x[0,j].tolist(),
                   rotation=Rotation.from_matrix(q[0,j]).as_quat().tolist())
            if j in par:n['children']=np.flatnonzero(par==j).tolist()
            doc['nodes'].append(n)
        doc['scenes'][0]['nodes'].append(len(names))
        doc['animations']=[]
        for name,(p,r) in clips.items():
            pos,rot=local(p,r)
            at=acc(np.arange(len(p))/(120 if name in ("Walk2","Walking","Jog","Running","Sprint") else 30),'SCALAR')
            a=dict(name=name,samplers=[],channels=[])
            for j in range(len(names)):
                quat=Rotation.from_matrix(rot[:,j]).as_quat()
                quat[1:]*=np.cumprod(np.where((quat[1:]*quat[:-1]).sum(1)<0,-1,1))[:,None]
                for path,typ,array in [('translation','VEC3',pos[:,j]),('rotation','VEC4',quat)]:
                    if path=='translation' and np.max(np.abs(array-x[0,j]))<1e-6:continue
                    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=j,path=path)))
                    a['samplers'].append(dict(input=at,output=acc(array,typ),interpolation='LINEAR'))
            doc['animations'].append(a)
    doc['nodes'].append(node)
    if final:surface(doc,data,acc,g,part,bool(clips))
    else:doc['meshes'].append(dict(name=part,primitives=[dict(attributes=attr,material=0,indices=acc(g['f'].ravel(),'SCALAR','u2'))]))
    data.extend(bytes(-len(data)%4));doc['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    path=E/('mm7_m438.glb' if clips else 'mm7_m438_forearm_astra.glb')
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(path,len(g['f']))
def surface(doc,data,acc,g,part,actor):
    ext='KHR_materials_variants'
    doc.update(images=[],textures=[],materials=[])
    if actor:
        doc.update(extensionsUsed=[ext],extensions={ext:dict(variants=[dict(name='m438_'+k) for k in 'abc'])})
    def tex(key):
        raw=(P/'textures'/(key+'.png')).read_bytes()
        data.extend(bytes(-len(data)%4))
        doc['images'].append(dict(name=key,mimeType='image/png',bufferView=len(doc['bufferViews'])))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)))
        data.extend(raw)
        i=len(doc['textures']);doc['textures'].append(dict(source=i))
        return dict(index=i)
    def material(name,level):
        start=len(doc['materials'])
        if level>3:
            doc['materials'].append(dict(name=name))
            return start
        pbr=dict(baseColorTexture=tex(name+'_Base'),metallicFactor=0,roughnessFactor=.88 if level else 1)
        content=dict(pbrMetallicRoughness=pbr)
        if not level:
            pbr['metallicRoughnessTexture']=tex(name+'_ORM')
            content.update(normalTexture=tex(name+'_Normal'))
        if actor:
            mask=tex(name+'_Mask')
            for tier,tint in zip('abc',[[1.32,.93,.49],[1.,.996,.98],[.22,.215,.23]]):
                colors=(np.linspace(.003,.40,16)[:,None]*tint).clip(0,1)
                if tier=='a':
                    colors[:3]*=[.75,1.05,1.]
                elif tier=='b':
                    colors=(.102+np.linspace(.003,.40,16)[:,None]*1.18)*tint
                    colors[0]=[.035,.035,.034]
                else:
                    # Fade the brightest folds to charcoal, while the seat stays black in daylight.
                    colors+=np.clip(np.linspace(.003,.40,16)[:,None]-.081,0,.082)*.77
                extras=dict(openyamm_region_mask=mask,openyamm_region_ramps=[dict(range=[.003,.40],colors=colors.tolist())])
                doc['materials'].append(dict(name=name+'_'+tier,extras=extras,**content))
        else:doc['materials'].append(dict(name=name,**content))
        return start
    base='Body' if actor else 'Arm'
    for level in range(8 if actor else 4):
        key=base+str(level)
        src=dict(np.load(W/(key+'.npz'))) if level else g
        name=part+('_LOD'+str(level%4) if level%4 else '')+('_Shadow' if level>3 else '')
        surf=dict(name=name,primitives=[])
        if level==0:
            surf['extras']=dict(openyamm_lods=[1,2,3])
            if actor:surf['extras']['openyamm_shadow_lods']=[4,5,6,7]
        doc['meshes'].append(surf)
        for label in ([key] if level else ['Head','Body'] if actor else ['Arm']):
            if level>3:
                ids=np.arange(len(src['v']));faces=src['f']
            else:
                sheet=src if level else np.load(W/'frozen'/(label+'.npz'))
                corners=src['f'] if level else src['f'][sheet['fid']]
                rows,faces=np.unique(np.c_[corners.ravel(),sheet['uv'].reshape(-1,2)],axis=0,return_inverse=True)
                ids=rows[:,0].astype(int)
            attr=dict(POSITION=acc(src['v'][ids]@C,'VEC3'),NORMAL=acc(unit(src['n'][ids])@C,'VEC3'))
            if level<=3:attr['TEXCOORD_0']=acc(rows[:,1:],'VEC2')
            if actor:attr.update(JOINTS_0=acc(src['j'][ids],'VEC4','u1'),WEIGHTS_0=acc(src['w'][ids],'VEC4'))
            mat=material(label,level)
            prim=dict(attributes=attr,material=mat,indices=acc(faces.ravel(),'SCALAR','u2'))
            if actor and level<=3:
                prim['extensions']={ext:dict(mappings=[dict(material=mat+i,variants=[i]) for i in range(3)])}
            surf['primitives'].append(prim)
if __name__=='__main__':
    write(club)
    write(body,clips())
