"""Split on frozen UV seams only. Keep the approved clips, weights and index order within each material."""
from parts import *
from accepted import motion,reuse
from tiers import lookup
from touchup import adjusted
from rast import vnorm
import difflib,hashlib,yaml
from PIL import Image
import io
ready=P/'ready'
maps=P/'work/maps'
variant='KHR_materials_variants'
skins=['mer1_a','mer1_b','mer1_c']
def ramps():
    samples,counts=lookup()
    # Find colours of the wool in the original green frame. All palettes use the same pixel coordinates.
    r,g,b=samples[:,0].astype(int).T
    wool=(g>r*1.4)&(g>b*1.32)
    assert wool.sum()>30
    stops=[]
    for i,gain in enumerate([1.48,1.018,1.72]):
        rgb=samples[wool,i].astype(float)
        light=(rgb/255)**2.2@[.2126,.7152,.0722]
        order=np.argsort(light)
        # A continuous ramp keeps the fibres in the near-black backs of B and C.
        u=np.linspace(0,1,16)
        q=np.sqrt(u)*.91+.06
        ramp=np.stack([np.interp(q,np.linspace(0,1,len(order)),rgb[order,j]) for j in range(3)],1)
        ramp=np.maximum(ramp,[12,10,9])
        if i==1:ramp+=[12,6,16]
        if i==2:ramp[:,1:]=0
        ramp=(ramp*gain/255).clip(0,1)**2.2
        stops.append(dict(range=[.008,.36],colors=ramp.round(6).tolist()))
    (A/'ramps.json').write_text(json.dumps(dict(zip(skins,stops)),indent=2))
    return stops
