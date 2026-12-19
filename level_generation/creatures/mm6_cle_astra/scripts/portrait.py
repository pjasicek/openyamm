"""Pigment tied to the accepted bind, including the whorl and temple fields from mesh.flow."""
import numpy as np
from numpy import exp,sin,cos
from scipy import ndimage as nd
from PIL import Image
from functools import lru_cache
from texels import P
from cameras import bust

def sat(x):return np.clip(x,0,1)
def mix(a,b,w):return a+(b-a)*sat(w)[:,None]
skin=np.array([197.,145.,111.],dtype='f')
noise=np.random.default_rng(763).standard_normal((73,73,73),dtype='f')
def grit(x,y,z,scale):
    return nd.map_coordinates(noise,[x*scale,y*scale,z*scale],mode='grid-wrap',order=1)

@lru_cache(None)
def hair_source(i):
    im=np.asarray(Image.open(next((P/'references_hd').glob(f'{i:02}*.png'))).convert('RGBA'),'f')
    red,g,b,alpha=im.transpose(2,0,1)
    valid=(alpha>200)&(g<162)&(red>1.205*g)&(g>1.26*b)
    lum=.3*red+.6*g+.1*b
    # Retain soft highlights inside locks. Discard background, ears and forehead.
    weight=nd.gaussian_filter(valid.astype('f'),12)
    level=nd.gaussian_filter(lum,7)
    return (lum-.36*level-70).clip(-64,105),sat((weight-.61)*3.1)**2

def hair(x,y,z,lum,detail,distance):
    # Reproject strand detail in the calibrated cameras, weighted by scalp azimuth.
    d=1750-z
    v=y+18
    amount=np.zeros_like(x)
    strokes=np.zeros_like(x)
    for i,cosine in [(6,-v/118),(8,x/87),(9,v/92),(10,-x/87)]:
        pick=cosine>.07
        if not pick.any():continue
        angle,s,c,h,_=bust[i]
        t=np.deg2rad(angle)
        col=c+s*(cos(t)*x[pick]+sin(t)*v[pick])*.964
        row=h+s*(d[pick]+np.where(d[pick]<27,3,0)*sat((27-d[pick])/27))
        ref,usable=hair_source(i)
        weight=cosine[pick]**7*nd.map_coordinates(usable,[row,col],order=1)
        strokes[pick]+=weight*nd.map_coordinates(ref,[row,col],order=1)
        amount[pick]+=weight
    strokes/=amount+.004
    # Curved waves leave a centre part and turn down behind each ear.
    u=abs(x)
    a=.121*np.hypot(u-18,(d-104)*.83)+.025*v+.18*sin(.084*u+.042*d)
    b=.145*(d-.32*v+.004*v*v-12*sin(.035*v+.5))-.014*u
    f=sat((v+92)/60)
    g=sat((v-27)/51)
    w=.17*x+1.23*sin(.037*d+.023*x)+.021*d
    def blend(fn):
        side=(1-f)*fn(a)+f*fn(b)
        return (1-g)*side+g*fn(w)
    crest=blend(cos)
    # Irregular filament spacing, following each sculpted wave and its changing tangent.
    def strand(p):
        t=p+.126*sin(2*p+.074*d+.015*x)+.092*cos(.082*v-.031*d)
        return .39*cos(17*t)+.34*sin(29*t+.1*d)+.38*cos(41*t+sin(7*t))+.29*cos(53*t)
    fibres=blend(strand)
    root=sat(1-distance/10)
    # Avoid crossing incompatible stroke directions in the broad areas of each lock.
    projected=sat(amount*4.8)*sat((distance-2)/10)
    comb=(lum-110).clip(-45,46)*.51+detail*.89
    value=7*crest+fibres*5+strokes*1.07*projected+comb*(.98-.76*projected)-19*root-36*exp(-(u/7)**2)*sat((43-v)/48)
    shade=np.array([143,103,64])+value[:,None]*[1.1,.94,.71]
    return np.maximum(shade,[47,22,12]),fibres

