"""Decode both alternatives and limit the differences from 4c to the brow and socket paint."""
from lod4d import *
import io

def payload(model,i):
    v=model.json['bufferViews'][i]
    start=v.get('byteOffset',0)
    return bytes(model.bin[start:start+v['byteLength']])

def embedded(model,level):
    stem=f'TownsmanHead_AA_lod{level}' if level else 'head'
    def read_image(name):
        index=next(im['bufferView'] for im in model.json['images'] if im['name']==stem+'_'+name)
        return np.array(Image.open(io.BytesIO(payload(model,index))))
    return read_image('basecolor'),read_image('mask')

def compare(g):
    old=original.json
    new=g.json
    for key in old.keys()|new.keys():
        if key not in ('buffers','bufferViews'):assert old[key]==new[key],key
    changed=set()
    for i,(a,b) in enumerate(zip(old['bufferViews'],new['bufferViews'],strict=True)):
        if payload(original,i)!=payload(g,i):
            changed.add(i)
        else:
            assert {**a,'byteOffset':0}=={**b,'byteOffset':0}
    allowed={q['bufferView'] for q in old['images'] if q['name'].startswith(('head_','TownsmanHead_'))
             and q['name'].endswith(('_mask','_basecolor'))}
    assert changed==allowed and len(changed)==8,(changed,allowed)
    return len(old['bufferViews'])-len(changed)

def far_brow(model):
    rgb,mask=embedded(model,3)
    p=model.json['meshes'][3]['primitives'][1]
    a=p['attributes']
    v=model.accessor(a['POSITION'])[:,[0,2,1]]*[1000,-1000,1000]
    t=model.accessor(p['indices']).astype(int).reshape(-1,3)
    uv=model.accessor(a['TEXCOORD_0'])
    mesh=(v,t,None,uv[t],np.zeros(len(t)))
    def image(paint):
        return np.asarray(render(mesh,[paint],0,[0,0,1551],22,500,110,ss=1))
    coverage=image((np.repeat(mask[:,:,2:3],3,axis=2),None,None))[:,:,0]
    # Sample both arches from 16 to 42 mm off centre in the rendered front plane.
    strips=[slice(40,170),slice(330,460)]
    peaks=[int(coverage[:,s].max(0).min()) for s in strips]
    bars=nd.label(coverage>36,np.ones((3,3)))[1]
    luma=[]
    for look in looks:
        dyed=apply(rgb/255,mask/255,lod.ramps[look])
        frame=image((scale(dyed*255),None,None))@LUMA
        luma.append(np.round([np.mean(frame[:,s].min(0)) for s in strips],2).tolist())
    return dict(min_peak=peaks,bars=bars,luma=luma)

def audit(version,pt0,old_far):
    path=out4d/version/'candidate.glb'
    g=Glb(path)
    result=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),identical_views=compare(g))
    frame_means=[]
    for level in range(4):
        rgb,mask=embedded(g,level)
        old,prior=embedded(original,level)
        assert np.array_equal(mask[:,:,[0,1,3]],prior[:,:,[0,1,3]])
        if level:
            pt,weight=atlas(level,len(rgb))
            valid=weight>0
        else:
            pt,valid,kind=pt0
            uv=np.load(work/'head_uv.npz')
            f=sample('head',1024)[0]
            weight=lod.density(uv['positions'],uv['uv'])[f]
            result.update(measure(version,*pt0,rgb,mask))
        x,y,z=pt.transpose(2,0,1)
        zone=(abs(x)<54)&(z>1530)&(z<1562)&(y<-54)
        if not level:zone&=np.isin(kind,['Brow','Face'])
        delta=np.any(rgb!=old,2)|(mask[:,:,2]!=prior[:,:,2])
        assert not np.any(delta&(prior[:,:,1]>0))
        assert not np.any(delta&~gf.pad(zone,valid)),(version,level,(delta&~gf.pad(zone,valid)).sum())
        labels=lod.group(rgb[valid],mask[valid],pt[valid],1)
        frame_means.append(np.stack([lod.measures(rgb[valid][labels==tag],weight[valid][labels==tag],
                                                 mask[valid][labels==tag]) for tag in (0,2,3)]))
    means=np.asarray(frame_means)
    worst=np.max(abs(means[1:]/means[0]-1)*100,axis=(1,2,3))
    result['worst_head_means_pct']=worst.round(3).tolist()
    far=far_brow(g)
    gain=np.array(far['luma'])-old_far['luma']
    result['far']=far
    result['far_min_gain']=round(float(gain.min()),2)
    print(version,result,flush=True)
    assert worst.max()<3
    assert far['bars']==2 and min(far['min_peak'])>36 and gain.min()>0
    return result

old_far=far_brow(Glb(work/'candidate_v1/mm7_m352_v2.glb'))
print('Candidate 2',old_far,flush=True)
pt0=footprint()
checks={key:audit(key,pt0,old_far) for key in versions}
(out4d/'checks.json').write_text(json.dumps(checks,indent=2))
for version in versions:
    target=P/'export'/('mm7_m352_astra'+('_B' if version=='B' else '')+'.glb')
    copyfile(out4d/version/'candidate.glb',target)
    assert hashlib.sha256(target.read_bytes()).hexdigest()==checks[version]['sha256']
