"""Append skinned colour levels and seam-welded shadow meshes to the checked Blender export."""
from means4 import *
import copy, yaml
from floor_audit import audit

output=P/'export'/(P.name+'.glb')
levels=[5000,2016,1200]
ext='KHR_materials_variants'

def embed(g,payload):
    g.bin+=bytes(-len(g.bin)%4)
    views=g.json['bufferViews']
    views.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(payload)))
    g.bin+=payload
    g.json['buffers'][0]['byteLength']=len(g.bin)
    return len(views)-1

def add_maps(g,level):
    doc=g.json
    shift=len(doc['textures'])
    for im in doc['images'][:8]:
        buf=embed(g,(D/f'lod{level}'/(im['name']+'.png')).read_bytes())
        doc['textures'].append(dict(source=len(doc['images'])))
        doc['images'].append(dict(im,bufferView=buf,name=im['name']+f'_LOD{level}'))
    start=len(doc['materials'])
    for m in copy.deepcopy(doc['materials'][:6]):
        pbr=m['pbrMetallicRoughness']
        for field in [pbr['baseColorTexture'],pbr['metallicRoughnessTexture'],m['normalTexture'],
                      m['extras']['openyamm_region_mask']]:field['index']+=shift
        m['name']+=f'_LOD{level}'
        doc['materials'].append(m)
    return start

def export():
    g=Glb(D/'near.glb')
    doc=g.json
    meshes=doc['meshes']
    near,=meshes
    skin={key:np.zeros((len(v),4)) for key in ['JOINTS_0','WEIGHTS_0']}
    for i,prim in enumerate(near['primitives']):
        ids=g.accessor(prim['indices']).astype(int).reshape(-1,3)
        for key,a in skin.items():
            value=g.accessor(prim['attributes'][key])[ids]
            a[t[head==i]]=value
            assert np.allclose(a[t[head==i]],value)
    assert np.allclose(skin['WEIGHTS_0'].sum(1),1)
    def uint16(q,kind):
        assert q.max()<65536 and q.min()>=0
        j=embed(g,np.asarray(q,'<u2').tobytes())
        doc['accessors'].append(dict(bufferView=j,componentType=5123,count=len(q),type=kind))
        return len(doc['accessors'])-1
    def primitive(i,offset,ids,ix,n,u):
        p=copy.deepcopy(near['primitives'][i])
        p['material']+=offset
        for row in p['extensions'][ext]['mappings']:row['material']+=offset
        p['attributes']=dict(POSITION=g.append_accessor(points[ids]@C/1000,'VEC3'),NORMAL=g.append_accessor(n,'VEC3'),
            TEXCOORD_0=g.append_accessor(u,'VEC2'),JOINTS_0=uint16(skin['JOINTS_0'][ids],'VEC4'),
            WEIGHTS_0=g.append_accessor(skin['WEIGHTS_0'][ids],'VEC4'))
        p['indices']=uint16(ix.ravel(),'SCALAR')
        return p
    shadows=[]
    stats=[]
    for level,count in enumerate([0]+levels):
        name='M406'+(f'_LOD{level}' if level else '')
        if level:
            a=np.load(D/f'mesh{count}.npz')
            f=a['faces']
            assert np.array_equal(f,np.load(D/f'faces{count}.npy'))
            points=grip(level,f)
            offset=add_maps(g,level) if level>=2 else 0
            mesh=dict(name=name,primitives=[])
            for i in [0,1]:
                sel=(f[:,0]>=0)&(head==i)
                corners=np.column_stack([f[sel].ravel(),a['norm'][sel].reshape(-1,3),a['uv'][sel].reshape(-1,2)])
                keys,ix=np.unique(corners.astype('f'),axis=0,return_inverse=True)
                mesh['primitives'].append(primitive(i,offset,keys[:,0].astype(int),ix,keys[:,1:4],keys[:,4:]))
            meshes.append(mesh)
            q=evaluate(f,a['uv'],level)
            assert max(max(m['linear_Y_error'],m['sRGB_error']) for m in q.values())<.03
            (out/f'means{level}.json').write_text(json.dumps(q,indent=2))
        else:f,points=t,v
        sel=f[:,0]>=0
        ids,ix=np.unique(f[sel],return_inverse=True)
        ix=ix.reshape(-1,3)
        n=np.zeros((len(ids),3))
        normal=geometry(points[f[sel]])[1]@C
        for j in range(3):np.add.at(n,ix[:,j],normal)
        assert np.all(np.linalg.norm(n,axis=1)>1.e-6)
        shadows.append(dict(name=name+'_Shadow',primitives=[primitive(0,0,ids,ix,unit(n),np.zeros((len(ids),2)))]))
        stats.append(dict(level=level,triangles=int(sel.sum()),head=int((sel&head).sum()),face=int((sel&face).sum()),
            vertices=sum(doc['accessors'][p['attributes']['POSITION']]['count'] for p in meshes[level]['primitives']),
            shadow_vertices=len(ids)))
    meshes.extend(shadows)
    near['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    output.parent.mkdir(exist_ok=True)
    g.write(output)
    g=Glb(output)
    assert len(g.json['meshes'])==8 and len(g.json['materials'])==18
    assert {q['name'] for q in g.json['animations']}==set(roles)
    nodes=g.json['nodes']
    assert [n['name'] for n in nodes if 'mesh' in n]==['M406']
    names=[n.get('name') for n in nodes]
    assert names.index('Sword') in nodes[names.index('Bip01 R Hand')]['children']
    assert len(g.json['skins'][0]['joints'])==94
    assert [k['name'] for k in g.json['extensions'][ext]['variants']]==['m406_a','m406_b','m406_c']
    for mesh in g.json['meshes']:
        for p in mesh['primitives']:
            mapping=p['extensions'][ext]['mappings']
            assert [r['variants'] for r in mapping]==[[0],[1],[2]]
            assert all(0<=r['material']<18 for r in mapping)
            assert np.allclose(g.accessor(p['attributes']['WEIGHTS_0']).sum(1),1)
            assert g.accessor(p['indices']).max()<len(g.accessor(p['attributes']['POSITION']))
    clips={}
    for q in g.json['animations']:
        time=g.accessor(q['samplers'][0]['input']).ravel()
        assert len(time)==len(np.load(D/(q['name']+'_actual.npy'))) and np.allclose(time,np.arange(len(time))/60)
        clips[q['name']]=dict(seconds=round(float(time[-1]),6),keys=len(time))
    (out/'clips.json').write_text(json.dumps(clips,indent=2))
    (out/'levels.json').write_text(json.dumps(stats,indent=2))
    print(stats,flush=True)
    rows=yaml.safe_load((out/'actors.yml').read_text())['actors']
    for row in rows:
        row['model']=str(output)
        prop,=row['attachments']
        assert prop['node']=='Sword'
        prop['model']=str(W/'before_install/mm7_m406_sword.glb')
    results=audit('mm7',None,2.5,.01,actors=rows)
    (out/'floor.json').write_text(json.dumps(results,indent=2))
    assert results and not any(r['problems'] for r in results)
if __name__=='__main__':export()
