"""Shade the fitted skin and hair on the two accepted UV sets. Object coordinates are millimetres."""
from grade import P,work,data,edge,band,ramp01,scale,sat,nd,np,Image,sample,raw,gf,LUMA,unit
from cameras import bust

def sample_normals(pos,faces):
    # Interpolate through each triangle so a blended portrait never leaves a faceted border.
    corners=data['v'][data['tri']]*1000
    dual=np.linalg.pinv(corners[:,1:]-corners[:,:1])
    uv=np.einsum('ij,ijk->ik',pos-corners[faces,0],dual[faces])
    return unit(np.einsum('ij,ijk->ik',np.c_[1-uv.sum(1),uv],data['normals'][faces]))
import json

root=P/'textures/final'
stage=work/'s5'
paint=P/'textures/s5'

def guide(view,p,n,locks=False):
    """Sample only the visible side of the HD portrait, suppressing the silhouette."""
    a,e,u,s,v,r,d=bust[view]
    a,e,r=np.radians([a,e,r])
    eye=np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
    right=unit(np.cross([0,0,1],eye))
    up=np.cross(eye,right)
    right,up=right*np.cos(r)+up*np.sin(r),up*np.cos(r)-right*np.sin(r)
    x,y,z=((p-[0,0,1630])@np.stack([right,up,eye],1)).T
    factor=s/(1-z*d/10000)
    xy=[v-y*factor,u+x*factor]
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

