"""Shade the fitted skin and hair on the two accepted UV sets. Object coordinates are millimetres."""
from grade import P,work,data,edge,band,ramp01,scale,sat,nd,np,Image,sample,raw,gf,LUMA,unit
from review import bust

def sample_normals(pos,faces):
    # Interpolate through each triangle so a blended portrait never leaves a faceted border.
    corners=data['v'][data['tri']]*1000
    dual=np.linalg.pinv(corners[:,1:]-corners[:,:1])
    uv=np.einsum('ij,ijk->ik',pos-corners[faces,0],dual[faces])
    return unit(np.einsum('ij,ijk->ik',np.c_[1-uv.sum(1),uv],data['normals'][faces]))


root=P/'textures/graded'
stage=work/'s5'
paint=P/'textures/s5'

def guide(view,p,n,locks=False):
    """Sample only the visible side of the HD portrait, suppressing the silhouette."""
    a,s,u,top,e,r=bust[view]
    a,e,r=np.radians([a,e,r])
    eye=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    right=unit(np.cross([0,0,1],eye))
    up=np.cross(eye,right)
    right,up=right*np.cos(r)+up*np.sin(r),up*np.cos(r)-right*np.sin(r)
    shift=(627-u)/s
    center=[shift*np.cos(a),shift*np.sin(a),1700-(627-top)/(s*np.cos(e))]
    x,y=((p-center)@np.stack([right,up],1)).T
    xy=[627-y*s,627+x*s]
    def fetch(a):return nd.map_coordinates(a,xy,order=1,mode='constant')
    pic=Image.open(next((P/'references_hd').glob(f'{view:02}_*.png'))).convert('RGBA')
    r,g,b,alpha=np.array(pic,'f').transpose(2,0,1)
    valid=alpha>240
    lum=.31*r+.59*g+.10*b
    if locks:
        valid&=(r-b>33)&(g-b>24)&(r-g<49)&(lum>68)
    else:
        valid&=(r-g>21)&(r-g<92)&(g-b>6)&(g-b<48)&(g>75)
    valid=valid.astype('f')
    def avg(size):
        k=nd.gaussian_filter(valid,size)
        return nd.gaussian_filter(lum*valid,size)/k.clip(.03),k
    fine,cov=avg(1.05)
    middle,_=avg(5.5)
    broad,support=avg(21)
    weight=ramp01(n@eye,.26,.78)**2*ramp01(fetch(cov),.68,.98)*ramp01(fetch(support),.38,.83)
    weight*=ramp01(fetch(nd.distance_transform_edt(alpha>230)),4,18)
    if locks:
        value=.79*(middle-broad)+.86*(fine-middle)+.39*(lum-fine)
    else:
        value=.20*(middle-broad)+.55*(fine-middle)+.34*(lum-fine)
    return fetch(value).clip(-38,32),weight

def opening(xyz):
    x,y,z=xyz.transpose(2,0,1)
    radius=np.interp(z,[1300,1350,1390,1440],[0,8,15,19])
    return ramp01(radius-abs(x),-1,1)*ramp01(z,1299,1310)*ramp01(-y,43,65)