def eyes(x,z):
    dx=abs(x)-29.43
    dz=z-1633.95
    angle=np.arctan2(dz,dx)
    r=np.hypot(dx,dz)
    fleck=sin(21*angle+.7*r)+cos(37*angle-1.6*r)+cos(56*angle+sin(angle*13))
    iris=sat((r-2.14)*2.4)*sat((5.52-r)*1.24)
    blue=np.array([29,32,34])+(iris*(1-.103*dz+.21*fleck))[:,None]*[41,48,54]
    blue=mix(np.array([14,12,10]),blue,(r-2.04)*3)
    white=np.array([162,133,109])-(sat((abs(dx)-7)/8)+sat((dz-1)/5))[:,None]*[41,57,51]
    white-=sat((dz-.10*dx-1)/3)[:,None]*[46,41,38]
    color=mix(blue,white,(r-5.76)*2.5)
    spot=exp(-((x-np.sign(x)*29.43+1.45)**2+(dz-1.30)**2)/.39)
    # Lid occlusion and pink inner canthus soften the bright corners of the sclera.
    color-=sat((dz+1.9+.012*dx**2)/4.2)[:,None]*[36,34,32]
    color-=sat((abs(dx)-6)/9)[:,None]*[22,44,41]
    color-=sat((-dz-1.6+.014*dx**2)/4.3)[:,None]*[22,33,27]
    return color+spot[:,None]*[164,159,153]

