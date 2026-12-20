"""Verify the stored maps against the bind and evaluate the engine's ramps before review."""
from paint import P,work,out,sample,parts,Image,np,json,nd,normal_map_convention,gutter_fill
import tier_textures as tiers
import colorsys

def stats(pixels):
    rgb=np.median(pixels,axis=0)
    h,s,v=colorsys.rgb_to_hsv(*(rgb/255))
    y=pixels@tiers.LUMA
    return dict(rgb=rgb.round(1).tolist(),Y=round(float(np.median(y)),2),sd=round(float(y.std()),2),
                hue=round(float(h)*360,1),sat=round(float(s),3))

def check(part):
    head=part=='head'
    stem='m406_head' if head else 'm406'
    a=np.load(work/f'{part}_uv.npz')
    labels=parts(a)
    report={}
    uv=gutter_fill.uv_triangles(work/f'{part}.glb')
    hit={n:gutter_fill.coverage(uv,n,n) for n in ([1024] if head else [1024,2048])}
    maps={}
    for kind in ['basecolor','region_mask','normal','orm']:
        data=np.array(Image.open(out/f'{stem}_{kind}.png'))
        assert data.shape==((2048,2048,3) if kind=='basecolor' and not head else (1024,1024,3))
        assert np.array_equal(data,gutter_fill.pad(data,hit[len(data)]))
        maps[kind]=data
    normal=normal_map_convention.measure(maps['normal'])
    report.update(gutter_mismatches=0,normal_correlation=round(normal,5))
    assert normal>.15
    face,xyz,inside=sample(part,1024)
    gold=np.isin(labels,['Gold','Rivet'])[face]&inside
    assert (maps['orm'][gold,2]==0).all()
    mask=maps['region_mask']
    assert not mask[:,:,1:].any()
    base=maps['basecolor']
    if head:
        assert not mask.any()
        job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']['head']
        raw=Image.open(P/job['downloads']['texture_urls_0_base_color']['path']).convert('RGB')
        skin=nd.binary_erosion((labels=='Face')[face]&inside,iterations=3)
        def detail(im):
            y=np.asarray(im,dtype='f')@tiers.LUMA
            return (y-nd.gaussian_filter(y,.95))[skin]
        p=detail(raw.resize((1024,1024),Image.Resampling.LANCZOS))
        q=detail(base)
        report['face_highpass_correlation']=round(float(np.corrcoef(p,q)[0,1]),4)
        report['face_highpass_gain']=round(float((p@q)/(p@p)),4)
        assert report['face_highpass_correlation']>.85 and report['face_highpass_gain']>=.85
    else:
        x,y,z=xyz.transpose(2,0,1)
        cloth=np.isin(labels,['Dye','Panel','Lining','Blue','Tabard'])[face]
        lane=z+.57*x
        white=(lane>=1054)&(lane<1182)&((lane-1054)%48<32)
        target=cloth&(x<0)&~white
        # The edge texels are area filtered from 4K. Require exact agreement on both interiors.
        m=mask[:,:,0]
        assert not m[inside&~target].any()
        for state in [0,1]:
            core=nd.binary_erosion((target==state)&inside)
            assert np.all(m[core]==state*255),(state,(m[core]!=state*255).sum())
        report['mask_core_errors']=0
        report['coverage']={}
        for rear in [False,True]:
            side='back' if rear else 'front'
            for tag in ['Lining','Dye','Blue']:
                sel=(labels==tag)[face]&target&inside&((y>0)==rear)
                pct=100*m[sel].mean()/255
                assert pct>94
                report['coverage'][side+'_'+tag]=round(float(pct),2)
        for k in range(3):
            stripe=nd.binary_erosion(inside&(x<-10)&cloth&white&((lane-1054)//48==k))
            for side in [y<0,y>0]:
                assert (stripe&side).sum()>500 and not m[stripe&side].any()
        base1=np.array(Image.fromarray(base).resize((1024,1024),Image.Resampling.BOX))
        config=json.loads((out/'m406_ramps.json').read_text())['materials'][0]
        for name,ramps in config['ramps'].items():
            pic=tiers.apply(base1/255,mask/255,ramps)*255
            assert np.max(np.abs(pic[m==0]-base1[m==0]))<1e-4
            report[name]=stats(pic[nd.binary_erosion((m==255)&inside,iterations=2)])
        f,_,on=sample(part,2048)
        luma=base@tiers.LUMA
        report['cloth']={}
        for tag in ['Blue','Panel','Tabard']:
            sel=nd.binary_erosion((labels==tag)[f]&on,iterations=7)
            grain=(luma-nd.gaussian_filter(luma,2))[sel].std()/np.median(luma[sel])
            folds=nd.gaussian_filter(luma,5)[sel]
            report['cloth'][tag]=dict(grain_pct=round(float(100*grain),2),
                                     fold_p1_p99=np.percentile(folds/np.median(folds),[1,99]).round(3).tolist())
    f,_,on=sample(part,len(base))
    for label in ('Gold','Rivet','Dome','Plate','Face','Arm','Tabard','Panel','Coif','Mail','Beard'):
        m=nd.binary_erosion((labels==label)[f]&on,iterations=3)
        if m.any():report[label]=stats(base[m])
    print(part,report,flush=True)
    return report

results={k:check(k) for k in ['head','body']}
(P/'review/s3/paint.json').write_text(json.dumps(results,indent=2)+'\n')
