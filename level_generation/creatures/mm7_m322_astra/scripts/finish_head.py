"""Register 06 to the intact front chart. Reconcile copper locks on crown, sides and fall in object space."""
from features import positions,points,cams,master
import numpy as np
from numpy import exp,sin,cos
from scipy import ndimage as nd
from scipy.interpolate import RBFInterpolator
from functools import lru_cache

def smooth(x):
    t=x.clip(0,1)
    return t*t*(3-2*t)
def gauss(r):return exp(-r*r)
def mix(a,b,t):return a+(b-a)*t[:,None]
def at(img,x,y):
    if img.ndim==2:return nd.map_coordinates(img,[y,x],order=1,mode='nearest')
    return np.stack([at(c,x,y) for c in img.transpose(2,0,1)],1)
@lru_cache(None)
def guide(i):
    colour=np.asarray(master(i),'f')[:,:,:3]
    lum=colour@[.35,.49,.16]
    return colour,(lum-nd.gaussian_filter(lum,5)).astype('f')

@lru_cache(None)
def registration():
    # Tie the two canthi, bridge and lip line to their individual model landmarks.
    # Evaluate a small displacement field once instead of a spline per output sample.
    model=positions(6)
    src=np.array(list(model.values()))
    dest=np.array([points[6][k] for k in model])
    y,x=np.mgrid[0:1256:4,0:1256:4]
    delta=RBFInterpolator(src,dest-src,smoothing=160)(np.column_stack([x.ravel(),y.ravel()]))
    return delta.reshape(*x.shape,2).astype('f')

def projected(x,y,z,i):
    az,el,scale,u,v,inv=cams[i]
    a,e=np.radians([az,el])
    t=1750-z
    d=(y+2.76)*np.cos(a)-x*np.sin(a)
    k=scale/(1+inv*(d*np.cos(e)+t*np.sin(e))*.001)
    return u+(x*np.cos(a)+(y+2.76)*np.sin(a))*k, v+130*scale+(t*np.cos(e)-d*np.sin(e)-130)*k

@lru_cache(None)
def diffuse():
    return nd.gaussian_filter(guide(6)[0],(46,46,0))

def features(skin,x,y,z):
    u,v=projected(x,y,z,6)
    du,dv=at(registration(),u/4,v/4).T
    u+=du
    v+=dv
    col,high=guide(6)
    image=at(col,u,v)
    # Keep one set of features. Lift the eye whites out of shadow without using pure white.
    q=abs(x)
    orbit=gauss(((q-30)/19)**2)*gauss(((z-1630)/14)**2)
    brows=gauss(((q-32)/22)**2)*gauss(((z-1646)/10)**2)
    nose=gauss((x/16)**2)*gauss(((z-1594)/8)**2)
    lips=gauss((x/22)**4)*gauss(((z-1569)/11)**4)
    blend=smooth((-y-29)/32)*smooth((1682-z)/17)*smooth((z-1534)/29)
    # Compress broad photographic light without suppressing blush or fine detail.
    ground=at(diffuse(),u,v)
    highpass=at(high,u,v)
    model=skin+(image-ground)*[.5,.51,.5]+.2*highpass[:,None]
    local=np.maximum.reduce([orbit,brows,nose,lips])
    detail=image*[.98,1.015,1.065]+[4,5,6]
    # Feather brow heads and the shadow above them, keeping the outer arch.
    brow_zone=smooth((z-1635)/5)*smooth((1659-z)/6)
    detail=mix(detail,skin,brow_zone*(.23+.40*smooth((27-q)/17)))
    detail+=gauss((z-1638)/6)[:,None]*[12,11,8]
    detail+=gauss((z-1627)/6)[:,None]*np.array([3,5,5])
    model=mix(model,detail,smooth(local*1.22))
    # Restrict projection to the front planes. Fade into the warm colour of the ear and jaw return.
    return mix(skin,model,blend*smooth((59-q)/11))
@lru_cache(None)
def hair_noise():
    return np.random.default_rng(322).standard_normal((300,520),dtype=np.float32)

def locks(raw,x,y,z,residual,fade):
    q=abs(x)
    crown=smooth((z-1565)/90)
    temple=smooth((-y+37)/84)
    front=temple*smooth((z-1605)/55)
    back=smooth((y-68)/45)
    # Sample directional high frequencies. Reject the skin boundary in the references.
    relief=0
    for i,w in [(6,front),(9,back),(10,(1-front)*(1-back))]:
        a,b=projected(-q if i==10 else x,y,z,i)
        base,hp=guide(i)
        r,g,b0=at(base,a,b).T
        valid=smooth((r-42)/25)*smooth((r-g-32)/20)*smooth((132-g)/40)
        relief+=w*at(hp,a,b).clip(-19,19)*valid*smooth((z-1345)/50 if i==10 else np.ones_like(z))
    # Longitudinal strand coordinates turn over the temples and ease into the main fall.
    strand=x/(1+.08*sin(.013*(z-1240)))+1.6*sin(.028*z+.026*x)+.06*(y-120)
    sweep=z+.008*x*x+.30*y+3*sin(.049*x+.027*y)
    def fibres(t):
        return (.075*cos(.232*t)+.035*sin(.621*t+1)+.04*cos(1.33*t)+
                .041*sin(2.46*t+.9*cos(.7*t))+.031*sin(4.62*t+.2*cos(.6*t)))
    roll=smooth((z-1540)/125)*smooth((102-y)/75)
    wave=fibres(strand)*(1-roll)+fibres(sweep)*roll
    wave+=.047*sin(strand*3.1+sin(.044*z))*(1-roll)
    part=front*gauss(x/2.1)
    tone=(raw[:,0]*.63+raw[:,1]*.37)
    good=smooth((raw[:,0]-raw[:,1]-19)/26)
    lustre=1+.1*crown+.12*gauss((z-1450)/77)-.15*smooth((1390-z)/155)
    lustre+=.08*gauss((q-41)/13)*front-.22*part-.13*(1-back)*(1-crown)*smooth((y-5)/38)
    temple_root=smooth((z-1565)/90)*smooth((1668-z)/22)*smooth((55-y)/50)
    # Follow the same locks over every chart boundary. Vary their spacing, width
    # and reflectance along the length instead of fading to parallel lines below 1.35 m.
    fall=1-smooth((z-1490)/165)
    t=strand+2.7*sin(.043*x+.016*z)+1.2*sin(.11*x-.036*z+.032*y)
    grain=hair_noise()
    fine=at(grain,218+t*1.03,(z-1060)*.09+.025*y)
    middle=at(grain,220+t*.39,(z-1060)*.034+.04*x)
    wide=at(grain,260+t*.13,(z-1060)*.014-.03*x)
    wave=wave*(1-.54*fall)+fall*(.081*fine+.075*middle+.054*wide+.51*fibres(t))
    trust=good*fade*smooth((z-1250)/310)
    root_detail=smooth((z-1605)/82)
    light=lustre+.75*wave+trust*(.0011*(tone-133)+(.008-.006*fall)*residual)+.006*relief*root_detail
    light-=.14*temple_root+.07*(1-crown)*gauss((q-75)/9)
    light-=.15*(1-crown)*smooth((103-y)/31)
    light+=.04*gauss((q-44)/12)*crown
    light-=.1*gauss((q-8)/4)*front
    return light[:,None]*[158,73,48]+(light-1)[:,None]*[0,14,12]
