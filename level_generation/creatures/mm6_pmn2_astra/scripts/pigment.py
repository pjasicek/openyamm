"""Paint in millimetres on the bind surface. Inputs shared across atlas seams."""
from regions import *
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from functools import lru_cache
from cameras import bust
from numpy import exp,sin,cos,hypot,clip
level=json.loads(Path(__file__).with_name('levels.json').read_text())
scratch=P/'work/s3b'
v=data['v']*1000
skin=np.array(level['skin'],'f')
def smooth(t):
    t=clip(t,0,1)
    return t*t*(3-2*t)
def gauss(t):
    return exp(-t*t)
def mix(a,b,x):
    return a+(b-a)*x[...,None]
def tint(base,L):
    return np.array(base,'f')*L[...,None]

@lru_cache(None)
def lines(name):
    if name=='roots':
        ids=np.isin(parts,['Hair','Beard'])
        def edges(tris):
            e=np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),1)
            return set(map(tuple,e))
        a,b=v[sorted(edges(tri[ids])&edges(tri[~ids]))].transpose(1,0,2)
    elif name=='knuckles':
        d=np.load(work/'actions.npz')
        a=np.array([p for k,p in zip(d['names'],d['h']) if any(f in k for f in ['Index','Middle','Ring','Pinky','Thumb'])])*1000
        return cKDTree(a)
    else:
        start,n={'neck':(2428,32),'skirt':(3484,28),'edge':(3004,48)}[name]
        a=v[start:start+n]
        b=np.roll(a,1,axis=0)
    return cKDTree(np.linspace(a,b,45).reshape(-1,3))
def distance(name,x,y,z,cap):
    d,_=lines(name).query(np.stack([x,y,z],1),distance_upper_bound=cap)
    return np.minimum(d,cap).astype('f')

def collar_wool(x,y,z):
    return smooth((distance('neck',x,y,z,14)-5)/9)

@lru_cache(None)
def field(n):
    return np.random.default_rng(n).standard_normal((100,100,100),dtype='f')
def noise(x,y,z,period):
    return nd.map_coordinates(field(int(period*100)),[x/period,y/period,z/period],order=1,mode='grid-wrap')

@lru_cache(None)
def pores():
    face=np.array(Image.open(P/'requests/references/06_head_front.png'),'f')
    red=face[:,:,0]
    return red,clip(red-nd.gaussian_filter(red,5),-22,22)
def front_sample(image,x,z):
    return nd.map_coordinates(image,[33+3.84*(1800-z),630+3.84*x],order=1)

def flesh(tag,x,y,z,grain,raw):
    u=abs(x)
    tone=1+.016*noise(x,y,z,13)+.024*noise(x,y,z,1.3)+.0023*grain
    warm=0*x
    if tag=='Arm':
        a=u+.58*(z-1100)-364
        tone+=.069*cos(.046*a+.018*y)*gauss((z-1170)/158)+.05*sin(.082*a-.032*y)*gauss((z-969)/92)
        tone-=.055*gauss((z-1065-.24*y)/14)*gauss((y+64)/66)
        warm=gauss((z-1060)/50)*smooth((y+55)/65)
    if tag in ('Hand','Nail'):
        warm=gauss(distance('knuckles',x,y,z,28)/14)
        tone+=.025*sin(.42*y-.031*x+.02*z)*gauss((z-705)/55)
    if tag=='Nail':
        return tint(skin+[9,10,12],tone*.98)
    if tag in ('Face','Ear','Brow'):
        # Keep high-frequency pores. Exclude the frown and socket shadows in the draw.
        warm=.56*gauss((u-47)/17)*gauss((z-1652)/16)+.8*gauss(u/16)*gauss((z-1646)/12)
        # Broad form only. The nostril openings and pore detail are separate.
        hollow=.105*gauss((u-48)/18)*gauss((z-1636+.24*(u-48))/13)
        temple=.088*gauss((u-61)/13)*gauss((z-1699)/27)
        wing=.104*gauss((u-17)/6)*gauss((z-1640)/8)
        side=.085*gauss((u-10-.09*(1665-z))/5.8)*gauss((z-1662)/24)
        orbit=.103*gauss((u-32)/19)*gauss((z-1678)/9)
        cheek=.028*gauss((u-38)/17)*gauss((z-1657)/10)
        form=clip(cheek-hollow-temple-wing-side-orbit,-.12,.12)
        tone+=form*smooth((-y-67)/28)
        tone-=.66*gauss((u-10.7)/4.3)*gauss((z-1642+.12*(u-11))/1.65)*smooth((-y-133)/7)
        tone+=.0054*front_sample(pores()[1],x,z)*smooth((-y-88)/17)*smooth((1730-z)/27)
        if tag=='Ear':
            tone+=.0016*clip(raw-181,-64,38)
            warm+=.66
    c=tint(skin,tone)+tint([4,-7,-6],warm)
    if tag=='Neck':
        c=mix(skin,c,smooth((distance('neck',x,y,z,12)-5)/7))
    return c

