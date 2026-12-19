"""Assemble the two runtime files from the gated skin, sampled actions and direct cuts."""
from preview import *
import io,copy,json
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import _compact,write_glb
scale4=.972
ext='KHR_materials_variants'
names=['m426_'+k for k in 'abc']
actor=P/'export/mm7_m426_astra.glb'
prop=P/'export/mm7_m426_wand_astra.glb'
ramps=json.loads((P/'textures/m426_ramps.json').read_text())['materials'][0]['ramps']
def view(g,buf):
    g.bin.extend(bytes(-len(g.bin)%4))
    a=g.json.setdefault('bufferViews',[])
    a.append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(buf)))
    g.bin.extend(buf)
    return len(a)-1
def integer(g,a,kind):
    idx=view(g,a.astype('<u2').tobytes())
    records=g.json.setdefault('accessors',[])
    records.append(dict(bufferView=idx,componentType=5123,type=kind,count=len(a)))
    return len(records)-1
def materials(g,key,level):
    stem=dict(body='m426',head='m426_head',wand='m426_wand')[key]
    def texture(channel):
        path=P/f'textures/{stem}_{channel}.png'
        if level:
            im=Image.fromarray(np.load(work/f'{key}{level}_maps.npz')[channel])
            buf=io.BytesIO()
            im.save(buf,'PNG')
            data=buf.getvalue()
        else:data=path.read_bytes()
        i=len(g.json['images'])
        g.json['images'].append(dict(name=path.stem+suffix,bufferView=view(g,data),mimeType='image/png'))
        g.json['textures'].append(dict(source=i))
        return dict(index=i)
    suffix=f'_LOD{level}' if level else ''
    baseMat=dict(pbrMetallicRoughness=dict(baseColorTexture=texture('basecolor'),
         metallicRoughnessTexture=texture('orm'),metallicFactor=0.,roughnessFactor=1.),
         extras=dict(openyamm_specular_mask=True,openyamm_specular=1.))
    if key!='wand':baseMat['normalTexture']=texture('normal')
    if key=='body':baseMat['extras']['openyamm_region_mask']=texture('region_mask')
    ids=[]
    for name in names if key=='body' else [stem]:
        mat=copy.deepcopy(baseMat)
        mat['name']=name+suffix
        if key=='body':mat['extras']['openyamm_region_ramps']=ramps[name]
        ids.append(len(g.json['materials']))
        g.json['materials'].append(mat)
    return ids if len(ids)==3 else ids*3
def chart(t,uv):
    _,idx=np.unique(np.c_[t.ravel(),uv.reshape(-1,2).round(6)],axis=0,return_inverse=True)
    idx=idx.reshape(-1,3)
    _,labels=connected_components(coo_matrix((np.ones(t.size),(idx.ravel(),np.roll(idx,1,1).ravel()))),directed=False)
    return labels[idx[:,0]]
def transfer(v,t,uv,n,f):
    """Match surviving corners by original chart, breaking ties with facing at split edges."""
    island=chart(t,uv)
    options=[[] for _ in v]
    for i,tri in enumerate(t):
        for j,k in enumerate(tri):options[k].append(int(i*3+j))
    u=uv.reshape(-1,2)
    src=n.reshape(-1,3)
    labels=np.repeat(island,3)
    xyz=v[t.ravel()]
    sets={j:np.where(labels==j)[0] for j in np.unique(labels)}
    out=np.empty((*f.shape,2))
    ns=np.empty((*f.shape,3))
    a,b,c=v[f].transpose(1,0,2)
    normal=unit(np.cross(b-a,c-a))
    for i,tri in enumerate(f):
        candidates=[np.array(options[k]) for k in tri]
        votes={}
        for ids in candidates:
            for j in np.unique(labels[ids]):
                score=(src[ids[labels[ids]==j]]@normal[i]).max()
                votes[j]=votes.get(j,0)+1+.24*score
        use=max(votes,key=votes.get)
        for corner,ids in enumerate(candidates):
            ok=ids[labels[ids]==use]
            if len(ok):
                srcid=ok[np.argmax(src[ok]@normal[i])]
                out[i,corner]=u[srcid]
            else:
                srcid=ids[np.argmax(src[ids]@normal[i])]
                group=sets[use]
                dist=np.linalg.norm(xyz[group]-xyz[srcid],axis=1)
                out[i,corner]=u[group[np.argmin(dist)]]
            ns[i,corner]=src[srcid]
        # A seam projection can choose the previous corner twice. Use the nearest
        # non-collinear sample in that same chart for the off-chart corner.
        if abs(np.linalg.det(out[i,1:]-out[i,:1]))<1.e-9:
            group=sets[use]
            for corner in range(3):
                j,k=(corner+1)%3,(corner+2)%3
                du,dv=out[i,k]-out[i,j]
                d=u[group]-out[i,j]
                valid=np.abs(d[:,0]*dv-d[:,1]*du)>1.e-8
                if valid.any():
                    pool=group[valid]
                    out[i,corner]=u[pool[np.argmin(np.linalg.norm(xyz[pool]-v[tri[corner]],axis=1))]]
                    break
    assert np.abs(np.linalg.det(out[:,1:]-out[:,:1])).min()>1.e-10
    return out,ns