def pigment(p,n,labels,source,clean,ao,cavity,curve,pores,head):
    x,y,z=p.T
    u=abs(x)
    def tag(names):return np.isin(labels,names.split())
    # The throat crosses two charts and two material sets. A single field also
    # runs under the jaw. Chart-specific relief fades into it at the joins.
    front=ramp01(-y,10,69)
    throat=front*ramp01(u,72,48)
    neck=tag('Neck Chest')|((z<1553)&tag('Face'))
    seam=edge('Neck','Chest Face Ear').query(p,distance_upper_bound=24)[0]
    fade=ramp01(seam,1,18)
    d=edge('Neck Chest Arm Hand','Vest Trim Band Wrap').query(p,distance_upper_bound=47)[0]
    rim=band(d,0,7.8)
    q=band(z,1473,65)*ramp01(u,80,54)
    collar=1432+.38*u-.0025*u*u+1.2*np.sin(x*.15)
    ridge=throat*ramp01(u,3,18)
    cord=u-11-.33*(z-1433)
    tendon=throat*band(z,1474,52)
    light=ridge*(17*band(z,collar,6)-10*band(z,collar+9,8)-7*band(z,collar-10,7))
    light+=tendon*(13*band(cord,0,7)-9*band(cord,10,9)-6*band(cord,-9,6))
    light+=throat*(9*band(x,0,13)*band(z,1480,12)-10*band(x,0,19)*band(z,1466,6))
    light-=throat*(18*band(x,0,12)*band(z,1431,9)+7*band(x,0,9)*band(z,1367,56))
    light+=throat*band(z,1392,41)*band(u,26,18)*9
    light-=10*band(z,1516,22)*front
    light+=13.5*q-10*rim+6.5*band(z,1528,42)*ramp01(u,77,43)
    light+=tag('Chest')*(6+9*ramp01(z,1420,1360))*ramp01(seam,1,18)
    warm=.23*rim
    cool=q*(.19+.93*ramp01(u,14,55))+.49*band(z,1519,18)
    # A continuous occlusion estimate at the actual shared edge prevents a ring on turns.
    joint=.064+.25*band(z,1528,24)+.20*rim+.075*ramp01(u,26,58)
    ao=ao*fade+joint*(1-fade)
    cavity*=fade
    light+=curve*fade*42
    strength=clean*fade
    spec=.255+.06*tendon*band(cord,0,11)+.04*ridge*band(z,collar,10)
    rough=.747-.06*tendon
    if head:
        # Keep the new brow shape. Sample the portraits only on unbroken skin,
        # outside the eyes, brow, furrow, nostrils, lips and ear outline.
        plane=tag('Face Brow')*ramp01(-y,44,86)
        def feature(a,b,h,w):return plane*band(u,a,h)*band(z,b,w)
        cheek=feature(40,1602+.19*(u-31),23,18)
        nose=feature(0,1591,14,11)
        bridge=feature(0,1612,7,23)
        temple=ramp01(u,41,61)*band(z,1649,40)
        socket=feature(29,1626,25,11)
        lips=tag('Lip')
        warm+=.74*cheek+.73*nose+.81*tag('Ear')*ramp01(u,63,79)+.42*lips
        cool+=.43*temple+.66*feature(43,1581+.36*(u-34),20,12)
        light+=feature(37,1611+.23*(u-33),21,9)*11+bridge*9+feature(0,1661,40,22)*8
        light-=feature(45,1586+.42*(u-38),17,12)*9+feature(59,1655,12,23)*6
        light+=feature(0,1539,19,10)*9+feature(0,1575,24,10)*7
        light-=feature(15,1590,4,8)*10+feature(8,1585,4,2.7)*9+feature(0,1575,3.8,7)*7
        light-=feature(25,1560,5,4)*14+feature(0,1549,15,4)*12
        light-=feature(16-.41*(z-1582),1578,3.7,10)*6
        light+=8*socket-9*feature(30,1634-.020*(u-30)**2,15,1.9)-7*feature(15,1626,4,7)
        light+=4*feature(32,1620+.018*(u-31)**2,13,2.2)
        light+=lips*(6*band(z,1557,2.5)-7*band(z,1562,1.35))
        ear=tag('Ear')
        light+=ear*(9+6*ramp01(u,75,108))
        clean_plane=tag('Face')*ramp01(z,1540,1565)*(1-ramp01(z,1616,1623)*ramp01(z,1657,1646))
        clean_plane*=1-band(u,0,20)*band(z,1591,42)
        clean_plane*=ramp01(z,1695,1670)
        value,weight=guide(6,p,n)
        side=p.copy()
        side[:,0]=-u
        normal=n.copy()
        normal[:,0]*=np.where(x>0,-1,1)
        value2,weight2=guide(10,side,normal)
        light+=clean_plane*(weight*value+weight2*value2)/np.maximum(weight+weight2,1)
        # Existing painted eyes, nostrils and ear creases already contain contact shade.
        ao*=np.where(ear,.52,.62+.16*neck)*(1-.56*socket)*fade+(1-fade)
        cavity*=np.where(ear,.40,.54)*(1-.7*socket)
        strength*=.45*clean_plane+.16*ear
        gloss=.13*cheek+.17*nose+.085*bridge+.095*feature(0,1668,42,19)
        spec+=gloss
        rough-=gloss*.79
        spec[lips]=.52
        rough[lips]=.39
        base=[172,123,102]
        grain=(3.9-1.6*neck-1.5*lips)
    else:
        upper=tag('Arm')
        cap=band(z,1398,48)*band(u,199,57)
        elbow=band(z,1154+.39*(u-311),29)*upper
        warm+=.78*cap+elbow*.94
        cool+=.53*band(z,1274,46)*band(u,174,42)+.47*elbow*ramp01(-y,0,44)
        light+=11*cap-11*band(z,1338+.50*(u-226),21)*band(u,213,50)
        light+=upper*(7*band(z,1249,82)*band(y,-21,35)-7*band(z,1146,9)*band(y,-23,28))
        light+=upper*band(z,1118,46)*(6*band(y,17,14)-5*band(y,-6,9))
        # Locate knuckles on each finger, including the offset thumbs.
        rig=np.load(work/'motion.npz')
        hand=tag('Hand Nail')
        warm+=hand*(.24+.52*ramp01(z,854,789))
        for name,(a,b,c) in zip(rig['names'],rig['h']*1000):
            if name.split()[-1][:-1] not in ('Thumb','Index','Middle','Ring','Pinky'):continue
            radius=16 if name.endswith('1') else 10
            k=band(x[hand],a,radius)*band(y[hand],b,radius)
            warm[hand]+=1.05*k*band(z[hand],c,radius)
            light[hand]+=k*(12*band(z[hand],c,radius*.68)-11*band(z[hand],c-6,3))
        light+=7*hand*band(z,897,43)-5*hand*band(z,939,10)
        spec+=.053*cap+.03*elbow
        rough-=.052*cap
        # Reject the extra cuff, projected studs and the shifted arm band.
        strength*=ramp01(d,10,27)*(.72*upper+.38*hand+.28*tag('Chest'))
        ao*=1-.26*tag('Chest')*fade
        base=np.where(hand[:,None],[200,151,131],[195,150,128])
        grain=2.6
    shade=((1-.48*ao)*(1-.32*cavity)).clip(.52,1)
    light+=pores*grain*(.23+.77*fade)
    delta=light[:,None]*[1,.98,.89]+warm[:,None]*[10,-5,-4]+cool[:,None]*[-12,-7,-1]
    delta+=strength[:,None]*(source-base).clip(-24,22)*.70
    spec*=shade
    return delta,shade,spec,rough,fade

