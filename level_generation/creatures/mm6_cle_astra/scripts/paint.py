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
out.mkdir(exist_ok=True)
from texels import regions,cloth,boundary,channels
from portrait import portrait
from scipy.ndimage import gaussian_filter
labels={1:'Arm Face Lash Hand Neck Ear Brow Lip',2:'Hair',4:'Nail',6:'Eye Pupil Iris Limbus',
        8:'Trousers Shoe Sole Belt Tongue '+' '.join(cloth),9:'Brass Cuff'}
lookup={k:i for i,words in labels.items() for k in words.split()}
def img(data):return Image.fromarray(np.clip(data+.5,0,255).astype('uint8'))

def folds(a):
    # Compare each cloth station with the chords between its two neighbours.
    # Subtract the broad curvature of that particular section, then interpolate
    # these signed heights over the same triangles as the actual garment.
    from scipy.ndimage import gaussian_filter1d
    data=np.load(work/'bound.npz')
    sections=json.loads((work/'sections.json').read_text())
    v=data['v']*1000
    signal=np.zeros(len(v))
    for grid in [sections['cape'][7:],*sections['panels']]:
        for row in grid:
            p=v[row,:2]
            d=p[2:]-p[:-2]
            n=np.stack((-d[:,1],d[:,0]),1)
            n*=np.sign((n*p[1:-1]).sum(1,keepdims=True))/np.linalg.norm(n,axis=1,keepdims=True)
            signed=((p[1:-1]-(p[2:]+p[:-2])*.5)*n).sum(1)
            signed-=gaussian_filter1d(signed,1.8)
            signal[row[1:-1]]=np.tanh(signed/9)*.113
    for outer,inner in sections['pairs'].items():signal[inner]=-signal[int(outer)]
    return signal[data['tri'][a['which']]]

def compose(part):
    head=part=='head'
    prefix='cle_head' if head else 'cle'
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
    lum=rgb@np.array([.27,.63,.1],dtype='f')
    detail=lum-gaussian_filter(lum,3)
    if head:
        edge=boundary(dict(tags=tags,positions=a['positions']*1750/1578),'Hair','Neck Face Ear')
        coverage=np.zeros_like(lum)
    else:
        from tailoring import surface,stitch_lines
        lines=stitch_lines(a)
        crease=folds(a)
        layers=[np.isin(tags,c.split())[face] for c in channels]
        for tag in ('Skirt','Lining'):
            m=(tags==tag)[face]
            ix=np.flatnonzero(m)
            for pick in np.array_split(ix,12):
                y,x=np.unravel_index(pick,face.shape)
                edge=lines['Skirt'].query(xyz[y,x],distance_upper_bound=5)[0]<5
                layers[0][y,x]=~edge
                layers[2][y,x]=edge
        images=[Image.fromarray(m.astype('uint8')*255).resize((1024,1024),Image.Resampling.BOX) for m in layers]
        Image.merge('RGBA',images).save(out/'cle_region_mask.png')
        del layers
    height=np.zeros_like(lum)
    # Chunk large islands so sampling at the full draw resolution stays bounded.
    for tag in sorted(set(tags)):
        selected=np.flatnonzero((tags==tag)[face])
        for start in range(0,len(selected),350000):
            m=np.unravel_index(selected[start:start+350000],face.shape)
            x,y,z=xyz[m].T
            if head:
                fade=np.zeros_like(x)
                rgb[m]=portrait(tag,x*1750/1578,y*1750/1578,z*1750/1578,lum[m],detail[m],edge,fade)
                coverage[m]=fade
                if tag in ('Hair','Face','Neck','Ear'):
                    # Let the relief taper with the painted strands across the polygon boundary.
                    height[m]=np.minimum(rgb[m][...,1]-111,0)*.0016
            else:
                rgb[m],height[m]=surface(tag,x,y,z,lum[m],detail[m],lines)
                if tag in ('Skirt','Lining','Cloak','Inner'):
                    ix=face[m]
                    layout=a['uv']
                    triangles=np.concatenate([layout,np.ones_like(layout[:,:,:1])],2)
                    coeff=np.linalg.solve(triangles,crease[...,None])[...,0]
                    rgb[m]*=(1+coeff[ix,0]*(m[1]+.5)/4096+coeff[ix,1]*(1-(m[0]+.5)/4096)+coeff[ix,2])[:,None]
        print(part,tag,flush=True)
    assert np.isfinite(rgb).all()
    base=img(rgb).resize((size,size),Image.Resampling.LANCZOS)
    base.save(work/f'{part}_base.png')
    if head:
        # Keep the actual swept edge, which crosses triangles behind the ears.
        img(coverage*255).resize((size,size),Image.Resampling.BOX).save(work/'hair_coverage.png')
    del xyz,face,rgb,inside,lum,detail
    face,xyz,inside=sample(part,1024)
    code=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    metal=(code==9)*.86
    spec[code==6]=.045
    roughness=classes.roughness_map(code,rough,1)
    h=np.array(Image.fromarray(height).resize((1024,1024),Image.Resampling.LANCZOS))
    roughness[np.isin(tags,cloth+['Trousers','Wool'])[face]]=np.clip(roughness[np.isin(tags,cloth+['Trousers','Wool'])[face]]+.09,.81,.85)
    roughness[np.isin(tags,['Belt','Tongue','Shoe'])[face]]=.66
    under=np.isin(tags,['Tunic','Sleeve'])[face]&(xyz[:,:,2]>1100)
    roughness[under]=.83
    roughness[code==9]=.395
    roughness[code==2]=.94
    orm=np.stack((spec,roughness,metal),axis=-1)
    img(255*orm).save(out/f'{prefix}_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0: n[:,:,1]*=-1
    gain=np.select([code==1,code==6,code==2,code==9],[.11,0,.32,.38],.22)
    gain[np.isin(tags,['Face','Brow','Neck','Trousers','Cloak','Inner','Lash'])[face]]=.05
    gain[code==8]*=.5
    gain[under]=0
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    dy,dx=np.gradient(h)
    density=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials'][0]['median_px_m']
    n[:,:,:2]+=density/size*np.stack([-dx,dy],2)
    if head:
        n[code==2,:2]*=.40
    result=img(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    result.save(out/f'{prefix}_normal.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(np.array(result)),flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['head','body']: compose(name)
