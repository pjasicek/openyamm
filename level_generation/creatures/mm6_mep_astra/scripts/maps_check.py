"""Check packed map inputs and the engine's linear ramp evaluation using the exact frozen UV coverage."""
import numpy as np,sys,json
from PIL import Image
from texels import sample,P,neck_distance
from scipy import ndimage as nd
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill,tier_textures
sys.path.insert(0,str(P.parents[2]/'tools'))
import normal_map_convention
from material_classes_to_orm import TABLE
tex=P/'textures'
result={}
for part in ['body','head']:
    head=part=='head'
    prefix='mep_head' if head else 'mep'
    uv=gutter_fill.uv_triangles(P/f'work/{part}.glb')
    covered=gutter_fill.coverage(uv,1024,1024)
    def get(kind,n=1024):
        image=np.asarray(Image.open(tex/f'{prefix}_{kind}.png'))
        assert image.shape==(n,n,4 if kind=='region_mask' and not head else 3)
        mask=covered if n==1024 else gutter_fill.coverage(uv,n,n)
        assert np.array_equal(image,gutter_fill.pad(image,mask))
        return image
    rgb=get('basecolor',1024 if head else 2048)
    normal=get('normal')
    length=np.linalg.norm(normal/127.5-1,axis=-1)
    assert np.abs(length-1).max()<.01 and normal[:,:,2].min()>127
    orm=get('orm')
    cls=np.asarray(Image.open(tex/f'{prefix}_material_classes.png'))
    assert np.array_equal(cls>0,covered)
    face,xyz,inside=sample(part,1024)
    a=np.load(P/f'work/{part}_uv.npz')
    tags=a['tags']
    for k in np.unique(cls[covered]):
        _,_,(lo,hi),spec=TABLE[k]
        red,green,blue=orm[cls==k].T/255.
        if k==6:spec=.35
        assert np.max(abs(red-spec))<.002
        assert green.min()>lo-.002 and green.max()<hi+.002
        assert not blue.any()
    stats=dict(resolution=rgb.shape[0],normal_error=float(np.max(abs(length-1))),
               normal_correlation=normal_map_convention.measure(normal),gutter_mismatch=0)
    assert stats['normal_correlation']>.15
    result[part]=stats
    from tier_ramps import families
    from paint import accent,wrap,pants,coat
    mask=get('region_mask')
    raw=Image.open(P/f'meshy/{part}/texture_urls_0_base_color.png').convert('RGB')
    raw=np.array(raw.resize((len(rgb),len(rgb)),Image.Resampling.LANCZOS))
    def highpass(c):
        l=c@tier_textures.LUMA
        return l-nd.gaussian_filter(l,1.3)
    hp=highpass(rgb)
    orig=highpass(raw)
    faces,coords,valid=sample(part,len(rgb))
    def interior(group):
        return nd.binary_erosion(valid&np.isin(tags,group)[faces],iterations=3)
    stats['detail']={}
    for tag in (['Face','Beard','Wrap'] if head else ['Arm','Hand','Shin','Foot','Coat','Trousers']):
        m=interior(tag)
        if tag=='Face':m&=(coords[:,:,2]<1566)&(coords[:,:,2]>1532)&(abs(coords[:,:,0])>14)&(cls==1)
        if tag=='Beard':m&=(coords[:,:,2]<1487)&(cls==2)
        stats['detail'][tag]=dict(texels=int(m.sum()),raw_rms=float(orig[m].std()),final_rms=float(hp[m].std()),
            correlation=float(np.corrcoef(orig[m],hp[m])[0,1]))
    stats['class_texels']={int(k):int((cls==k).sum()) for k in np.unique(cls[covered])}
    stats['roughness']={int(k):[int(orm[cls==k,1].min()),int(orm[cls==k,1].max())] for k in np.unique(cls[covered])}
    stats['source_correlation']=normal_map_convention.measure(np.array(Image.open(P/f'meshy/{part}/texture_urls_0_normal.png').convert('RGB')))
    stats['coverage']={}
    for channel,group in enumerate([wrap] if head else [accent,coat,pants]):
        for tag in group:
            m=(tags==tag)[face]&inside
            stats['coverage'][tag]=round(float(mask[m,channel].mean()/255),4)
    cfg=json.loads((tex/'mep_ramps.json').read_text())
    entry=cfg['materials'][int(head)]
    assert entry['mask']==prefix+'_region_mask.png'
    channels=np.stack([np.asarray(b.resize((len(rgb),len(rgb)),Image.Resampling.BILINEAR)) for b in Image.fromarray(mask).split()],2)
    assert np.max(channels.sum(2))<=258
    if not head:
        # Distal skin only. Exclude nails and the web where the toes join the foot.
        bound=np.load(P/'work/bound.npz')
        names=np.load(P/'work/actions.npz')['names']
        fingers=[any(d in name for d in ('Thumb','Index','Middle','Ring','Pinky')) for name in names]
        on_digit=bound['W'][:,fingers].sum(1)>.75
        digits=interior('Hand')&on_digit[bound['tri'][a['which']]].all(1)[faces]
        toes=interior('Foot')&(.967*(coords[:,:,1]-13)-.251*(abs(coords[:,:,0])-164)<-153)
        assert digits.sum()>1000 and toes.sum()>1000
    neck=valid&(tags=='Neck')[faces]
    border=neck_distance(coords[neck])<3
    stats['border_texels']=int(border.sum())
    stats['tiers']={}
    for index,key in enumerate(cfg['variants']):
        stops=entry['ramps'][key]
        assert len(stops)==channels.shape[2]
        look=np.empty_like(rgb,dtype='f')
        for start in range(0,len(rgb),128):
            s=slice(start,start+128)
            look[s]=255*tier_textures.apply(rgb[s]/255.,channels[s]/255.,stops)
        def means(m):
            c=look[m].mean(0,dtype=np.float64)
            return dict(rgb=c.round(2).tolist(),luma=round(float(c@tier_textures.LUMA),2),
                        saturation=round(float(np.ptp(c)/c.max()),3))
        assert border.any()
        row={'border':dict(rgb=look[neck][border].mean(0,dtype=np.float64).round(3).tolist())}
        for tag in (['Wrap','Tail','Beard','Face','Brow','Ear','Moustache','Neck'] if head else
                    accent+coat+pants+['Neck','Arm','Hand','Foot','Shin','Strap','Sole','Shirt']):
            m=interior(tag)
            if tag in ('Face','Ear','Neck') and head:m&=(cls==1)
            if tag in ('Beard','Brow','Moustache'):m&=(cls==2)
            if tag=='Brow':m=(tags=='Brow')[faces]&valid&(cls==2)
            if tag=='Face':m&=(coords[:,:,2]<1566)&(coords[:,:,2]>1532)&(abs(coords[:,:,0])>14)
            assert m.any(),tag
            row[tag]=means(m)
        if not head:
            row['Fingers']=means(digits)
            row['Toes']=means(toes)
            for side in (-1,1):
                row['HandL' if side>0 else 'HandR']=means(interior('Hand')&(coords[:,:,0]*side>0))
        stats['tiers'][key]=row
        print(key,part,' '.join(f"{k} {v['luma']}/{v['saturation']}" for k,v in row.items() if k!='border'),flush=True)
    print(part,stats['coverage'],stats['detail'],flush=True)
