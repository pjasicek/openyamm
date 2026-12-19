"""One reduction per raw texture. Keep uncorrected colour for the frequency comparison."""
from texels import *
from PIL import Image
import sys,json
sys.path.insert(0,str(P.parents[2]/'tools'))
sys.path.insert(0,str(P.parent/'claude_shared'))
import normal_map_convention,gutter_fill
import material_classes_to_orm as classes
work=P/'work'
out=P/'textures'
jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
codes={1:'Arm Skin Face Lip Neck Leg Foot Hand Ear',2:'Hair Brow Lash',6:'Pupil Eye Iris',
       8:'Bodice Lining Skirt Cloak Binding Border',9:'Chain Gold Cuff Belt Earring',10:'Inlay'}
def write(part):
    head=part=='head'
    prefix='m426_head' if head else 'm426'
    size=1024 if head else 2048
    def load(kind):
        return Image.open(P/jobs[part]['downloads']['texture_urls_0_'+kind]['path'])
    col=load('base_color').convert('RGB')
    assert col.size==(4096,4096)
    col.resize((size,size),Image.Resampling.LANCZOS).save(work/f'{part}_raw.png')
    face,xyz,inside=sample(part,size)
    a=np.load(work/f'{part}_uv.npz')
    uv=a['uv']*[1,-1]+[0,1]
    tags=a['tags']
    if not head:
        wool=np.isin(tags,['Bodice','Skirt','Lining'])[face]
        # Nearest surface at the sides of each chart, including the inside of the hem.
        np.save(work/'tier.npy',wool)
        dense=sample(part,4096)[0]
        fabric=np.isin(tags,['Bodice','Skirt','Lining'])[dense]
        # 10-90% transition width 1.28 body colour texels. Keep the two coverages registered.
        coverage=nd.gaussian_filter(fabric.astype('f'),1.)
        np.save(work/'coverage.npy',coverage.reshape(2048,2,2048,2).mean((1,3)))
        mask=Image.fromarray(np.uint8(255*coverage+.5)).resize((1024,1024),Image.Resampling.BOX)
    face,xyz,inside=sample(part,1024)
    code=np.zeros(inside.shape,'u1')
    for n,labels in codes.items():code[np.isin(tags,labels.split())[face]]=n
    assert code.min()>0
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{prefix}_material_classes.png')
    def save(name,data):
        Image.fromarray(gutter_fill.pad(data,covered)).save(out/f'{prefix}_{name}.png')
    if not head:
        m=np.zeros((*inside.shape,3),'u1')
        m[:,:,0]=np.asarray(mask)
        # Separate bodice coverage keeps the gold's high value out of the dark dye ramp.
        zone=nd.binary_dilation((tags=='Bodice')[face],iterations=3)
        m[zone,1]=m[zone,0]
        m[zone,0]=0
        save('region_mask',m)
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    orm=np.stack((spec,classes.roughness_map(code,rough,1),np.zeros_like(rough)),axis=-1)
    save('orm',np.uint8(255*orm+.5))
    normal=load('normal').convert('RGB')
    corr=normal_map_convention.measure(np.array(normal))
    print(part,normal.size,corr,flush=True)
    assert abs(corr)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if corr<0:n[:,:,1]*=-1
    # Tame spurious embroidery in the gold and the micro-relief of the lids.
    n[:,:,:2]*=np.select([code==1,code==2,code==6,code==9],[.0425,.29,0,.17],.38)[...,None]
    if not head:
        # Keep the direction of Meshy's woven grain, rejecting slow waves already present in the mesh.
        skirt=(tags=='Skirt')[face]
        weave=n[:,:,:2]-nd.gaussian_filter(n[:,:,:2],(.85,.85,0))
        threads=weave[skirt]
        gain=.453/threads.std()
        woven=np.clip(weave*gain,-.694,.694)
        # Borrow the front's weave for projected trim, bald patches and the hidden rear.
        energy=nd.gaussian_filter(np.linalg.norm(woven,axis=2),2)
        x,y,z=xyz.transpose(2,0,1)
        good=skirt&inside&(y<-195)&(z>355)&(z<700)&(abs(x)<151)&(energy>.14)
        radii=nd.distance_transform_edt(good)
        cy,cx=np.unravel_index(radii.argmax(),radii.shape)
        assert radii.max()>=17
        iy,ix=np.where(skirt)
        patch=woven[cy-12+iy%24,cx-12+ix%24]
        mix=np.maximum.reduce([np.clip((.14-energy)/.072,0,1),np.clip((energy-.31)/.07,0,1),
                               np.clip((246-z)/30,0,1),np.clip((y-28)/50,0,1)])
        n[skirt,:2]+=woven[skirt]+(patch-woven[skirt])*mix[skirt,None]
    n[:,:,2]=np.maximum(n[:,:,2],.2)
    save('normal',np.uint8(np.clip(128+127.5*n/np.linalg.norm(n,axis=-1,keepdims=True),0,255)))
if __name__=='__main__':
    for part in sys.argv[1:] or ['head','body']:write(part)
