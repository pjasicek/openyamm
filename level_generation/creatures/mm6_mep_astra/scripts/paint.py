"""Grade the locked Meshy colour at draw resolution. Texture classes come from the bind mesh."""
import sys,json,hashlib
import numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from texels import P,sample,neck_distance
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.path.insert(0,str(P.parents[2]/'tools'))
import material_classes_to_orm as classes
import normal_map_convention,gutter_fill
work=P/'work'
out=P/'textures'
out.mkdir(exist_ok=True)
skin='Arm Hand Neck Ear Face Foot Shin Neckline'.split()
hair='Hair Beard Moustache Brow'.split()
coat='Coat Cuff Collar Edge Sleeve'.split()
accent='Sash Tie Button'.split()
wrap=['Wrap','Tail']
pants=['Trousers','Roll']
labels={1:skin+['Lash'],2:hair,4:['Nail'],6:'Eye Pupil Iris Limbus'.split(),7:['Lip'],
        8:coat+accent+wrap+pants+['Shirt','Fold'],11:['Sole','Strap']}
lookup={k:i for i,words in labels.items() for k in words}
def byte(data):return np.clip(data+.5,0,255).astype('uint8')

def grade(tag,xyz,raw,l,d):
    x,y,z=xyz.T
    r,g,b=raw.T
    def colour(base,light):
        return np.array(base,'f')+light[:,None]
    def grain(mid,width,amplitude):
        return amplitude*np.tanh((l-d-mid)/width)+np.clip(d,-27,27)
    if tag in skin:
        # Keep cheek creases, pigmentation and wrinkles. Reject the blue collar and misplaced sandal bands.
        warmth=np.clip((r-b-24)/43,0,1)
        mid=dict(Face=88,Ear=91,Neck=90,Hand=108,Foot=105,Shin=101,Arm=99,Neckline=92)[tag]
        amount=1.13 if tag in ['Face','Ear'] else .72
        rgb=colour([151,97,62],amount*grain(mid,37,42))
        rgb+=.52*np.clip(raw-l[:,None]-[43,-9,-41],-19,19)
        rgb=colour([151,97,62],.32*np.clip(d,-15,15))*(1-warmth[:,None])+rgb*warmth[:,None]
        if tag=='Face':
            near_eye=((abs(x)-27)/17)**2+((z-1573)/7.6)**2
            blend=.60*np.clip(1.3-near_eye,0,1)
            rgb=rgb*(1-blend[:,None])+colour([127,75,43],.32*np.clip(d,-22,22))*blend[:,None]
        if tag=='Neck':
            t=np.clip((neck_distance(xyz)-4)/10,0,1)[:,None]
            rgb=rgb*t+[151,97,62]*(1-t)
        return rgb
    if tag=='Nail':return colour([176,123,91],.48*grain(110,40,25))
    if tag=='Lash':return colour([89,49,32],.25*grain(65,40,34))
    if tag=='Eye':return colour([185,155,128],.25*grain(69,45,38)-10*np.abs(z-1572.3))
    if tag=='Limbus':return colour([62,36,23],.12*d)
    if tag=='Iris':
        theta=np.arctan2(z-1572.4,abs(x)-27)
        return colour([88,45,18],7*np.sin(24*theta)+4*np.cos(17*theta)+.18*d)
    if tag=='Pupil':return colour([14,10,8],.06*d)
    if tag=='Lip':return colour([140,76,51],.87*grain(71,38,38))
    if tag in wrap:return colour([190,192,226],grain(156 if tag=='Wrap' else 151,50,37))
    if tag in coat:
        mid=dict(Coat=193,Cuff=199,Collar=166,Edge=205,Sleeve=201)[tag]
        lift=5 if tag in ['Cuff','Edge','Collar'] else 0
        return colour([202,198,188],lift+grain(mid,57,38)*np.clip((l-84)/55,.10,1))
    if tag in ('Shirt','Fold'):return colour([225,223,218],grain(221 if tag=='Shirt' else 210,41,27))
    if tag=='Button':return np.full_like(raw,103)
    if tag in ('Sash','Tie'):
        v=grain(63 if tag=='Sash' else 66,22,18)*np.clip((r-g)/100,.16,1)
        return colour([103,103,103],v)
    if tag in pants:return colour([66,69,79],.72*grain(106,45,31))
    if tag in ('Sole','Strap'):
        return colour([66,43,29] if tag=='Sole' else [86,54,34],.72*grain(39,44,32))
    raise ValueError(tag)