b,h=result['body'],result['head']
for key in cfg['variants']:
    hb=h['tiers'][key]
    bb=b['tiers'][key]
    for tag in ['border','Hand','HandL','HandR','Arm','Foot','Shin','Fingers','Toes']:
        ref=hb['border' if tag=='border' else 'Face']['rgb']
        delta=np.abs(np.subtract(ref,bb[tag]['rgb'])).round(3)
        bb[tag]['max_delta']=float(delta.max())
(P/'review/s3/maps.json').write_text(json.dumps(result,indent=2,allow_nan=False))
for index,key in enumerate(cfg['variants']):
    row={**h['tiers'][key],**b['tiers'][key]}
    for tag,group in zip(['Wrap','Beard','Coat','Sash','Trousers','Button','Tail'],['turban','beard','coat','sash','trousers','sash','turban']):
        _,_,luma,saturation=families[group]
        assert abs(row[tag]['luma']/luma[index]-1)<.1,(key,tag,row[tag])
        assert abs(row[tag]['saturation']-saturation[index])<.045,(key,tag,row[tag])
    assert row['border']['max_delta']<3
    assert max(row[tag]['max_delta'] for tag in ('HandL','HandR','Arm','Shin','Foot','Fingers','Toes'))<9
assert h['detail']['Face']['correlation']>.65