def locks(p,n,labels,base,ao,cavity):
    x,y,z=p.T
    u=abs(x)
    a,wa=guide(6,p,n,True)
    b,wb=guide(9,p,n,True)
    side=p.copy()
    side[:,0]=-u
    normal=n.copy()
    normal[:,0]*=np.where(x>0,-1,1)
    c,wc=guide(10,side,normal,True)
    hd=(a*wa+b*wb+c*wc)/np.maximum(.68,wa+wb+wc)
    tail=np.isin(labels,['Tail','End'])
    # Follow the full fall from knot to tip. Pull the outermost points inward on
    # the reference, so no background or leather can enter the taper.
    tr=np.interp(z,[1284,1320,1407,1498,1595],[5,-4,-8,-7,0])
    tx=x-tr
    fall=tx+.13*(z-1411)*np.sin(.041*tx)*band(z,1411,130)+1.2*np.sin(z*.066+tx*.1)
    q=p.copy()
    q[:,0]=tx*.83-6
    q[:,2]=1590-(1590-z)*.85
    guide_n=np.tile([0.,1.,0.],(len(n),1))
    fall_hd,ok=guide(9,q,guide_n,True)
    hd[tail]=(fall_hd*ok)[tail]
    root=edge('Face Neck Ear','Hair').query(p,distance_upper_bound=27)[0]
    hairline=band(root,0,11)*ramp01(y,28,-6)
    # Broad values at the crown run into the existing brushed-back fine strands.
    wave=x+.12*(z-1710)*np.sin(.046*x)+1.9*np.sin(y*.049+.071*x)
    top=ramp01(z,1683,1740)
    wave=top*(6*np.sin(wave*.48)+3*np.sin(wave*.94))
    wave[tail]=(7*np.sin(.39*fall)+4*np.sin(.67*fall+1.5))[tail]
    shine=6*band(z,1693+.21*u,20)+5*band(z,1468,65)
    fine=(base@LUMA-130).clip(-23,23)
    # Taper the image contribution off near the knot and at the temples.
    hd*=np.where(tail,ramp01(z,1586,1537),1-.76*hairline)
    shade=132+.89*hd+1.15*fine+wave+shine-19*hairline
    shade-=12*band(z,1590,22)*ramp01(y,31,76)
    shade-=tail*(10*ramp01(z,1395,1286)+4*ramp01(y,150,105))
    shade-=np.where(tail,28,47)*ao+np.where(tail,9,19)*cavity
    # Keep bright silver below its plateau without touching the common G mask.
    shade=131+42*np.tanh((shade-131)/42)+.45*np.minimum(shade-112,0)
    return base*(shade.clip(55,177)/np.maximum(base@LUMA,45))[:,None],hd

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
    skin=tagged('Face Neck Ear Chest Arm Hand Nail Brow Lip Hair')&(dye[:,:,1]<230)
    hair=(dye[:,:,1]>0)&~tagged('Brow')&~((xyz[:,:,2]<1655)&(xyz[:,:,1]<-73)&(abs(xyz[:,:,0])<56))
    ao,short,curvature=np.load(stage/f'{part}_relief.npy').transpose(2,0,1)
    ao=1-nd.gaussian_filter(ao,1.65)
    curve=(nd.gaussian_filter(curvature,2.8)-.51).clip(-.10,.10)
    cavity=(1-nd.gaussian_filter(short,1.06)+1.5*np.maximum(0,-curve-.01)).clip(0,1)
    rng=np.random.default_rng(3325+head)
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
        # The sculpted boundary at the back of the ear cuts across the painted fade.
        x,y,z=xyz[skin].T
        joint=edge('Neck Ear','Hair Face').query(xyz[skin],distance_upper_bound=24)[0]
        join=band(joint,0,9)*ramp01(z,1613,1583)*ramp01(y,-78,-42)
        color[skin]+=(np.array([198,146,121])-color[skin])*join[:,None]
        normals=sample_normals(xyz[skin],t[skin])
    else:normals=None
    # Keep the upper eyelid, nose tip and brow from the accepted face.
    old=color.copy()
    delta,shade,spec[skin],rough[skin],fade=pigment(xyz[skin],normals,names[label[skin]],
        source[skin],clean[skin],ao[skin],cavity[skin],curve[skin],pore[skin],head)
    color[skin]=(color[skin]+delta)*shade[:,None]
    height[skin]=pore[skin]*fade
    strength[skin]=.74*clean[skin]*fade
    if head:
        x,y,z=xyz[skin].T
        u=abs(x)
        hairline=edge('Face Neck Ear','Hair').query(xyz[skin],distance_upper_bound=24)[0]
        strand=band(hairline,0,7)*ramp01(-y,14,45)*ramp01(z,1592,1626)
        color[skin]-=strand[:,None]*[19,21,17]
        strength[skin]*=1-.93*band(z,1631,18)*ramp01(-y,56,89)
        lid=tagged('Eye Iris Pupil Limbus')
        spec[lid]=.88
        rough[lid]=.215
        lock,hd=locks(xyz[hair],sample_normals(xyz[hair],t[hair]),names[label[hair]],old[hair],ao[hair],cavity[hair])
        tint=ramp01(dye[hair,1],14,238)
        color[hair]+=(lock-color[hair])*tint[:,None]
        height[hair]=.108*hd
        spec[hair]=.09+.085*ramp01(color[hair,1],76,145)
        rough[hair]=.76-.12*ramp01(color[hair,1],92,148)
    else:
        hose=tagged('Trousers')
        metal=tagged('Brass')
        leather=~(skin|hose|metal)
        color[hose]*=(1-.24*ao[hose]-.15*cavity[hose])[:,None]
        color[leather]*=(1-.14*ao[leather]-.10*cavity[leather])[:,None]
        spec[leather]=.063
        spec[metal]=.34
        rough[metal]=.49
        # A faint crossed thread normal stays independent of the pigment.
        j,i=np.indices((n,n),dtype='f')
        height[hose]=(.78*np.sin(i*1.04+.26*np.sin(j*.33))+.66*np.cos(j*.97+.27*np.sin(i*.25)))[hose]
        lum=old@LUMA.astype('f')
        height[leather]=(.14*(lum-nd.gaussian_filter(lum,1.24)).clip(-14,14)+.28*pore)[leather]
        strength[skin]*=ramp01(edge('Arm Chest Hand','Trim Wrap Vest Band').query(xyz[skin],distance_upper_bound=27)[0],10,25)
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
    power=shrink(np.select([skin,hair],[5.49 if head else 8.3,3.2],5.05))
    xy=norm[:,:,:2]-127.5
    xy+=ok[:,:,None]*(slope+np.stack([-dx,dy],2)*power[:,:,None])
    norm[:,:,:2]=127.5+xy
    norm[:,:,2]=127.5+np.sqrt(np.maximum(0,127.5**2-(xy**2).sum(2)))
    for kind,img in [('basecolor',color),('normal',norm),('orm',mr)]:
        assert np.isfinite(img).all()
        _,_,covered=sample(part,len(img))
        Image.fromarray(gf.pad(scale(img),covered)).save(paint/f'{part}_{kind}.png')
    print(part,'saved',flush=True)

if __name__=='__main__':
    import sys
    paint.mkdir(exist_ok=True)
    (P/'review/s5').mkdir(exist_ok=True)
    for part in sys.argv[1:] or ['head','body']:paint_part(part)
