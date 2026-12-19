"""Wool gathers, leather, twisted waist cords and local ash staff."""
from pigment import *

def scuff(u,y,z):
    toe=gauss((y+158)/43)*gauss((z-58)/35)
    heel=gauss((y-86)/26)*gauss((z-54)/42)
    boot=toe+heel+.72*gauss((z-441)/8)
    t=z-.61*(u-523)+.13*y
    cuff=.68*gauss((t-739)/8)+.82*gauss((t-963)/7)
    return np.where(z>660,cuff,boot)

def garment(tag,x,y,z,raw,grain,ao):
    u=abs(x)
    if tag in ('Hand','Arm','Nail'):
        return flesh(tag,x,y,z,grain,raw),grain*.002
    w=noise(x,y,z,2.1)
    blot=noise(x,y,z,16)
    a=np.arctan2(x,-y-24)
    if tag in level['wool']:
        nap=.019*w+.012*blot+.00155*grain+.007*sin(x*2.7+.9*y+1.6*z+w)*sin(2.1*z-.74*y)
        if tag in ('Mantle','Lining','Collar','Hem'):
            dist=distance('edge',x,y,z,52)
            # Shallow arcs spreading from the V, a long hanging fold either side of the back point.
            top=z-1413-.31*u+.00039*u**2+3*sin(.049*x)
            front=smooth((-y+35)/135)
            pleat=u+.31*(1465-z)+.036*y
            fold=front*(-.122*gauss(top/16)+.043*gauss((top-17)/12)-.065*gauss((top+32)/11))
            fold-=.104*gauss((z-1463)/24)*smooth((208-u)/128)*(.22+.78*front)
            fold+=front*.03*sin(pleat*.052+.4)*gauss((z-1386)/75)
            fold-=.047*gauss(x/11)*front
            drop=u-.31*(1490-z)-36+sin(z*.029)*6
            fold+=(1-front)*(-.065*gauss(drop/37)+.021*gauss((drop-44)/28))
            fold+=.016*sin(.019*z+.04*x+.017*y)
            fold+=.064*gauss((dist-4)/5)-.066*gauss((dist-12)/3)+.014*gauss((dist-16)/2)
            if tag=='Collar':fold*=.46
            if tag=='Lining':fold*=.36
        if tag=='Trousers':
            phi=np.arctan2(u-141,-y-8)
            fold=.021*sin(3*phi+.013*z)
            t=z+.27*(u-137)+.09*y+10*sin(phi*2+.017*z)+.032*x
            fold+=.048*cos(.14*t)*gauss((z-529)/47)-.092*gauss((z-459)/14)
            fold-=.04*smooth((z-665)/80)
        if tag=='Pouch':
            phi=np.arctan2(u-150+.107*(z-970),(-y-152+.14*(z-970))/.62)
            fold=(.063*sin(phi*7+.026*z)+.031*cos(4*phi))*gauss((z-962)/56)
            fold-=.11*gauss((z-963)/11)+.10*gauss((z-862)/17)
        tinting=level['wool'][tag]*(1+clip(.68*nap+.73*fold,-.145,.096))
        col=tint([1,1,1],clip(tinting,58,224))
        if tag=='Collar':
            # Undyed substrate at the joint. The full red mask still dyes the inside of the collar.
            col=mix(skin,col,collar_wool(x,y,z))
        return col,fold*1.4+nap*.69
    if tag=='Rope':
        theta=np.arctan2(u-150,-y-152)
        wrap=np.where((u>112)&(z<995),theta*10+z*.49,.56*z+.23*x-.27*y)
        phase=np.where(z>1025,65*a+.25*z,wrap)
        twist=.135*sin(phase)+.055*cos(phase*2+.7)+.043*sin(phase*4+.27*z)
        return tint([184,127,60],1+twist+.04*w+.004*grain-.16*(1-ao)),twist*.79
    pores=.039*w+.033*blot+.0035*grain+.02*noise(x,y,z,4.2)
    if tag in ('Welt','Skirt','Jerkin'):
        t=z+.15*y+11*cos(3*a+.025*z)+3*sin(.033*x+.017*y)
        fold=(.087*sin(.132*t)+.06*sin(.178*t+.4))*gauss((z-1131)/104)
        fold+=.058*sin(a*7+.004*z)*gauss((z-862)/130)
        dist=distance('skirt',x,y,z,26)
        seam=abs(abs(a)-1.77)*183
        stitch=smooth((sin(113*a)+.3)*2)*gauss((dist-11)/1.48)
        wear=.14*gauss(dist/5)-.185*gauss((dist-12)/2.7)+.35*stitch
        wear+=.12*gauss((seam-5)/2)-.22*gauss(seam/2)
        return tint([77,56,48],1+pores+wear+fold-.22*(1-ao)),pores*.64+fold*2+wear*.51
    if tag=='Sole':
        return tint([31,25,23],1+pores+.14*gauss((z-17)/3)),pores*.5
    if tag=='Cuff':
        t=z-.61*(u-523)+.13*y
        wear=.07*cos(t*.142+.014*y)
    elif tag=='Boot':
        t=z+9*sin(.038*u)+.12*x+.2*y
        wear=.20*cos(.181*t+sin(t*.064))*gauss((z-118)/47)
        wear+=.125*cos(.213*y+.062*u+z*.031)*gauss((y+83)/35)
        wear+=.11*gauss((z-32)/6)
    else: raise ValueError(tag)
    wear+=.42*scuff(u,y,z)*clip(1+.18*blot,.56,1.35)
    return tint([47,43,44],1+wear+pores-.2*(1-ao)),wear*1.34+.5*pores

def wood(x,y,z):
    p=np.load(work/'pole.npz')['v']
    axis=np.vstack([p[:256].reshape(-1,16,3).mean(1),p[256:].reshape(-1,14,3).mean(1)])
    X,Y=[np.interp(z,axis[:,2],row) for row in axis[:,:2].T]
    theta=np.arctan2(x-X,Y-y)
    phi=theta+.047*sin(theta*4+z*.023)+.032*sin(.054*z+theta*2)
    stain=0*x
    for h,a,r in [(-931,.5,9),(-528,2,12),(-351,5.7,7),(212,.2,9),(361,4.6,19),(417,.9,16),(475,3.2,17)]:
        dx=2*sin((theta-a)/2)*(38 if h>300 else 17)
        d=hypot(dx,(z-h)*.56)/r
        phi+=.38*gauss(d/1.58)*sin(theta-a)*2
        stain+=gauss(d)*(.15*cos(d*18)-.33*gauss(d/.66))
    grain=.076*sin(phi*13)+.043*sin(phi*32+2.6*sin(phi*11))+.037*cos(51*phi)
    grain+=.06*noise(x,y,z*.095,2.2)+.066*noise(x,y,z,8)
    polish=gauss(z/100)
    tone=1+grain+stain+.063*polish-.33*smooth((z-430)/98)-.19*smooth((-z-1094)/70)
    return tint([115,100,86],tone),grain*.69+stain*.84,polish
