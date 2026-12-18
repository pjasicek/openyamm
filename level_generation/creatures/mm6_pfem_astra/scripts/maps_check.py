"""Check packed map inputs and the engine's linear ramp evaluation using the exact frozen UV coverage."""
import numpy as np,sys,json
from PIL import Image
from texels import sample,P
from scipy import ndimage as nd
sys.path.insert(0,str(P.parent/'claude_shared'))
import gutter_fill,tier_textures
from material_classes_to_orm import TABLE
tex=P/'textures'
result={}
for part in ['body','head']:
    head=part=='head'
    prefix='pfem_head' if head else 'pfem'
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
    assert np.array_equal(cls>0,covered) and not orm[:,:,2].any()
    for k in np.unique(cls[covered]):
        _,_,(lo,hi),spec=TABLE[k]
        red,green,_=orm[cls==k].T/255.
        assert np.max(abs(red-spec))<.002 and green.min()>lo-.002 and green.max()<hi+.002
    stats={'resolution':rgb.shape[0],'normal_error':float(np.max(abs(length-1))),
           'materials':np.unique(cls).tolist(),'gutter_mismatch':0,'max_metallic':0}
    result[part]=stats
    if head: continue
    mask=get('region_mask')
    assert not mask[:,:,2].any()
    face,xyz,inside=sample(part,1024)
    tags=np.load(P/'work/body_uv.npz')['tags']
    region=np.isin(tags,['Bodice','Hem lower','Hem upper'])[face]
    core=nd.binary_erosion(region&inside,iterations=2)
    fixed=nd.binary_erosion(~region&inside,iterations=2)
    assert mask[fixed].max()<=2 and mask.max(-1)[core].min()>=252
    hem=core&np.isin(tags,['Hem lower','Hem upper'])[face]
    assert mask[:,:,1][hem].min()>=252 and mask[:,:,0][core&~hem].min()>=252
    stats['bands']={}
    stats['tint_medians']={}
    base=np.asarray(Image.fromarray(rgb).resize((1024,1024),Image.Resampling.BOX))/255.
    ramps=json.loads((tex/'pfem_ramps.json').read_text())['materials'][0]['ramps']
    for tier,stops in ramps.items():
        look=tier_textures.apply(base,mask/255.,stops)
        assert abs(look[mask.max(-1)==0]-base[mask.max(-1)==0]).max()<1.e-5
        stats['bands'][tier]=(np.median(look[hem],axis=0)*255).round().astype(int).tolist()
        assert tier!='pfem_a' or np.max(abs(np.array(stats['bands'][tier])-[56,70,40]))<=2
        stats['tint_medians'][tier]=(np.median(look[core&~hem],axis=0)*255).round().astype(int).tolist()
    assert len({tuple(v) for v in stats['tint_medians'].values()})==3
print(result)
(P/'review/maps.json').write_text(json.dumps(result,indent=2))
