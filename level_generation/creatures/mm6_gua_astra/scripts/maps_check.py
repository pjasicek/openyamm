"""Check packed map inputs and the engine's linear ramp evaluation using the exact frozen UV coverage."""
import numpy as np,sys,json,hashlib
from PIL import Image
from texels import sample,P
from scipy import ndimage as nd
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill,tier_textures
sys.path.insert(0,str(P.parents[2]/'tools'))
import normal_map_convention
from material_classes_to_orm import TABLE
tex=P/'textures'
result={}
jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
for part in ['body','head']:
    head=part=='head'
    prefix='gua_head' if head else 'gua'
    uv=gutter_fill.uv_triangles(P/f'work/{part}.glb')
    covered=gutter_fill.coverage(uv,1024,1024)
    def get(kind,n=1024):
        image=np.asarray(Image.open(tex/f'{prefix}_{kind}.png'))
        assert image.shape==(n,n,3)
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
    from paint import regions,labels_at
    strip,wings,chain=labels_at(a,face,xyz)
    assert orm[chain&covered,0].min()==0 and orm[chain&covered,0].max()==133
    for k in np.unique(cls[covered]):
        _,_,(lo,hi),spec=TABLE[k]
        red,green,blue=orm[cls==k].T/255.
        if k==6:spec=.035
        assert np.max(abs(orm[(cls==k)&~chain,0]/255.-spec),initial=0)<.002
        assert green.min()>lo-.002 and green.max()<hi+.002
        assert k==9 or not blue.any()
    mask=get('region_mask')
    for j,parts in enumerate(regions):
        region=chain if j==2 else np.isin(tags,parts)[face]&~strip
        core=nd.binary_erosion(region&inside,iterations=2)
        fixed=nd.binary_erosion(~region&inside,iterations=2)
        assert mask[fixed,j].max()<=2 and (not core.any() or mask[core,j].min()>=252)
    assert np.all(orm[core,2]==66)
    stats=dict(resolution=rgb.shape[0],normal_error=float(np.max(abs(length-1))),
               normal_correlation=normal_map_convention.measure(normal),
               mail_orm=np.median(orm[core],axis=0).tolist(),gutter_mismatch=0)
    assert stats['normal_correlation']>.15
    job=jobs[part]
    assert job['status']=='SUCCEEDED' and job['consumed_credits']==10
    assert job['request']==json.loads((P/f'requests/{part}_retexture.json').read_text())
    for item in [*job['inputs'],*job['downloads'].values()]:
        assert hashlib.sha256((P/item['path']).read_bytes()).hexdigest()==item['sha256']
    stats.update(task_id=job['task_id'],credits=job['consumed_credits'],sha256=job['inputs'][0]['sha256'])
    result[part]=stats
    base=np.asarray(Image.fromarray(rgb).resize((1024,1024),Image.Resampling.BOX))/255.
    ramps=json.loads((tex/'gua_ramps.json').read_text())['materials'][head]['ramps']
    stats['tint_medians']={}
    for tier,stops in ramps.items():
        look=tier_textures.apply(base,mask/255.,stops)
        assert abs(look[mask.max(-1)==0]-base[mask.max(-1)==0]).max()<1.e-5
        row={}
        for tag in (['Coif','Face','Iris','Rim','Crest'] if head else
                    ['Sleeve','Trousers','Hauberk','Skirt','Arm','Collar','Shoe']):
            m=(tags==tag)[face]&inside&~wings&~strip
            row[tag]=np.rint(np.median(look[m],axis=0)*255).astype(int).tolist()
        stats['tint_medians'][tier]=row
for tier in ramps:
    b=result['body']['tint_medians'][tier]
    h=result['head']['tint_medians'][tier]
    print(tier,b,h)
    assert np.max(abs(np.array(h['Coif'])-b['Hauberk']))<=12
    assert np.max(abs(np.array(result['body']['mail_orm'][1:])-result['head']['mail_orm'][1:]))<=4
    assert np.ptp([b['Arm'],b['Collar'],h['Face']],axis=0).max()<=28
assert len({tuple(row['Sleeve']) for row in result['body']['tint_medians'].values()})==3
(P/'review/s3/maps.json').write_text(json.dumps(result,indent=2))
