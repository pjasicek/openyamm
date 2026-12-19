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
    prefix='figc_head' if head else 'figc'
    uv=gutter_fill.uv_triangles(P/f'work/{part}.glb')
    covered=gutter_fill.coverage(uv,1024,1024)
    def get(kind,n=1024):
        image=np.asarray(Image.open(tex/f'{prefix}_{kind}.png'))
        assert image.shape==(n,n,4 if kind=='region_mask' else 3)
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
    from paint import mail,steel,rolled_edge,paint_tags
    tags=paint_tags(a)
    chain=np.isin(tags,mail)[face]
    mask=get('region_mask')
    if not head:
        x,y,z=xyz.transpose(2,0,1)
        split=inside&(tags=='Tabard')[face]&(abs(x)<5)&(z>1120)&(z<1340)&((abs(z-1260)>53)|(y>0))
        r,g=mask[split,:2].T/255
        assert split.sum()>400 and np.allclose(r*(1-g)+g,1)
        assert np.all(orm[split,0]<=7) and np.all(orm[split,1]>220)
        binding=(a['tags']!=tags)[face]&inside
        assert np.median(mask[binding,2])>=250
    rolled=rolled_edge(tags,face,xyz)
    fixed=nd.binary_erosion(np.isin(tags,steel+mail+['Face','Hand','Lip','Horn','Sole'])[face]&inside&~rolled,iterations=2)
    if not head:
        assert rolled[inside].sum()>7000 and np.median(mask[inside&rolled,2])>=248
    assert mask[fixed].max()==0
    core=nd.binary_erosion(chain&inside,iterations=2)
    if core.any():assert np.all(orm[core,2]==66)
    stats=dict(resolution=rgb.shape[0],normal_error=float(np.max(abs(length-1))),
               normal_correlation=normal_map_convention.measure(normal),
               mail_orm=np.median(orm[core],axis=0).tolist() if core.any() else None,gutter_mismatch=0)
    assert stats['normal_correlation']>.15
    if head:
        # Locate the dark seam on the graded albedo, in bind millimetres.
        x,y,z=xyz.transpose(2,0,1)
        m=np.isin(tags,['Lip','Face'])[face]&inside
        for stage,base in [('before',np.asarray(Image.open(P/'work/s4/textures/figc_head_basecolor.png'))),
                           ('after',rgb)]:
            grey=base@[.2126,.7152,.0722]
            line=[]
            for cx in [-23,-19,-12,0,12,19,23]:
                sel=m&(abs(x-cx)<1)&(abs(z-1573.48)<4)
                line.append(round(float(np.median(z[sel&(grey<np.percentile(grey[sel],10))])),3))
            stats['lip_line_mm_'+stage]=line
        assert max(abs(v-line[3]) for v in line)<.5
    job=jobs[part]
    assert job['status']=='SUCCEEDED' and job['consumed_credits']==10
    assert job['request']==json.loads((P/f'requests/{part}_retexture.json').read_text())
    for item in [*job['inputs'],*job['downloads'].values()]:
        assert hashlib.sha256((P/item['path']).read_bytes()).hexdigest()==item['sha256']
    stats.update(task_id=job['task_id'],credits=job['consumed_credits'],sha256=job['inputs'][0]['sha256'])
    result[part]=stats
    base=np.asarray(Image.fromarray(rgb).resize((1024,1024),Image.Resampling.BOX))/255.
    ramps=json.loads((tex/'figc_ramps.json').read_text())['materials'][head]['ramps']
    stats['tint_medians']={}
    for k,stops in ramps.items():
        assert len(stops)==4 and all(len(r['colors'])==16 for r in stops)
        mapped=255*tier_textures.apply(base,mask/255,stops)
        assert np.allclose(mapped[fixed],base[fixed]*255,atol=.001)
        groups={'steel':fixed&np.isin(tags,steel)[face],'trim':(mask[:,:,2]==255)&inside}
        if not head:
            x,y,z=xyz.transpose(2,0,1)
            t=np.load(P/'work/bound.npz')['tri'][a['which']]
            skirt=((t.min(1)>=5223)&(t.max(1)<5607))[face]
            groups.update(serpent=(mask[:,:,3]==255)&inside,ochre_side=(mask[:,:,0]==255)&(mask[:,:,1]==0)&inside,red_side=(mask[:,:,1]==255)&inside,
                          sleeve=(tags=='Sleeve')[face]&inside,plate=((t.min(1)>=4975)&(t.max(1)<5223)&(tags=='Steel'))[face]&fixed)
            for i,right in enumerate([x<0,x>0]):
                field=nd.binary_erosion(skirt&right&inside,iterations=2)
                assert field.sum()>5000 and mask[field,i].min()>=250
            piping=((tags=='Hem')&(t.max(1)<5223))[face]&inside
            assert np.median(mask[piping,1])>=240
        stats['tint_medians'][k]={name:np.median(mapped[m],axis=0).round(1).tolist() for name,m in groups.items()}
    print(part,stats,flush=True)
(P/'review/s4c/maps.json').write_text(json.dumps(result,indent=2))