def whiskers(tag,xyz,raw,l,d):
    z=xyz[:,2]
    r,g,b=raw.T
    # Follow the individual hairs across the sculpted patches, down to the last flyaways.
    white=np.clip((54-(r-b))/42,0,1)*np.clip((l-79)/52,0,1)
    if tag=='Neck':white*=np.clip((z-1469)/9,0,1)
    gray=np.clip((l-d-199)*.88,-55,34)+np.clip(1.12*d,-35,35)
    rgb=np.array([220,218,210],'f')+gray[:,None]
    return rgb,white

def placket(a,face,xyz,lum,detail):
    tags=a['tags']
    # Meshy painted buttons between the raised ones. Borrow clean linen from the back panel.
    x,y,z=xyz.transpose(2,0,1)
    panel=(tags=='Coat')[face]&(y<-62)&(abs(x)<170)
    ids=np.nonzero((tags=='Coat')[face]&(y>91)&(abs(x)<125)&(z<1390)&(z>832))
    clean=np.stack((x[ids],z[ids]),1)
    source=cKDTree(clean)
    target=np.nonzero(panel&(abs(x)<130)&(z<1400))
    dx,dz=x[target],z[target]
    alt=np.stack([np.sign(dx)*(abs(dx)-50),np.clip(dz,835,1388)],1)
    shift=source.query(alt)[1]
    near=tuple(k[shift] for k in ids)
    mix=np.clip((abs(dx)-104)/17,0,1)
    for field in [lum,detail]:
        field[target]=field[target]*mix+field[near]*(1-mix)
    # Modelled disk and bevel share one dye. Use a round edge even on the octagonal rim.
    tri=a['positions'][tags=='Button'].reshape(-1,8,3,3)*1000
    rims=[]
    for group in tri:
        points,count=np.unique(group.reshape(-1,3),axis=0,return_counts=True)
        assert sorted(count)==[2]*8+[8]
        rims.append(points[count==2])
    center=np.mean(rims,1)
    assert np.allclose(np.linalg.norm(rims-center[:,None],axis=-1),12,atol=1.6)
    ids=np.nonzero(panel|(tags=='Button')[face])
    distance=cKDTree(center).query(xyz[ids])[0]
    pick=distance<12.7
    return tuple(k[pick] for k in ids),distance[pick]

