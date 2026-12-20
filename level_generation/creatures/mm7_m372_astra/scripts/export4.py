"""Preserve the audited animation accessors. Replace the clay primitives with the four painted levels."""
from company import Glb
from paint_view import P,work,tex,parts,T,V,N,uv,layout,unit,np,json,Image
from bind import C,idx,weights,animation_path
import io
from region_variants import _compact,write_glb
stage=work/'s4'
target=P/'export/mm7_m372_astra.glb'
config=json.loads((tex/'m372_ramps.json').read_text())
names=config['variants']
ext='KHR_materials_variants'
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

g=Glb(animation_path)
d=g.json
assert d['nodes'][-1]==dict(name='M372',mesh=0,skin=0)
assert len(d['animations'])==8 and d['skins'][0]['inverseBindMatrices']==0
count=d['animations'][0]['samplers'][0]['input']-1
assert count==6
del d['accessors'][1:count+1]
for clip in d['animations']:
    for sampler in clip['samplers']:
        for k in ['input','output']:sampler[k]-=count
d.update(images=[],textures=[],materials=[],meshes=[],extensionsUsed=[ext],
         extensions={ext:dict(variants=[dict(name=k) for k in names])})

def texture(name,arr):
    buf=io.BytesIO()
    Image.fromarray(arr).save(buf,'PNG',compress_level=4)
    i=len(d['images'])
    d['images'].append(dict(name=name,mimeType='image/png',bufferView=view(g,buf.getvalue())))
    d['textures'].append(dict(source=i))
    return dict(index=i)

def materials(part,l,maps):
    name=f'M372_{part}_{l}'
    refs={k:texture(name+'_'+k,arr) for k,arr in maps.items()}
    ramps=next(m for m in config['materials'] if m['base']==part)['ramps']
    ids=[]
    for tier in names:
        mat=dict(name=name+'_'+tier[-2:].upper(),pbrMetallicRoughness=dict(baseColorTexture=refs['base'],
                 metallicRoughnessTexture=refs['orm'],metallicFactor=0.,roughnessFactor=1.),
                 extras=dict(openyamm_specular=0.,openyamm_region_mask=refs['mask'],openyamm_region_ramps=ramps[tier]))
        if 'normal' in refs:mat['normalTexture']=refs['normal']
        ids.append(len(d['materials']))
        d['materials'].append(mat)
    return ids

def prim(t,mats,coords=None,n=None):
    rows=t.ravel()[:,None]
    if coords is not None:rows=np.c_[rows,coords.reshape(-1,2),n.reshape(-1,3)]
    rows,indices=np.unique(rows,axis=0,return_inverse=True)
    j=rows[:,0].astype(int)
    assert len(j)<65536
    attrs=dict(POSITION=g.append_accessor(V[j]@C*.001,'VEC3'),JOINTS_0=integer(g,idx[j],'VEC4'),
               WEIGHTS_0=g.append_accessor(weights[j].clip(0,1),'VEC4'))
    if coords is not None:
        attrs.update(TEXCOORD_0=g.append_accessor(rows[:,1:3],'VEC2'),NORMAL=g.append_accessor(unit(rows[:,3:])@C,'VEC3'))
    mappings=[dict(material=i,variants=[j for j,k in enumerate(mats) if k==i]) for i in sorted(set(mats))]
    return dict(attributes=attrs,indices=integer(g,indices.ravel(),'SCALAR'),material=mats[0],extensions={ext:dict(mappings=mappings)})

def master(part):
    def channel(key):return np.asarray(Image.open(tex/f'm372_{part}_{key}.png'))
    r=channel('roughness')
    return dict(base=channel('base_color'),mask=channel('region_mask'),normal=channel('normal'),
                orm=np.stack([np.full_like(r,255),r,channel('metallic')],2))

levels=[]
for l in range(4):
    name='M372'+(f'_LOD{l}' if l else '')
    sets=[]
    tris=[]
    for part in parts:
        if l:
            a=np.load(stage/f'{part}{l}_bake.npz')
            t,st,n=a['tri'],a['uv'],a['n']
            images={k:a[k] for k in ['base','mask','orm','normal']}
            # The bead stamp only sees the lit hemisphere. Restore the all-surface mean.
            base,mask=images['base'],images['mask']
            if l>=2:
                gem=mask[:,:,3]>=128
                base[gem]=np.rint(base[gem]*(.853 if l==3 else .83))
            # Changing boot, belt and lining coverage alters the undyed body's mean at distance.
            if part=='body':
                fixed=mask.max(2)<128
                gain=[(.984,1.014,1.025),(.97,1.,1.01),(.95,1.02,1.015)][l-1]
                base[fixed]=np.clip(np.rint(base[fixed]*gain),0,255)
        else:
            ids=layout(part)['which']
            t,st,n=T[ids],uv[ids],N[ids]
            images=master(part)
        sets.append(prim(t,materials(part,l,images),st,n))
        tris.append(t)
    levels.append(np.vstack(tris))
    d['meshes'].append(dict(name=name,primitives=sets))
    print(name,len(levels[-1]),flush=True)
d['meshes'][0]['extras']=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
caster=len(d['materials'])
d['materials'].append(dict(name='M372_Shadow',pbrMetallicRoughness=dict(metallicFactor=0.)))
for l,t in enumerate(levels):
    d['meshes'].append(dict(name=d['meshes'][l]['name']+'_Shadow',primitives=[prim(t,[caster]*6)]))
write_glb(stage/'runtime.glb',*_compact(d,g.bin))
(stage/'runtime.glb').replace(target)
print(target,target.stat().st_size)