def pigment(p,n,labels,source,clean,ao,cavity,curve,pores,head):
    x,y,z=p.T
    u=abs(x)
    def tag(names):return np.isin(labels,names.split())
    seam=edge('Neck','Shirt Collar Binding').query(p,distance_upper_bound=20)[0]
    fade=ramp01(seam,1,16)
    # Shared fields at the throat, from the little opening to the jaw.
    front=ramp01(-y,9,65)
    throat=front*ramp01(u,65,41)
    # Blend side and jaw pigment in bind space through the change of tag.
    neck=ramp01(z,1504,1480)*ramp01(y,-119,-91)*ramp01(u,74,60)
    if not head:neck=tag('Shirt Collar Binding').astype(float)
    cord=u-9-.34*(z-1381)
    tendon=throat*band(z,1432,57)
    notch=band(z,1378+.38*u,5)
    collar=throat*ramp01(u,1,10)
    light=collar*(13*notch-10*band(z,1387+.38*u,6))
    light+=tendon*(13*band(cord,0,6)-10*band(cord,10,8)-7*band(cord,-9,6))
    light-=throat*(17*band(x,0,11)*band(z,1376,8)+8*band(x,0,6)*band(z,1342,31))
    light+=throat*(10*band(x,0,10)*band(z,1433,12)-8*band(x,0,14)*band(z,1420,6))
    light+=neck*(25-6*ramp01(u,23,56)-10*band(z,1487,19))
    warm=np.zeros_like(z)
    cool=neck*(.10+.76*ramp01(u,18,53)+.53*band(z,1482,26))
    ao=ao*fade+(.14+.24*ramp01(u,18,43))*(1-fade)
    cavity*=fade
    light+=curve*fade*46
    strength=clean*fade
    spec=.225+.052*tendon*band(cord,0,11)
    rough=.743-.05*tendon
    if head:
        # Keep the level brow and avoid importing the old facial hair.
        plane=tag('Face Brow')*ramp01(-y,48,88)
        def feature(a,b,h,w):return plane*band(u,a,h)*band(z,b,w)
        cheek=feature(36,1563+.21*(u-31),21,16)
        nose=feature(0,1557,14,10)
        bridge=feature(0,1572,7,23)
        socket=feature(28,1587,21,10)
        lips=tag('Lip')
        ear=tag('Ear')
        warm+=.22*cheek+.58*nose+.76*ear+.34*lips
        cool+=.43*feature(55,1607,12,25)+.38*feature(45,1541+.47*(u-38),17,14)
        # Recessed lid and tear duct, nose wings, philtrum and lip corners.
        light+=feature(37,1573+.20*(u-32),19,9)*15+bridge*11+feature(0,1614,38,19)*10
        light-=feature(45,1541+.46*(u-38),14,11)*10+feature(58,1609,12,23)*6
        light+=feature(0,1505,24,16)*16+feature(0,1543,24,9)*6
        light-=feature(15,1556,4,8)*14+feature(9,1551,4,2.7)*11+feature(0,1543,3.8,7)*7
        light-=feature(23,1527,5,4)*17+feature(0,1516,14,4)*16
        light-=feature(16-.41*(z-1550),1545,3.7,10)*6
        light+=11*socket-12*feature(28,1595-.024*(u-28)**2,15,1.8)-10*feature(15,1587,4,7)
        light+=6*feature(31,1582+.016*(u-29)**2,13,2.1)
        light+=lips*(7*band(z,1524,2.5)-10*band(z,1528,1.35))
        light+=ear*(9+6*ramp01(u,65,73))
        # Fade out the displaced eyelids and beard shadow in both sources.
        clean_plane=tag('Face')*ramp01(z,1542,1556)*(1-ramp01(z,1579,1584)*ramp01(z,1611,1602))
        clean_plane*=1-band(u,0,19)*band(z,1557,38)
        clean_plane*=ramp01(z,1641,1622)
        value,weight=guide(6,p,n)
        side=p.copy()
        side[:,0]=-u
        normal=n.copy()
        normal[:,0]=-np.sign(x)*normal[:,0]
        value2,weight2=guide(10,side,normal)
        light+=1.3*clean_plane*(weight*value+weight2*value2)/np.maximum(weight+weight2,1)
        ao*=np.where(ear,.66,.97)*(1-.68*socket)
        cavity*=np.where(ear,.62,.94)*(1-.71*socket)
        strength*=.44*clean_plane+.46*ear+.41*neck
        gloss=.092*cheek+.16*nose+.08*bridge+.073*feature(0,1617,42,19)
        spec+=gloss
        rough-=gloss*.79
        spec[lips]=.51
        rough[lips]=.406
        base=[195,123,97]
        grain=6.2-2.55*neck-3.1*lips
    else:
        hand=tag('Hand Nail')
        warm+=hand*(.19+.45*ramp01(z,867,798))
        rig=np.load(work/'motion.npz')
        for name,(a,b,c) in zip(rig['names'],rig['h']*1000):
            if name.split()[-1][:-1] not in ('Thumb','Index','Middle','Ring','Pinky'):continue
            radius=15 if name.endswith('1') else 10
            k=band(x[hand],a,radius)*band(y[hand],b,radius)
            warm[hand]+=1.03*k*band(z[hand],c,radius)
            light[hand]+=k*(12*band(z[hand],c,radius*.68)-14*band(z[hand],c-6,3))
        light+=hand*(6*band(z,896,41)-7*band(z,953,8))
        strength*=hand*ramp01(z,968,931)*.54
        base=[205,129,103]
        grain=2.85
    shade=((1-.5*ao)*(1-.35*cavity)).clip(.47,1)
    light+=pores*grain*(.23+.77*fade)
    delta=light[:,None]*[1,.98,.89]+warm[:,None]*[11,-6,-3]+cool[:,None]*[-12,-7,0]
    delta+=strength[:,None]*(source-base).clip(-24,22)*.70
    # Less yellow in open skin. Retain the old colour at the narrow shirt border.
    delta+=[2,-4,9]
    delta+=neck[:,None]*[10,3,-7]
    if head:
        delta+=cheek[:,None]*[-2,5,-2]
        delta+=plane[:,None]*[1,2,-1]
    return delta,shade,spec*shade,rough,fade