def prim(g,key,level,ids,faces):
    w=key=='wand'
    a=np.load(work/f'{key}_uv.npz')
    ix=np.arange(len(wand['tri'])) if w else a['which']
    v,t,n=(wand['v'],wand['tri'],wand['normals']) if w else (bind,T[ix],N[ix].copy())
    # One fan in the chain has cancelling smooth normals.
    missing=np.linalg.norm(n,axis=-1)<.01
    if missing.any():
        b,c,e=v[t].transpose(1,0,2)
        n[missing]=unit(np.cross(c-b,e-b))[np.where(missing)[0]]
    uv=a['uv']*[1,-1]+[0,1]
    if level:
        n=transfer(v,t,uv,n,faces)[1]
        uv=np.load(work/f'{key}{level}_maps.npz')['uv']
        t=faces
    rows,idx=np.unique(np.c_[t.ravel(),uv.reshape(-1,2),n.reshape(-1,3)],axis=0,return_inverse=True)
    ids0=rows[:,0].astype(int)
    attrs=dict(POSITION=g.append_accessor(v[ids0]@C.T*.001*scale4,'VEC3'),NORMAL=g.append_accessor(unit(rows[:,3:])@C.T,'VEC3'),
               TEXCOORD_0=g.append_accessor(rows[:,1:3],'VEC2'))
    if not w:attrs.update(JOINTS_0=integer(g,J[ids0],'VEC4'),WEIGHTS_0=g.append_accessor(W[ids0],'VEC4'))
    mappings=[dict(material=mat,variants=[j for j,x in enumerate(ids) if x==mat]) for mat in sorted(set(ids))]
    return dict(attributes=attrs,indices=integer(g,idx.ravel(),'SCALAR'),material=ids[0],extensions={ext:dict(mappings=mappings)})
def make(w):
    g=Glb(preview)
    d=g.json
    base_name='Staff' if w else 'M426'
    if w:
        g.bin=bytearray()
        d=g.json=dict(asset=d['asset'],scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='Staff',mesh=0)],
                      buffers=[{}],accessors=[],bufferViews=[])
    else:
        staff=next(node for node in d['nodes'] if node['name']=='Staff')
        del staff['mesh']
        assert len(d['animations'])==9
        # Fit the runtime standing envelope without changing the 1770 mm sculpt or attachment frame.
        for node in d['nodes']:
            if 'translation' in node:node['translation']=(np.array(node['translation'])*scale4).tolist()
        def adjust(index):
            acc=d['accessors'][index]
            view0=d['bufferViews'][acc['bufferView']]
            data=np.frombuffer(g.bin,dtype='<f',count=view0['byteLength']//4,
                               offset=view0['byteOffset']).reshape(acc['count'],-1)
            if data.shape[1]==16:data[:,12:15]*=scale4
            else:data[:]*=scale4
            acc.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        adjust(d['skins'][0]['inverseBindMatrices'])
        for clip in d['animations']:
            for ch in clip['channels']:
                if ch['target']['path']=='translation':adjust(clip['samplers'][ch['sampler']]['output'])
        # The clay preview stored its two mesh accessor groups between the inverse binds and the curves.
        count=d['animations'][0]['samplers'][0]['input']-1
        del d['accessors'][1:count+1]
        for clip in d['animations']:
            for s in clip['samplers']:
                for k in ['input','output']:s[k]-=count
            if clip['name'] in ('Attack','Cast'):
                clip['extras']=dict(impact_s=round(20/30,6) if clip['name']=='Attack' else .8)
    d.update(images=[],textures=[],materials=[],meshes=[],extensionsUsed=[ext],
             extensions={ext:dict(variants=[dict(name=k) for k in names])})
    keys=['wand'] if w else ['body','head']
    levels=[]
    for l in range(4):
        mats={k:(mats[k] if k=='head' and l==1 else materials(g,k,l)) for k in keys}
        a=dict(np.load(work/f'cuts{l}.npz')) if l else {}
        cuts=dict(body=np.vstack([t for k,t in a.items() if k not in ('wand','head')]),head=a['head'],wand=a['wand']) if l else {}
        mesh=dict(name=base_name+(f'_LOD{l}' if l else ''),
                  primitives=[prim(g,k,l,mats[k],cuts.get(k)) for k in keys])
        d['meshes'].append(mesh)
        nt=sum(d['accessors'][p['indices']]['count']//3 for p in mesh['primitives'])
        print(mesh['name'],nt,flush=True)
        if not w:
            assert [(11962,11962),(4500,5800),(1800,2600),(700,1350)][l][0]<=nt<=[11962,5800,3800,1800][l]
            levels.append(np.vstack([cuts['body'],cuts['head']]) if l else T)
    extras=d['meshes'][0]['extras']=dict(openyamm_lods=[1,2,3])
    if not w:
        extras['openyamm_shadow_lods']=[4,5,6,7]
        for l,t in enumerate(levels):
            j,k=np.unique(t,return_inverse=True)
            at=dict(POSITION=g.append_accessor(bind[j]@C.T*.001*scale4,'VEC3'),JOINTS_0=integer(g,J[j],'VEC4'),
                    WEIGHTS_0=g.append_accessor(W[j],'VEC4'))
            pr=dict(d['meshes'][l]['primitives'][0],attributes=at,indices=integer(g,k.ravel(),'SCALAR'))
            d['meshes'].append(dict(name=d['meshes'][l]['name']+'_Shadow',primitives=[pr]))
    path=prop if w else actor
    write_glb(path,*_compact(d,g.bin))
    print(path,path.stat().st_size,flush=True)
if __name__=='__main__':
    make(True)
    make(False)
