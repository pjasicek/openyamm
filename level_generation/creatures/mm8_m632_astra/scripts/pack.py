"""Assemble the candidate pair. Preserve every sampler and bind transform from the checked clay."""
from glblib import Glb
from far import *
from rast import vnorm
import json
t=P/'textures';dest=P/'ready'
dest.mkdir(exist_ok=True)
variant='KHR_materials_variants'
def pack(prop):
    base='mm8_m632_crossbow_astra' if prop else 'mm8_m632'
    file=base+'.glb';glb=Glb(P/'export'/file)
    d=glb.d;root=d['meshes'][0];src=root['primitives'][0]['attributes']
    pos=glb.acc(src['POSITION']).copy();normal=glb.acc(src['NORMAL']).copy()
    assert len(pos)==len(bow if prop else V)
    # Remove the study primitive. The remaining buffer views and accessors are sequential.
    cut=4 if prop else 6
    offset=0 if prop else d['bufferViews'][cut]['byteOffset']
    glb.B=glb.B[offset:] if offset else bytearray()
    for k in ('bufferViews','accessors'):d[k]=d[k][cut:]
    for v in d['bufferViews']:v['byteOffset']-=offset
    for v in d['accessors']:v['bufferView']-=cut
    if not prop:
        d['skins'][0]['inverseBindMatrices']-=cut
        for anim in d['animations']:
            for s in anim['samplers']:
                for k in ('input','output'):s[k]-=cut
        d['extensionsUsed']=[variant]
        d['extensions']={variant:{'variants':[{'name':'m632_'+k} for k in 'abc']}}
    root.update(primitives=[],extras=dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7]))
    d.update(materials=[],images=[],textures=[],samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)])
    d['asset']['generator']='Astra / Dark Dwarf'
    def image(name,data):
        glb.B.extend(bytes(-len(glb.B)%4))
        d['images'].append(dict(name=name,mimeType='image/png',bufferView=len(d['bufferViews'])))
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(glb.B),byteLength=len(data)));glb.B.extend(data)
        d['textures'].append(dict(source=len(d['images'])-1,sampler=0))
        return dict(index=len(d['textures'])-1)
    def material(name,bc,nm=None,orm=None,mask=None):
        mat=len(d['materials']);mappings=[]
        for i,k in enumerate('abc' if mask else 'a'):
            pbr=dict(baseColorTexture=bc,roughnessFactor=1,metallicFactor=1,metallicRoughnessTexture=orm)
            assert orm is not None
            extra=dict(openyamm_specular=1.,openyamm_specular_mask=True)
            m=dict(name=name+('_'+k if mask else ''),pbrMetallicRoughness=pbr,extras=extra)
            if nm:
                m.update(normalTexture=nm)
            if mask:
                extra.update(openyamm_region_mask=mask,openyamm_region_ramps=ramps['m632_'+k])
                mappings.append(dict(material=len(d['materials']),variants=[i]))
            d['materials'].append(m)
        out=dict(material=mat)
        if not prop:out.update(extensions={variant:dict(mappings=mappings or [dict(material=mat,variants=[0,1,2])])})
        return out
    def add(mesh,f,uv,m,near=False):
        if uv is not None:
            rows,ix=np.unique(np.c_[f.ravel(),uv.reshape(-1,2)],axis=0,return_inverse=True)
            indices=rows[:,0].astype(int)
            attr=dict(TEXCOORD_0=glb.add(rows[:,1:],'VEC2'))
        else:
            indices,ix=np.unique(f,return_inverse=True);attr={}
        ix=ix.ravel()
        assert np.array_equal(indices[ix].reshape(-1,3),f) and len(indices)<65536
        n=normal[indices] if near else vnorm(pos.astype(float),f)[indices]
        if not prop and not near:
            soft=np.isin(N[indices],('Beard','Hair','BracerL','BracerR','RimL','RimR'))
            n[soft]=normal[indices[soft]]
        assert np.linalg.norm(n,axis=1).min()>.99
        attr.update(POSITION=glb.add(pos[indices],'VEC3',mm=True),NORMAL=glb.add(n,'VEC3'))
        if not prop:attr.update(JOINTS_0=glb.add(J[indices],'VEC4',5123),WEIGHTS_0=glb.add(W[indices],'VEC4'))
        mesh['primitives'].append(dict(attributes=attr,indices=glb.add(ix[:,None],'SCALAR',5123),**m))
    maps={}
    sets=['Bow'] if prop else ['Body','Head']
    for q in sets:
        name=base+('_head' if q=='Head' else '')
        maps[q]=[image(name+'_'+k,(t/f'{name}_{k}.png').read_bytes()) for k in ['basecolor','normal','orm']]
    if not prop:
        ramps=json.loads((t/'mm8_m632_ramps.json').read_text())['ramps']
        maps['Body'].append(image('mm8_m632_region_mask',(t/'mm8_m632_region_mask.png').read_bytes()))
    for q in sets:
        uv=np.load(P/'work/uv'/f'{q}.npz')
        add(root,uv['f']-(len(V) if prop else 0),uv['uv'],material(q,*maps[q]),True)
    src=samples(prop)
    for i,q in enumerate(levels):
        tag=q if i<3 else (('LOD'+str(i-3)+'_') if i>3 else '')+'Shadow'
        m=dict(name=root['name']+'_'+tag,primitives=[]);d['meshes'].append(m)
        f,labels=make(i,prop)
        if i<3:
            size=([512,256,256] if prop else [1024,1024,512])[i]
            uv,bc,mask,orm=transfer(bow if prop else V,f,labels,src,size,i)
            mat=material(q,image(base+'_'+q+'_basecolor',png(bc)),orm=image(base+'_'+q+'_orm',png(orm)),mask=None if prop else image(base+'_'+q+'_mask',png(mask)))
            add(m,f,uv,mat)
        else:
            if i==3:
                shadow=len(d['materials'])
                d['materials'].append(dict(name='Shadow',pbrMetallicRoughness=dict(metallicFactor=0)))
            add(m,f,None,dict(material=shadow))
        print(m['name'],len(f),flush=True)
    glb.write(P/'work/tmp'/file)
    (P/'work/tmp'/file).replace(dest/file)
    print(file,(dest/file).stat().st_size,flush=True)
if __name__=='__main__':
    pack(False);pack(True)
