"""Audit separate channel mip chains down to 1x1 and inspect the nearest footprint level."""
from plates6 import *
from patch5 import lookup
def chain(src,channel):
    levels=[src]
    while max(src.shape[:2])>1:
        w,y=np.maximum(1,np.asarray(src.shape[1::-1])//2)
        v=src.astype('f')/255
        if channel=='basecolor':v=srgb_to_linear(v)
        v=np.stack([np.asarray(Image.fromarray(a).resize((w,y),Image.Resampling.BOX))
                    for a in v.transpose(2,0,1)],axis=2)
        if channel=='basecolor':v=linear_to_srgb(v)
        if channel=='normal':v=unit3(v*2-1)*.5+.5
        assert np.isfinite(v).all()
        src=np.uint8(np.clip(v*255+.5,0,255))
        levels.append(src)
    return levels

def audit(key,l):
    file=h if key=='wand' else g
    prim=file.json['meshes'][l]['primitives'][int(key=='head')]
    tri=file.accessor(prim['indices']).astype(int).reshape(-1,3)
    uv=file.accessor(prim['attributes']['TEXCOORD_0'])[tri]
    material=file.json['materials'][prim['material']]
    main=material['pbrMetallicRoughness']
    images={'basecolor':main['baseColorTexture'],'orm':main['metallicRoughnessTexture']}
    if key=='body':images['region_mask']=material['extras']['openyamm_region_mask']
    if key!='wand':images['normal']=material['normalTexture']
    plan=np.load(work/f'{key}{l}_plan.npz')
    patches,n=plan['patch'],int(plan['size'])
    assert len(set(patches))==len(patches) and patches.max()<len(tri)
    w,y=read(file,images['basecolor']).shape[1::-1]
    stride=24 if key=='wand' else (30 if key=='head' and l==2 and len(patches)>128 else 32)
    gap=(stride-n-1)//2
    assert gap>=8
    top=np.rint(uv[patches,0]*[w,y]-.5).astype(int)
    assert np.unique(top,axis=0).shape==top.shape
    log={'patches':len(top),'gutter':gap,'channels':list(images),'levels':[]}
    old=np.load(work/f'stage5/{key}{l}_maps.npz')
    chains={}
    for channel,ref in images.items():
        src=read(file,ref)
        assert np.prod(src.shape)<=np.prod(old[channel].shape)
        # Compare the complete padded cell to the nearest point of its own sampled triangle.
        yy,xx=np.indices((stride,stride))-gap
        outside=(xx<0)|(yy<0)|(xx+yy>n)
        near=nd.distance_transform_edt(outside,return_distances=False,return_indices=True)
        for x0,y0 in top:
            tile=src[yy+y0,xx+x0]
            assert np.array_equal(tile,tile[tuple(near)])
        chains[channel]=chain(src,channel)
    levels=[]
    coords=np.concatenate([uv.mean(1),uv.reshape(-1,2)])
    for i,base in enumerate(chains['basecolor']):
        m={k:v[i] for k,v in chains.items()}
        assert len({a.shape for a in m.values()})==1
        ramp=material['extras'].get('openyamm_region_ramps')
        batch=(base,m.get('region_mask'),ramp,m.get('normal'))
        levels.append(batch)
        bounds=[]
        for j in range(3 if key=='body' else 1):
            t=file.json['materials'][prim['material']+j]['extras'].get('openyamm_region_ramps')
            rgb=lookup((base,batch[1],t,None),coords.reshape(-1,1,2))[:,0]
            luma=rgb@LUMA
            assert np.isfinite(rgb).all() and luma.min()>0
            bounds.append(np.percentile(luma,[0,50,100]).round(2).tolist())
        log['levels'].append(dict(size=base.shape[1::-1],Y=bounds))
    return log,levels

def review_mips():
    report={}
    panels=[]
    for l in [2,3]:
        data=[]
        for key in ('body','head','wand'):
            report[key+str(l)],levels=audit(key,l)
            data.append(levels)
        pics=[]
        for height in [300]+sizes[l]:
            ss=4
            (width,y),center,span=frame(0,0,height)
            groups=[]
            for (p,n,uv,ids,m),levels in zip(pose(0,l,False),data):
                screen=(p@camera(0).T)[:,:,:2]*(height/1727)
                derivative=np.linalg.pinv(screen[:,1:]-screen[:,:1])@((uv[:,1:]-uv[:,:1])*m[0].shape[1::-1])
                extent=np.linalg.norm(derivative,axis=-1).max(1)
                mip=np.rint(np.log2(np.maximum(1,extent))).clip(0,len(levels)-1).astype(int)
                for i in np.unique(mip):
                    take=mip==i
                    groups.append((p[take],n[take],uv[take],ids[take],levels[i]))
            pic=render3(groups,0,(width,y),span,center,ss=ss)
            scale=2 if height==300 else 3 if height>=120 else 5
            pics.append(block([pic.resize((width*scale,y*scale),Image.Resampling.NEAREST)],f'{height} px'))
        panels.append(block([row(pics)],f'LOD{l}    /    Mip chosen by projected texel footprint'))
    (r4/'mips.json').write_text(json.dumps(report,indent=2))
    block(panels,'Offline mip inspection    •    nearest level, linear-light colour filtering').save(r4/'mips.png')
if __name__=='__main__':review_mips()
