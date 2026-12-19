"""Check packed map inputs and the engine's linear ramp evaluation using the exact frozen UV coverage."""
import numpy as np,sys,json
from PIL import Image
from texels import sample,P,regions,cloth,neck_distance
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
    prefix='pman_head' if head else 'pman'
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
    for k in np.unique(cls[covered]):
        _,_,(lo,hi),spec=TABLE[k]
        red,green,blue=orm[cls==k].T/255.
        if k==6:spec=.045
        assert np.max(abs(red-spec))<.002
        assert green.min()>lo-.002 and green.max()<hi+.002
        assert np.all(blue==219/255.) if k==9 else not blue.any()
    stats=dict(resolution=rgb.shape[0],normal_error=float(np.max(abs(length-1))),
               normal_correlation=normal_map_convention.measure(normal),gutter_mismatch=0)
    assert stats['normal_correlation']>.15
    result[part]=stats
    faces,coords,valid=sample(part,len(rgb))
    def mean(mask):
        return rgb[valid&mask].mean(0).round(3).tolist()
    neck=valid&(tags=='Neck')[faces]
    border=neck_distance(coords[neck])<3
    stats['border_rgb']=rgb[neck][border].mean(0).round(3).tolist()
    stats['border_texels']=int(border.sum())
    stats['sRGB']={tag:mean((tags==tag)[faces]) for tag in
        (['Face','Ear','Brow','Neck','Hair'] if head else ['Arm','Hand','Neck','Trousers','Belt','Cuff','Shoe','Brass'])}
    if head:continue
    for side in (-1,1):
        stats['sRGB']['Hand'+('L' if side>0 else 'R')]=mean((tags=='Hand')[faces]&(side*coords[:,:,0]>0))
    mask=get('region_mask')
    labels=regions(a)
    region=np.isin(labels,cloth)[face]
    assert not mask[:,:,1:].any()
    assert mask[nd.binary_erosion(~region&inside,iterations=2),0].max()==0
    assert mask[nd.binary_erosion(region&inside,iterations=2),0].min()==255
    base=np.asarray(Image.fromarray(rgb).resize((1024,1024),Image.Resampling.BOX))/255.
    ramps=json.loads((tex/'pman_ramps.json').read_text())['materials'][0]['ramps']
    stats['tint_medians']={}
    stats['coverage']={}
    for tag in cloth:
        m=(labels==tag)[face]&inside
        stats['coverage'][tag]=round(float(mask[m,0].mean()/255),4)
    for tier,stops in ramps.items():
        look=tier_textures.apply(base,mask/255.,stops)
        assert abs(look[mask.max(-1)==0]-base[mask.max(-1)==0]).max()<1.e-5
        row={}
        for tag in cloth+['Trousers','Belt','Cuff','Shoe','Wool']:
            m=(labels==tag)[face]&inside
            row[tag]=np.rint(np.median(look[m],axis=0)*255).astype(int).tolist()
        stats['tint_medians'][tier]=row
b,h=result['body'],result['head']
result['join_delta']=abs(np.subtract(h['border_rgb'],b['border_rgb'])).round(3).tolist()
result['hand_delta']={k:abs(np.subtract(h['sRGB']['Face'],b['sRGB'][k])).round(3).tolist()
                      for k in ['Hand','HandL','HandR']}
print(result,flush=True)
(P/'review/s3/maps.json').write_text(json.dumps(result,indent=2))
assert max(result['join_delta'])<=3 and max(map(max,result['hand_delta'].values()))<=8
for tag in cloth:
    assert len({tuple(row[tag]) for row in b['tint_medians'].values()})==3