def pack(body):
    file='mm6_mer1.glb' if body else 'mm6_mer1_club_astra.glb'
    clay=Glb(P/'export'/file)
    g=Glb.__new__(Glb);g.B=bytearray()
    d=g.d={k:clay.d[k] for k in ['asset','scene','scenes','nodes']}
    d.update(meshes=[],accessors=[],bufferViews=[],buffers=[{}],materials=[],textures=[],images=[],
             samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)])
    if body:
        d['extensionsUsed']=[variant]
        d['extensions']={variant:dict(variants=[dict(name=k) for k in skins])}
        d['skins']=json.loads(json.dumps(clay.d['skins']))
        skin=d['skins'][0]
        skin['inverseBindMatrices']=g.add(clay.acc(skin['inverseBindMatrices']),'MAT4')
        d['animations']=[]
        reuse(g)
    def tex(key,kind):
        stem=key+'_'+kind
        path=maps/(stem+'.png')
        data=path.read_bytes()
        if key=='Body' and kind!='basecolor':
            buf=io.BytesIO()
            Image.open(path).resize((1024,1024),Image.Resampling.LANCZOS).save(buf,'PNG',compress_level=3)
            data=buf.getvalue()
        g.B.extend(bytes(-len(g.B)%4))
        d['images'].append(dict(name=stem,mimeType='image/png',bufferView=len(d['bufferViews'])))
        d['bufferViews'].append(dict(buffer=0,byteOffset=len(g.B),byteLength=len(data)))
        g.B.extend(data)
        d['textures'].append(dict(source=len(d['images'])-1,sampler=0))
        return dict(index=len(d['textures'])-1)
    groups={}
    for key in (['Head','Body','Far1','Far2','Far3'] if body else ['Club']):
        pbr=dict(baseColorTexture=tex(key,'basecolor'),metallicRoughnessTexture=tex(key,'orm'),metallicFactor=0,roughnessFactor=1)
        normal=tex(key,'normal')
        tinted=key not in ('Head','Club')
        if tinted:mask=tex(key,'mask')
        mats=[]
        for i in range(3 if tinted else 1):
            extras=dict(openyamm_specular_mask=True,openyamm_specular=.65 if key=='Head' else .32)
            if tinted:extras.update(openyamm_region_mask=mask,openyamm_region_ramps=[stops[i]])
            mats.append(len(d['materials']))
            d['materials'].append(dict(name=key+'_'+skins[i] if tinted else key,pbrMetallicRoughness=pbr,
                                       normalTexture=normal,extras=extras))
        groups[key]=mats
    for level,mesh in enumerate(clay.d['meshes']):
        out=dict(mesh,primitives=[])
        d['meshes'].append(out)
        pr=mesh['primitives'][0];attrs=pr['attributes']
        pos=clay.acc(attrs['POSITION'])
        F=clay.acc(pr['indices']).reshape(-1,3)
        if level>=4:
            keys=['Shadow']
        elif body:
            keys=['Body','Head'] if level==0 else ['Far'+str(level)]
        else:keys=['Club']
        done=np.zeros(len(F),int)
        for key in keys:
            attrs2={}
            if key=='Shadow':
                vi=np.arange(len(pos));ix=F
                nn=clay.acc(attrs['NORMAL']);done+=1
            else:
                q=dict(np.load(P/f'work/frozen/{key}.npz'))
                sel=q['lab']=='Club'+str(level) if not body else np.ones(len(q['ids']),bool)
                ids=q['ids'][sel]
                done[ids]+=1
                corners=q['f'][sel]
                pts=q['v'][corners]@C
                assert np.allclose(pos[F[ids]],pts,atol=1e-6)
                unique,ix=np.unique(np.c_[F[ids].ravel(),q['uv'][sel].reshape(-1,2)],axis=0,return_inverse=True)
                vi=unique[:,0].astype(int)
                ix=ix.reshape(-1,3)
                assert np.array_equal(vi[ix],F[ids])
                nn=clay.acc(attrs['NORMAL'])[vi]
                if key.startswith('Far'):
                    nn=np.load(P/f'work/{key}_bake.npz')['n'][vi]@C
                    # Keep coarse head shading continuous across the crop and
                    # the scalp. A cheek vertex may sample an inward mouth normal.
                    face=np.isin(vi,np.unique(q['original'][q['f'][np.isin(q['lab'],
                                 ['Face','REye','LEye','Crop','RBrow','LBrow'])]]))
                    p=pos[vi[face]]@C.T
                    x,y,z=p.T
                    radial=unit(np.c_[x,y+.022,.26*(z-1.566)])
                    n=nn[face]@C.T
                    keep=np.clip((np.sum(n*radial,axis=1)-.50)*1.6,0,1)*[.86,.52,.24][level-1]
                    nn[face]=unit(radial+(n-radial)*keep[:,None])@C
                attrs2['TEXCOORD_0']=g.add(unique[:,1:],'VEC2')
            if body and level<4:
                # The hidden return of the gold V must end above the base cap.
                # Preserve the painted outer roll and its baked shading.
                start,end=[(168,192),(83,95),(39,46),(22,27)][level]
                inside=(vi>=start)&(vi<end)
                if inside.any():
                    binding=q['original'][q['f'][q['lab']=='Binding']]
                    assert np.all(np.isin(np.arange(start,end),binding))
                    pos=pos.copy()
                    pos[start:end,1]+=.024 if level<3 else .044
                    if level==3:
                        pos[start:end,0]*=.70
                        pos[start:end,2]=.013+(pos[start:end,2]-.013)*.70
            vertices=pos[vi]
            if body and level==0:
                revised=adjusted()
                moved=(V!=revised).any(1)
                vertices[moved[vi]]=revised[vi[moved[vi]]]@C*.001
                affected=np.unique(F[moved[F].any(1)])
                update=np.isin(vi,affected)
                nn[update]=vnorm(revised,F)[vi[update]]@C
            attrs2['POSITION']=g.add(vertices,'VEC3',mm=True)
            attrs2['NORMAL']=g.add(nn,'VEC3')
            if body:
                for attr,fmt in [('JOINTS_0',5121),('WEIGHTS_0',5126)]:
                    attrs2[attr]=g.add(clay.acc(attrs[attr])[vi],'VEC4',fmt)
            p=dict(attributes=attrs2,indices=g.add(ix.reshape(-1,1),'SCALAR',5123))
            if key!='Shadow':
                mats=groups[key]
                p['material']=mats[0]
                if body:
                    p['extensions']={variant:dict(mappings=[dict(material=m,variants=[i] if len(mats)>1 else [0,1,2]) for i,m in enumerate(mats)])}
            out['primitives'].append(p)
        assert np.all(done==1)
    g.write(ready/file)
    verify=Glb(ready/file)
    if body:
        original=np.load(P/'work/approved.npz')
        channels=motion(verify)
        assert all(np.array_equal(original[k],v) for k,v in channels.items()) and len(channels)==len(original.files)
        print(len(channels),'unchanged animation channels')
    print(file,len(d['images']),'images',len(d['materials']),'materials')
def patch():
    path='worlds/mm6/models/actors.yml'
    text=(P.parents[2]/'assets_dev'/path).read_text()
    start=text.index('- descriptor: Merchant A\n')
    end=text.index('\n- descriptor:',text.index('- descriptor: Merchant C\n',start))
    rows=text[start:end]
    for a,b in [('1.7251','1.35'),('2.0628','1.65'),('Bip01 Spine1','B_Spine1'),('Bip01 Neck, Bip01 Head','B_Neck, B_Head'),
                 ('0.321','0.766667'),('mm6_mer1_club.glb','mm6_mer1_club_astra.glb')]:
        assert rows.count(a)==(9 if a=='0.321' else 3),a
        rows=rows.replace(a,b)
    for row in yaml.safe_load(rows):
        assert row['animation']['upper_body_root'] in [name(k) for k in names]
        assert set(row['animation']['look']['nodes'])<=set(map(name,names))
    new=text[:start]+rows+text[end:]
    (P/'work/actors_new.yml').write_text(new)
    (ready/'actors_rows.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),new.splitlines(True),
        'a/assets_dev/'+path,'b/assets_dev/'+path)))
if __name__=='__main__':
    stops=ramps()
    pack(True);pack(False);patch()
    with (ready/'sha256.txt').open('w') as stream:
        for path in sorted(ready.iterdir()):
            if path.name!='sha256.txt':print(hashlib.sha256(path.read_bytes()).hexdigest(),path.name,file=stream)