def compose(part):
    head=part=='head'
    stem='mep_head' if head else 'mep'
    size=1024 if head else 2048
    job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs'][part]
    assert job['status']=='SUCCEEDED'
    def load(kind):
        info=job['downloads']['texture_urls_0_'+kind]
        path=P/info['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']
        im=Image.open(path)
        n=2048 if kind=='roughness' else 4096
        assert im.size==(n,n)
        return im
    uv=gutter_fill.uv_triangles(work/f'{part}.glb')
    a=np.load(work/f'{part}_uv.npz')
    tags=a['tags']
    face,xyz,inside=sample(part,4096)
    rgb=np.array(load('base_color').convert('RGB'),'f')
    lum=rgb@np.array([.24,.66,.1],'f')
    detail=lum-gaussian_filter(lum,3)
    codes=np.array([lookup[k] for k in tags],dtype='uint8')[face]
    channels=[wrap,hair,skin] if head else [accent,coat,pants,skin]
    masks=[np.isin(tags,group)[face].astype('uint8')*(78 if group==skin else 255) for group in channels]
    if not head:buttons,radius=placket(a,face,xyz,lum,detail)
    for tag in np.unique(tags):
        ids=np.flatnonzero((tags==tag)[face])
        for start in range(0,len(ids),300000):
            m=np.unravel_index(ids[start:start+300000],face.shape)
            coords=xyz[m]
            base=rgb[m]
            l,d=lum[m],detail[m]
            if head and tag in hair+skin+['Lip']:
                rgb1,w=whiskers(tag,coords,base,l,d)
                skin_tag='Face' if tag in hair else tag
                rgb0=grade(skin_tag,coords,base,l,d)
                rgb[m]=rgb0*(1-w[:,None])+rgb1*w[:,None]
                masks[1][m]=byte(255*w)
                masks[2][m]=byte((0 if tag=='Lip' else 78)*(1-w))
                codes[m]=np.where(w>.5,2,lookup[skin_tag])
            elif tag in ('Shirt','Neckline','Fold'):
                x,y,z=coords.T
                throat=(abs(x)<(z-1274)*.33)&(z>1274)
                rgb[m]=np.where(throat[:,None],grade('Neckline',coords,base,l,d),
                                grade('Fold' if tag=='Fold' else 'Shirt',coords,base,l,d))
                masks[3][m]=throat*78
                codes[m]=np.where(throat,1,8)
            else:rgb[m]=grade(tag,coords,base,l,d)
    if not head:
        # A rolled edge in the same dye around each cloth-covered button.
        welt=np.exp(-((radius-10.7)/.78)**2)
        rgb[buttons]=(105-19*welt)[:,None]
        masks[0][buttons]=255
        masks[1][buttons]=0
    assert np.isfinite(rgb).all()
    base=Image.fromarray(byte(rgb)).resize((size,size),Image.Resampling.LANCZOS)
    base=base.filter(ImageFilter.UnsharpMask(radius=1,percent=33,threshold=3))
    del xyz,rgb,inside,lum,detail
    mask=np.stack([np.asarray(Image.fromarray(b).resize((1024,1024),Image.Resampling.BOX)) for b in masks],2)
    face,xyz,inside=sample(part,1024)
    code=codes[2::4,2::4]
    covered=gutter_fill.coverage(uv,1024,1024)
    Image.fromarray(code*covered).save(out/f'{stem}_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    spec[code==6]=.35
    roughness=classes.roughness_map(code,rough,1)
    roughness[code==8]=np.clip(roughness[code==8]+.08,.81,.85)
    roughness[code==11]=np.clip(roughness[code==11]-.05,.60,.71)
    orm=byte(255*np.stack((spec,roughness,np.zeros_like(spec)),2))
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0:n[:,:,1]*=-1
    gain=np.select([code==1,code==6,code==2,code==11],[.13,0,.26,.28],.22)
    gain[np.isin(tags,['Face','Neck','Lash','Lip','Button'])[face]]=.05
    n[:,:,:2]*=gain[:,:,None]
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    if not head:
        # Rounded rim in tangent space. The surface height is in metres.
        relief=np.zeros((4096,4096),'f')
        relief[buttons]=.0029*(1-(radius/12.7)**2)-.0006*welt
        dy,dx=np.gradient(np.asarray(Image.fromarray(relief).resize((1024,1024),Image.Resampling.LANCZOS)))
        density=json.loads((P/'review/s3/body_before.json').read_text())['materials'][0]['median_px_m']/2
        n[:,:,:2]+=density*np.stack((-dx,dy),2)
    normal=byte(127.5+127.5*n/np.linalg.norm(n,axis=2,keepdims=True))
    for name,mapdata in [('basecolor',np.asarray(base)),('normal',normal),('orm',orm),('region_mask',mask)]:
        surface=covered if len(mapdata)==1024 else gutter_fill.coverage(uv,size,size)
        padded=gutter_fill.pad(mapdata,surface)
        Image.fromarray(padded).save(out/f'{stem}_{name}.png')
    print(part,len(tags),'triangles, normal correlation',correlation,'to',normal_map_convention.measure(normal),flush=True)

if __name__=='__main__':
    for name in sys.argv[1:] or ['head','body']:compose(name)