def locks(p,n,base,ao,cavity):
    x,y,z=p.T
    a,wa=guide(6,p,n,True)
    b,wb=guide(9,p,n,True)
    side=p.copy()
    side[:,0]=-abs(x)
    normal=n.copy()
    normal[:,0]=-np.sign(x)*normal[:,0]
    c,wc=guide(10,side,normal,True)
    hd=(a*wa+b*wb+c*wc)/np.maximum(.68,wa+wb+wc)
    root=edge('Face Neck Ear','Hair').query(p,distance_upper_bound=27)[0]
    line=band(root,0,9)
    nape=band(z,1528,34)*ramp01(y,-40,26)
    luma=base@LUMA
    light=luma+.60*hd*(1-line)+.04*(luma-130)-6*line-8*nape
    # Let the lock ridges catch the light above the occluded roots.
    light+=ramp01(z,1515,1570)*ramp01(z,1654,1608)*ramp01(abs(x),41,56)*13
    light*=((1-.6*ao)*(1-.21*cavity)).clip(.4,1)
    return base*(light.clip(37,189)/np.maximum(luma,25))[:,None],hd

def paint_part(part):
    head=part=='head'
    n=1024 if head else 2048
    face,xyz,inside=sample(part,n)
    d=np.load(work/f'{part}_uv.npz')
    t=d['which'][face]
    names,ids=np.unique(data['tag'],return_inverse=True)
    label=ids[t]
    def tagged(words):return np.isin(names,words.split())[label]
    def read(kind):return np.array(Image.open(root/f'{part}_{kind}.png'),'f')
    color=read('basecolor')
    dye=read('mask')
    skin=tagged('Face Neck Ear Hand Nail Brow Lip Hair')&(dye[:,:,1]<230)
    hair=(dye[:,:,1]>0)&~tagged('Brow')
    if not head:
        gap=opening(xyz)*tagged('Shirt Collar Binding')
        skin|=gap>0
    ao,short,curvature=np.load(stage/f'{part}_relief.npy').transpose(2,0,1)
    ao=1-nd.gaussian_filter(ao,1.65)
    curve=(nd.gaussian_filter(curvature,2.8)-.51).clip(-.10,.10)
    cavity=(1-nd.gaussian_filter(short,1.06)+1.5*np.maximum(0,-curve-.01)).clip(0,1)
    rng=np.random.default_rng(3625+head)
    h=nd.gaussian_filter(rng.standard_normal((n*2,n*2),dtype='f'),.89).reshape(n,2,n,2).mean((1,3))
    h-=nd.gaussian_filter(h,1.52)
    pore=(h/h.std()).clip(-2.2,2.2)
    height=np.zeros((n,n),'f')
    spec=np.zeros_like(height)
    rough=np.array(Image.fromarray(scale(read('orm')[:,:,1])).resize((n,n)),'f')/255
    def down(kind):
        im=Image.fromarray(raw(part,kind))
        return np.asarray(im.resize((n,n),Image.Resampling.LANCZOS),'f')
    source=down('base_color')
    r,g,b=source.transpose(2,0,1)
    clean=ramp01(r,122,166)*ramp01(g,81,120)*ramp01(r-g,84,59)*ramp01(g-b,4,11)*ramp01(g-b,48,31)
    clean*=ramp01(nd.minimum_filter(g,13),64,107)*ramp01(nd.distance_transform_edt(inside),1,6)
    relief=down('normal')[:,:,:2]-127.5
    relief[:,:,1]*=-1
    relief*=np.minimum(1,11/np.maximum(np.linalg.norm(relief,axis=2),.1))[...,None]
    strength=np.zeros_like(height)
    if head:
        normals=sample_normals(xyz[skin],t[skin])
    else:normals=None
    # Keep the upper eyelid, nose tip and brow from the accepted face.
    old=color.copy()
    delta,shade,spec[skin],rough[skin],fade=pigment(xyz[skin],normals,names[label[skin]],
        source[skin],clean[skin],ao[skin],cavity[skin],curve[skin],pore[skin],head)
    weight=np.ones(len(delta)) if head else np.where(tagged('Hand Nail')[skin],1.,gap[skin])
    color[skin]+=weight[:,None]*((color[skin]+delta)*shade[:,None]-color[skin])
    height[skin]=pore[skin]*fade
    strength[skin]=.74*clean[skin]*fade
    if head:
        x,y,z=xyz[skin].T
        u=abs(x)
        hairline=edge('Face Neck Ear','Hair').query(xyz[skin],distance_upper_bound=24)[0]
        strand=band(hairline,0,7)*ramp01(-y,14,45)*ramp01(z,1598,1629)
        color[skin]-=strand[:,None]*[19,21,17]
        strength[skin]*=1-.93*band(z,1589,18)*ramp01(-y,56,89)
        lid=tagged('Eye Iris Pupil Limbus')
        spec[lid]=.88
        rough[lid]=.215
        lock,hd=locks(xyz[hair],sample_normals(xyz[hair],t[hair]),old[hair],ao[hair],cavity[hair])
        tint=ramp01(dye[hair,1],14,238)
        color[hair]+=(lock-color[hair])*tint[:,None]
        height[hair]=.108*hd
        spec[hair]=.09+.085*ramp01(color[hair,1],76,145)
        rough[hair]=.76-.12*ramp01(color[hair,1],92,148)
    else:
        metal=tagged('Brass Steel')
        leather=tagged('Belt Leather Hanger Boot Sole Turn Shoe Lace')|((xyz[:,:,2]<535)&tagged('Binding'))
        hose=tagged('Trousers')
        wool=(dye[:,:,0]>128)&~skin
        linen=~(leather|metal|hose|wool|skin)
        fabric=linen|wool|hose
        d=((1-.40*ao)*(1-.19*cavity)).clip(.47,1)
        color[fabric]*=d[fabric,None]
        color[linen]*=1.033
        knitted=tagged('Skirt')&nd.binary_erosion(wool,iterations=3)
        color[knitted]+=.078*(nd.gaussian_filter(old,(2,2,0))[knitted]-old[knitted])
        color[leather]*=(1-.21*ao[leather]-.13*cavity[leather])[:,None]
        # Soft folds follow the original paint. Keep the fine warp and weft
        # out of the diffuse trousers and the wool's existing colour grain.
        y,x,z=xyz.transpose(2,0,1)
        lum=source@LUMA.astype('f')
        form=(nd.gaussian_filter(lum,7)-nd.gaussian_filter(lum,29)).clip(-14,14)
        k=tagged('Sleeve')
        color[k]+=(.72*form[k]+3.7*np.sin(.087*z[k]+.028*y[k])*band(z[k],1100,100))[:,None]
        color[hose]+=(.59*form[hose]+2.5*np.sin(.078*z[hose]+.026*y[hose])*band(z[hose],701,101))[:,None]
        spec[leather]=.124
        spec[metal]=.34
        rough[metal]=.49
        j,i=np.indices((n,n),dtype='f')
        linen_h=.80*np.sin(i*1.04+.26*np.sin(j*.33))+.66*np.cos(j*.97+.27*np.sin(i*.25))
        height[linen]=linen_h[linen]+.16*pore[linen]
        height[hose]=(.87*np.sin(i*.83+j*.56)+.47*np.cos(j-.25*i)+.24*pore)[hose]
        height[wool]=(.70*pore+.35*linen_h)[wool]
        light=old@LUMA.astype('f')
        height[leather]=(.10*(light-nd.gaussian_filter(light,1.24)).clip(-9,9)+.85*pore)[leather]
        rough[leather]+=.03*height[leather]
        rough[fabric]+=.025*height[fabric]
        strength[skin]*=weight
    rough[skin]+=.034*pore[skin]+.047*(1-shade)
    spec[skin]*=(1-.11*pore[skin])
    def shrink(a):
        if head:return a
        return a.reshape(1024,2,1024,2,*a.shape[2:]).mean((1,3))
    mr=scale(shrink(np.stack((spec,rough,np.zeros_like(spec)),2))*255)
    norm=read('normal')
    dy,dx=np.gradient(shrink(height))
    ok=nd.binary_erosion(shrink(inside.astype('f'))>.99)
    slope=shrink(strength[:,:,None]*relief)
    power=shrink(np.select([skin,hair],[5.65 if head else 8.5,3.5],5.6))
    xy=norm[:,:,:2]-127.5
    xy+=ok[:,:,None]*(slope+np.stack([-dx,dy],2)*power[:,:,None])
    norm[:,:,:2]=127.5+xy
    norm[:,:,2]=127.5+np.sqrt(np.maximum(0,127.5**2-(xy**2).sum(2)))
    for kind,img in [('basecolor',color),('normal',norm),('orm',mr)]:
        assert np.isfinite(img).all()
        _,_,covered=sample(part,len(img))
        Image.fromarray(gf.pad(scale(img),covered)).save((stage/'primer' if kind=='basecolor' else paint)/f'{part}_{kind}.png')
    print(part,'saved',flush=True)

if __name__=='__main__':
    import sys
    paint.mkdir(exist_ok=True)
    (stage/'primer').mkdir(exist_ok=True)
    (P/'review/s5').mkdir(exist_ok=True)
    for part in sys.argv[1:] or ['head','body']:paint_part(part)
