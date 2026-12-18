"""Process the two Meshy returns on the frozen triangle layouts. Bind positions in mm."""
import sys,json,hashlib
import numpy as np
from PIL import Image
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.path.insert(0,str(P.parents[2]/'tools'))
import material_classes_to_orm as classes
import normal_map_convention
import gutter_fill
work=P/'work'
out=P/'textures'
from texels import regions,tier,boundary
from pigment import portrait,prepare_head,broad_field,LUMA
from scipy.ndimage import gaussian_filter
labels={1:'Face Lash Hand Neck Ear Brow',2:'Hair Ponytail',4:'Nail',6:'Eye Pupil Iris Limbus',7:'Lip',9:'Button'}
lookup={k:i for i,words in labels.items() for k in words.split()}
lookup['Tail end']=2
def img(data):return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))

def compose(part):
    head=part=='head'
    prefix='fmp_head' if head else 'fmp'
    size=1024 if head else 2048
    job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part]
    assert job['status']=='SUCCEEDED'
    def asset(key):
        record=job['downloads'][key]
        path=P/record['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==record['sha256']
        return path
    def load(kind):
        im=Image.open(asset('texture_urls_0_'+kind))
        n=2048 if kind=='roughness' else 4096
        assert im.size==(n,n)
        return im
    uv=gutter_fill.uv_triangles(work/f'{part}.glb')
    assert np.array_equal(uv,gutter_fill.uv_triangles(asset('model_urls_glb')))
    a=np.load(work/f'{part}_uv.npz')
    tags=regions(a)
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    h,w=face.shape
    if head:
        ctx=prepare_head(a,face,xyz,rgb,inside)
        repair=np.zeros((h,w),'uint8')
    else:
        from tailoring import surface,stitch_lines,thread_map
        lines=stitch_lines(a)
        weave=thread_map(a,face,xyz,rgb@LUMA)
    height=np.zeros((h,w),'f')
    for tag in sorted(set(tags)):
        is_tag=(tags==tag)[face]
        selected=np.flatnonzero(is_tag)
        q=np.flatnonzero(is_tag&inside)[::8]
        field=broad_field(tag,xyz.reshape(-1,3)[q],rgb.reshape(-1,3)[q])
        for start in range(0,len(selected),350000):
            m=np.unravel_index(selected[start:start+350000],face.shape)
            pos=xyz[m]
            low=field(pos)
            if head:
                rgb[m],height[m],repair[m]=portrait(tag,pos,rgb[m],low,ctx)
            else:
                rgb[m],height[m]=surface(tag,pos,rgb[m],low,lines,weave[m])
        print(part,tag,flush=True)
    if head:
        Image.fromarray(repair*255).resize((size,size),Image.Resampling.BOX).save(work/'head_repairs.png')
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    base.save(work/f'{part}_base.png')
    del xyz,face,rgb,inside
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup.get(k,8) for k in tags],dtype='uint8')[face]
    covered=gutter_fill.coverage(uv,1024,1024)
    # Entire UV islands have a single dye state, including the returned edges.
    red=Image.fromarray(np.isin(tags,tier)[face].astype('uint8')*255)
    Image.merge('RGB',(red,Image.new('L',red.size),Image.new('L',red.size))).save(out/f'{prefix}_region_mask.png')
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    metal=(code==9)*.86
    spec[code==6]=.045
    roughness=classes.roughness_map(code,rough,1)
    h=np.array(Image.fromarray(height).resize((1024,1024),Image.Resampling.LANCZOS))
    roughness[code==8]=np.clip(roughness[code==8]+.10,.83,.94)
    roughness[np.isin(tags,['Foot','Shoe'])[face]]=.70
    roughness[code==9]=.395
    roughness[code==2]=.88
    spec[code==2]=.055
    spec[code==8]=.06
    orm=np.stack((spec,roughness,metal),axis=-1)
    img(255*orm).save(out/f'{prefix}_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: n[:,:,1]*=-1
    gain=np.select([code==1,code==6,code==2,code==9],[.052,0,.13,.25],.115)
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    dy,dx=np.gradient(h)
    density=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]['median_px_m']
    n[:,:,:2]+=density/size*np.stack([-dx,dy],2)
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    result.save(out/f'{prefix}_normal.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    Image.new('L',(2,2),255).save(work/'white.png')
    for name in sys.argv[1:] or ['head','body']: compose(name)