@lru_cache(None)
def strands(i):
    im=Image.open(next((P/'references_hd').glob(f'{i:02}*.png')))
    back=Image.new('RGB',im.size,(128,)*3)
    back.paste(im,mask=im.getchannel('A'))
    rgb=np.array(back,'f')
    l=rgb@np.array([.2126,.7152,.0722],'f')
    hair=(rgb[:,:,0]<117)&(rgb[:,:,1]<85)
    mask=nd.gaussian_filter(hair.astype('f'),6)
    high=l-nd.gaussian_filter(l,9)
    return clip(high,-25,38)*smooth((mask-.65)/.3)

def comb(x,y,z):
    # Reproject only the short wavelengths. Blend overlapping views in object space.
    depth=y+27
    radius=hypot(x,depth)+.01
    total=0*x
    weights=.08
    for i,(angle,s,c,h,_) in bust.items():
        t=np.deg2rad(angle)
        a,b=float(cos(t)),float(sin(t))
        w=clip((b*x-a*depth)/radius,0,1)**4
        m=w>.015
        total[m]+=w[m]*nd.map_coordinates(strands(i),[h+s*(1800-z[m]),c+s*(a*x[m]+b*depth[m])],order=1)
        weights+=w
    return total/weights

def portrait(tag,x,y,z,raw,grain):
    u=abs(x)
    if tag=='Lip':
        line=z-1617.1+.51*(x/27)**2
        lip=1-.32*gauss(line/.96)-.17*smooth(line/2)-.08*smooth((-line-3)/5)
        c=tint([154,101,80],lip+.003*grain+.015*sin(x*3))
        # Moustache extends past the lip mesh, dropping lower at each corner.
        wisps=sin(x*2.7+.35*z)+.61*sin(4.2*x-.67*z)
        cover=smooth((u+wisps-15)/7)
        cover=np.maximum(cover,smooth((line+.075*u+.42*wisps-.64)/1.9))
        cover=np.maximum(cover,smooth((-line+.25*u-5)/2.8))
        return mix(c,tint(level['hair'],1+.12*wisps+.01*grain),cover),0*x
    if tag in ('Eye','Lash','Iris','Pupil','Limbus'):
        dx=x-np.sign(x)*32.8
        dz=z-1680.05
        r=hypot(dx/np.where(u>32.8,1.72,1.02),dz)
        iris=tint([83,49,32],1+.09*sin(17*np.arctan2(dx,dz))-.17*dz/6)
        iris=mix(np.array([23,15,12]),iris,smooth((hypot(dx,dz)-1.75)/.55))
        iris=mix(iris,np.array([44,27,19]),smooth((r-4.45)/1.1))
        c=mix(iris,np.array([143,119,96]),smooth((r-5.7)/.63))
        c*= (1-.48*smooth((dz+.3)/3)-.31*smooth((abs(dx)-7)/9))[:,None]
        c=mix(c,np.array([255,239,210]),gauss(hypot(dx+1.62,dz-1.1)/.92))
        if tag=='Lash':c=tint([62,35,22],1+.005*grain+.73*smooth(-dz/4))
        return c,0*x
    c=flesh(tag,x,y,z,grain,raw)
    if tag in ('Brow','Face'):
        line=1693.8+1.1*gauss((u-41)/10)-4*smooth((u-48)/13)-1.0*smooth((24-u)/10)
        brow=front_sample(pores()[0],x,z+.29)
        opacity=smooth((u-8)/5)*smooth((64-u)/9)*smooth((9-abs(z-line))/4)*smooth((-y-86)/12)
        opacity*=smooth((164-brow)/94)
        ends=smooth((u-38)/19)+smooth((21-u)/12)
        wisps=sin(u*3.1-z*(.55+.035*u))+.6*sin(5.2*u-z*1.72)
        opacity*=smooth((6.4-2.9*smooth((u-37)/20)-abs(z-line)+ends*wisps)/2.9)
        opacity*=clip(1-ends*(.18+.16*wisps),0,1)
        c=mix(c,tint([54,39,31],.96+clip(grain*.014,-.15,.24)+clip((brow-50)*.006,-.19,.28)),opacity)
    if tag=='Brow':return c,0*x
    h=tag in ('Hair','Beard')
    d=distance('roots',x,y,z,11)
    idx=((d<10)|((z>1545)&(z<1616)&(y>-48))) if not h else np.ones_like(x,bool)
    if not idx.any(): return c,0*x
    a,b,t=x[idx],y[idx],z[idx]
    side=clip(a/83,-1,1)
    rear=clip((b+52)/123,0,1)
    wave=a+.045*t+3.1*sin(.084*t+.065*a+.028*b)+2.1*sin(.156*t-.06*b+.21*a)
    axis=wave*(1-side*side*.41)+side*.62*(b+1.6*sin(t*.091+a*.08))+noise(a,b,t,3.8)*.57
    fibers=sin(axis*3.1)+.67*sin(axis*4.86+.038*t)+.56*sin(axis*1.39)
    depth=d[idx]
    signed=depth if h else -depth
    spread=.85*noise(a,b,t,2.4)+.86*fibers
    fade=smooth((signed+spread+3.95)/7.9)
    fade*=1-.84*gauss((t-1642)/3.2)*gauss((abs(a)-11)/7)*smooth((-b-133)/10)
    # Let individual hairs cross a gently bowed 11 mm transition along the cheek.
    if tag in ('Face','Beard'):
        jawline=smooth((abs(a)-26)/10)*smooth((1659-t)/10)*smooth((t-1616)/10)*smooth((-b-49)/23)
        streaks=sin(3.2*a+1.6*noise(a,b,t,1.45)+np.sign(a)*(.75*t+1.3*sin(.37*a+.19*t)))+.65*sin(4.6*a+.48*t)
        fade+=jawline*(smooth((signed+1.65*streaks+1.9*noise(a,b,t,1.9)+2.6*gauss((abs(a)-50)/11)+5.5)/11)-fade)
    # Let the hair and beard meet bare skin below the lobe on a curve crossing all three tags.
    if tag in ('Beard','Neck','Hair','Ear','Face'):
        edge=-8+.075*(1600-t)+2*sin(t*.146)
        wavefront=smooth((b-edge+3+.5*spread)/7)
        jaw=smooth((-b-32+.2*(t-1611)+spread)/11)*smooth((t-1568+spread)/14)
        under=smooth((1637-t)/15)*smooth((t-1551)/15)*smooth((b+52)/18)*smooth((abs(a)-30)/13)
        fade+=under*(np.maximum(jaw,wavefront)-fade)
        c[idx]=mix(c[idx],tint(skin,1+.012*noise(a,b,t,2.4)),under)
    if tag=='Ear':fade*=smooth((t-1616)/12)
    if tag=='Beard':fade+=(1-fade)*gauss((t-1616)/11)*gauss(a/45)
    shade=comb(a,b,t)*1.12+grain[idx]*.66+clip(raw[idx]-36,-19,21)*.38
    shade+=3.2*fibers+3*sin(wave*.39+.063*b)+2*noise(a,b,t,.8)-9*gauss(depth/5)
    front,right,back,left=level['hair_side']
    scale=(front+(back-front)*rear)*(1-side**2)+side**2*np.where(side>0,right,left)
    col=tint(level['hair'],scale*clip(1+shade/42,.38,2.25))
    col[:,1]+=.78*clip(-side,0,1)
    col[:,2]+=2.14*clip(-side,0,1)
    c[idx]=mix(c[idx],col,fade)
    relief=0*x
    relief[idx]=shade*.0025*fade
    return c,relief