def portrait(tag,x,y,z,lum,detail,edge,coverage):
    a=abs(x)
    if tag in ('Pupil','Iris','Eye','Limbus'):return eyes(x,z)
    if tag=='Lash':return np.array([116,77,58])+detail[:,None]*.32
    pore=grit(x,y,z,1.9)
    tint=grit(x,y,z,.17)
    base=skin+((lum-152).clip(-50,54)*.13+.38*detail+7*pore+3.3*tint)[:,None]
    if tag=='Ear':
        concha=exp(-((z-1606)/14)**2-((y+19)/8)**2)
        hollow=exp(-((z-1597)/4)**2-((y+24)/4)**2)
        rim=exp(-((z-1614)/12)**2-((y+12)/4)**2)
        lobe=exp(-((y+21)/9)**2-((z-1587)/7)**2)
        arch=exp(-((np.hypot((y+16)/.68,z-1609)-19)/2.8)**2)
        # Ear also labels the skin bridge to the jaw. Fade the tint before that bridge.
        warm=sat((z-1579)/9)*sat((y+39)/9)*sat((a-64)/6)
        sculpt=concha[:,None]*[-36,-41,-31]+hollow[:,None]*[-59,-56,-45]+rim[:,None]*[15,9,5]
        base+=warm[:,None]*([7,-6,-5]+sculpt+(lobe*11-arch*16)[:,None])
    if tag=='Lip':
        v=z-1565.55-.55*sin(.128*a)-1.0*sat((a-20)/6)
        crease=exp(-(v/.86)**2)
        lip=np.array([164,95,81])+((v<0)*17+sin(2.7*x+1.23*pore)*4+detail*.48)[:,None]
        soft=sat((8-abs(v)-a*.125)/2.8)*sat((24-a)/6)
        return mix(mix(base,lip,.22+.78*soft),np.array([89,43,33]),crease*.85)
    if tag in ('Face','Brow'):
        # Keep the forehead free of any photographic creases or a second set of brows.
        u=(a-29)/15
        shift=z-1632.25-u*1.55
        clear=sat((shift-4)/8)
        base=mix(base,skin+(7*pore+3.5*tint)[:,None],clear)
        nose=exp(-((z-1599)/14)**2-(a/16)**2)
        cheek=exp(-((z-1598)/18)**2-((a-41)/19)**2)
        base+=(cheek+nose)[:,None]*[9,-6,-5]
        base-=exp(-((a-9.15)/4.3)**2-((z-1593.7+.25*(a-9))/1.82)**2-((y+133)/9)**2)[:,None]*[109,90,74]
        rim=abs(shift)-np.where(shift>0,5.25,4.4)*np.sqrt(sat(1-u*u))
        warm=sat(1.45-abs(u))*exp(-((rim-.64)/2.8)**2)
        base-=warm[:,None]*[5,10,9]
        base-=sat(1.47-abs(u))[:,None]*exp(-((rim-3.1)/1.12)**2)[:,None]*[10,12,12]
        base-=exp(-((a-32)/17)**2-((z-1623)/3.7)**2)[:,None]*[5,7,5]
        # A soft lower lid and a change of plane between cheek and mouth.
        low=z-1622.7-.014*(a-28)**2
        lid=exp(-((a-34)/14)**2)*sat((-y-59)/28)
        base+=(lid*(3*exp(-((low-2)/2.5)**2)-6*exp(-(low/1.53)**2)))[:,None]
        fold=a-24+.51*(z-1577)+.008*(z-1577)**2
        cheek_fold=exp(-((z-1579)/16)**2)*sat((-y-80)/13)
        base+=(cheek_fold*(6*exp(-((fold-4)/4)**2)-13*exp(-(fold/3.2)**2)))[:,None]
        bridge=exp(-((a-10)/5)**2-((z-1609)/17)**2)
        wing=exp(-((a-16.5)/2.1)**2-((z-1598)/4.3)**2)
        under=exp(-((z-1591-.21*a)/3.7)**2-(a/16)**4)
        philtrum=exp(-(a/2.5)**2-((z-1581)/7)**2)
        base-=(bridge*.12+wing*.88+under+philtrum*.63)[:,None]*[26,23,20]
        base-=exp(-(a/16)**2-((z-1550)/4.8)**2)[:,None]*[20,16,13]
        # Fade stubble into the cheek and temples. No moustache line.
        jaw=sat((1562+.52*a+.12*(y+96)-z)/24)*sat((-y-21)/40)*sat((z-1525-.004*a*a)/23)
        upper=exp(-((a-12)/13)**2-((z-1575)/5.5)**2)
        shade=np.maximum(jaw,upper*.94)*.62
        base-=shade[:,None]*([8,5,2]+(sat((-pore-.54)*2)*15-1.6*tint)[:,None])
        corner=exp(-((a-21.4)/2.6)**2-((z-1564.1)/1.68)**2)
        base-=corner[:,None]*[38,30,25]
        # Level brow heads and tapered tails.
        axis=1649.05-.33*sat((25-a)/10)-.016*np.maximum(a-40,0)**2
        brow_v=z-axis
        sprout=grit(.32*a,y*.1,brow_v-.20*a,1.67)
        brow=exp(-((brow_v+.38*sprout)/4.3)**2)*sat((a-10)/8)*sat((60-a)/10)*sat((-y-44)/14)
        hairs=sin(4.4*(brow_v-.56*a)+.014*a**2+1.1*sprout)
        base=mix(base,np.array([86,55,33])+(sprout*12+hairs*13)[:,None],brow*1.09)
    if tag in ('Hair','Face','Neck','Ear'):
        pick=(z>1505)&((y>-110)|(z>1650))
        dist=edge.query(np.stack([x[pick],y[pick],z[pick]],1),distance_upper_bound=12)[0]
        ds=np.full_like(x,14)
        ds[pick]=np.minimum(14,dist)
        mask=(tag=='Hair')|(ds<10)
        if mask.any():
            d=ds[mask]
            color,fibre=hair(x[mask],y[mask],z[mask],lum[mask],detail[mask],d)
            signed=d if tag=='Hair' else -d
            u,v,h=a[mask],y[mask],z[mask]
            flyaway=1.65*tint[mask]+2.9*fibre+.77*pore[mask]
            part=sat((20-u)/14)*sat((h-1674)/20)
            # Break up the mirrored V with short, nearly vertical hairs at the part.
            tips=grit(x[mask]-.28*(h-1700)*np.sign(x[mask]),v*.28,h*.16,1.56)
            flyaway=flyaway*(1-part)+part*(3.25*tips+1.6*tint[mask]+pore[mask])
            fade=sat(.61+(signed+flyaway)/8.9)
            # Shorter hairs around the raised ear rim.
            close=sat((u-60)/8)*sat((v+43)/9)*sat((h-1575)/12)
            fade=fade*(1-close)+sat(.26+(signed+.56*flyaway)/5)*close
            coverage[mask]=fade
            base[mask]=mix(base[mask],color,fade)
    return base
