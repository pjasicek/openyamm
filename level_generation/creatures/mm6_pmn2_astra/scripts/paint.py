"""Generate the three final sets. Run returns.py first to verify the two 4K sources."""
from pigment import *
from texels import sample
import gutter_fill as gf
sys.path.insert(0,str(root/'tools'))
import normal_map_convention
from PIL.Image import Resampling as R

labels={1:'Arm Face Hand Neck Ear',2:'Hair Beard Brow Lash',4:'Nail',6:'Eye Pupil Iris Limbus',
        7:'Lip',8:'Trousers Pouch Boot Sole Cuff Welt Jerkin Skirt Rope Mantle Lining Hem Collar',10:'Staff'}
codes={k:i for i,words in labels.items() for k in words.split()}
def img(a):
    return Image.fromarray(clip(np.rint(a),0,255).astype('uint8'))

def compose(part):
    head=part=='head'
    staff=part=='staff'
    name={'body':'pmn2','head':'pmn2_head','staff':'pmn2_staff'}[part]
    size=(256,1024) if staff else (1024,1024)
    base_size=(2048,2048) if part=='body' else size
    a=np.load(work/f'{part}_uv.npz')
    tags=np.full(len(a['uv']),'Staff') if staff else parts[a['which']]
    def load(kind):
        return Image.open(P/f'meshy/{part}/texture_urls_0_{kind}.png')
    bakes=tex/'bakes'
    def baked(kind,mode,sz):
        im=Image.open(bakes/f'{part}_{kind}.png').convert(mode)
        return np.array(im.resize(sz,R.BILINEAR),'f')
    uv=gf.uv_triangles((work if staff else P/'requests')/f'{part}.glb')
    covers={}
    def finish(im,key):
        if im.size not in covers:
            covers[im.size]=gf.coverage(uv,*im.size[::-1])
        result=gf.pad(np.asarray(im),covers[im.size])
        Image.fromarray(result).save(tex/f'{name}_{key}.png')
    face,xyz,inside=sample(part,1024 if staff else 4096)
    if staff:
        from costume import wood
        rgb,height,polish=wood(*xyz.transpose(2,0,1))
        rgb*=level['gains']['Staff']
    else:
        if not head:from costume import garment
        rgb=np.array(load('base_color').convert('RGB'),'f')
        assert rgb.shape[:2]==face.shape
        lum=rgb@np.array([.2126,.7152,.0722],'f')
        detail=clip(lum-nd.gaussian_filter(lum,3.8),-25,25)
        ao=baked('ao','L',face.shape)/255
        height=np.zeros_like(lum)
        for tag in sorted(set(tags)):
            selected=np.flatnonzero((tags==tag)[face])
            for start in range(0,len(selected),350000):
                m=np.unravel_index(selected[start:start+350000],face.shape)
                x,y,z=xyz[m].T
                if head:
                    c,h=portrait(tag,x,y,z,lum[m],detail[m])
                else:
                    c,h=garment(tag,x,y,z,lum[m],detail[m],ao[m])
                rgb[m]=c*level['gains'].get(tag,1)
                height[m]=h
            print(part,tag,flush=True)
        del lum,detail,ao
    assert np.isfinite(rgb).all()
    # Restrained colour grade applied on the full-resolution draw. One resample to final.
    base=img(rgb)
    if base_size!=base.size:base=base.resize(base_size,R.LANCZOS)
    finish(base,'basecolor')
    del xyz,face,rgb,inside
    face,xyz,inside=sample(part,1024)
    code=np.array([codes[k] for k in tags],dtype='uint8')[face]
    # Class labels are source annotations. Class 0 marks the unoccupied texels.
    if size not in covers:covers[size]=gf.coverage(uv,*size[::-1])
    Image.fromarray(code*covers[size]).save(tex/f'{name}_material_classes.png')
    mat=np.array([[0,0],[.072,.76],[.035,.85],[0,0],[.08,.64],[0,0],[.14,.43],[.06,.74],
                  [.032,.876],[0,0],[.068,.754]],'f')[code]
    n=baked('normal','RGB',size)/127.5-1
    n[:,:,:2]*=.74
    if staff:
        mat[:,:,0]+=.058*polish
        mat[:,:,1]-=.151*polish
    else:
        for names,val in [('Jerkin Skirt Welt',(.116,.628)),('Sole Rope',(.046,.792))]:
            mat[np.isin(tags,names.split())[face]]=val
        rough=np.asarray(load('roughness').convert('L').resize(size,R.LANCZOS),'f')/255
        mat[:,:,1]+=.055*(rough-.68)
        if not head:
            from costume import scuff
            leather=np.isin(tags,['Boot','Cuff'])[face]
            u,y,z=xyz[leather].T
            wear=scuff(abs(u),y,z)
            mat[leather,0]=.49-.12*wear
            mat[leather,1]=clip(.473+.077*wear+.034*(rough[leather]-.5),.45,.55)
        source=load('normal').convert('RGB')
        correlation=normal_map_convention.measure(np.array(source))
        print('normal correlation',correlation,flush=True)
        assert abs(correlation)>.15
        draw=np.array(source.resize(size,R.LANCZOS),'f')/127.5-1
        if correlation<0:draw[:,:,1]*=-1
        gain=np.select([code==1,code==6,code==2],[.045,0,.26],.14)
        n[:,:,:2]+=draw[:,:,:2]*gain[:,:,None]
    finish(img(255*np.dstack([mat,np.zeros_like(code)])),'orm')
    h=np.array(Image.fromarray(height.astype('f')).resize(size,R.LANCZOS))
    dy,dx=np.gradient(h)
    n[:,:,:2]+=np.stack([-dx,dy],2)
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    finish(img(127.5+127.5*n),'normal')
    if part=='body':
        finish(Image.open(tex/'pmn2_region_mask.png'),'region_mask')
if __name__=='__main__':
    for part in sys.argv[1:] or ['body','head','staff']: compose(part)
