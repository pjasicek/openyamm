"""Calm expression, growing silver roots and worked gold on the two standing collar faces."""
from paint import *

def head(a):
    x,y,z=a.p.transpose(2,0,1)
    u=abs(x)
    n=a.noise
    a.grade(a.mask('Neck'),[203,144,111],.19,.90,1.08,.12)
    a.grade(a.mask('Face'),[203,146,112],.48,.88,1.14,.20)
    a.grade(a.mask('Lip'),[184,113,95],.58,.85,1.12,.28)
    a.grade(a.mask('Hair'),[140,139,136],.50,.79,1.21,.04)
    a.grade(a.mask('Moustache'),[142,140,133],.35,.86,1.18,.06)
    m=a.mask('Hair')
    # Remove crossed highlights from the 4K source while retaining the broad lock values.
    sm=nd.gaussian_filter(m.astype('f'),3.6)[m]
    for ch in a.rgb.transpose(2,0,1):
        ch[m]=.11*ch[m]+.89*nd.gaussian_filter(ch*m,3.6)[m]/sm
    m=a.mask('Face')
    # Fine transverse lines, orbital fold, and recess under the cheek bone.
    skin=a.rgb.copy()
    d=u-27
    eye=1573+.018*d*d+.04*d
    age=1-.12*exp(-((z-eye)/1.04)**2-(d/14)**4)+.091*exp(-((z-eye-2)/1.56)**2-(d/15)**4)
    blush=exp(-((u-41)/19)**2-((z-1555)/16)**2)*sat(-y/49)
    skin[m]+=blush[m,None]*[10,-5,-3]
    for k in (1612,1619,1627):
        curve=z-k-.0016*u*u-.4*sin(.32*x+.14*k)
        age+=exp(-(u/34)**4)*(.026*exp(-((curve-1)/.8)**2)-.051*exp(-(curve/.62)**2))
    age-=.049*exp(-((u-18-.54*(1550-z))/2.05)**2-((z-1541)/15)**2)
    age-=.30*exp(-((u-7)/3.2)**2-((z-1545)/2.)**2)
    skin[m]*=age[m,None]
    a.rgb[m]=skin[m]
    m=a.mask('Brow')
    filaments=.14*sin(3.43*z-.9*u)+.08*sin(4.35*z+.46*u)+.064*n
    arc=1598-.009*(u-27)**2
    browshade=.5*exp(-((z-arc)/2.36)**2-((u-27)/20)**6)*a.mask('Face')
    a.rgb=blend(a.rgb,np.array([141,131,117]),browshade)
    a.rgb[m]=[155,150,141]*(1+filaments[m,None])
    a.grade(a.mask('Lash'),[86,59,46],.39)
    m=a.mask('Eye Iris Pupil')
    dx=x[m]-np.sign(x[m])*26.73
    dz=z[m]-1583.95
    r=np.hypot(dx,dz)
    iris=(.98+.105*sin(39*np.arctan2(dx,dz))+.12*cos(3*r)+.073*n[m])
    iris*=1-.47*sat((r-4.1)/.9)
    globe=blend(np.array([175,169,157]),iris[:,None]*[92,112,102],sat((5.52-r)/.72))
    globe=blend(globe,np.array([25,27,24]),sat((2.42-r)/.58))
    globe*=1-.32*sat((dz[:,None]+.3)/3)
    a.rgb[m]=blend(globe,np.array([255,251,238]),exp(-((dx+1.5)**2+(dz-1.08)**2)/.54))
    # Continue strands across the shared edge, tapering to individual hairs over 8 mm.
    m=a.mask('Face Hair')
    rim=a.v[np.load(W/'forelock.npz')['line']]
    h=z-np.interp(x,rim[:,0],rim[:,2])
    strand=u-.28*h-.007*h*h+.54*sin(.27*h+.23*u)+.25*sin(y*.52+z*.13)
    strand+=.57*sin(1.3*u-.56*h)+.52*cos(.76*u-.3*h)+1.2*sin(x*.37-.31*h)
    thread=.32*sin(4.6*strand)+.36*sin(2.23*strand+.1*x)+.32*sin(.91*strand+.3*x)
    k=m&(u<61)&(y<np.interp(x,rim[:,0],rim[:,1])+16)&(abs(h)<11)
    w=sat((h+4+3.1*thread+.58*n+.62*sin(u*.53))/8)
    b=sat((11-abs(h))/4)*sat((61-u)/6)
    root=blend(np.array([200,144,110]),(1+.105*thread[k,None]+.047*n[k,None])*[137,133,126],w[k])
    a.rgb[k]=blend(a.rgb[k],root,b[k])
    a.rgb[k]*=1-.055*exp(-(h[k,None]/3.5)**2)
    a.relief[k]=.023*thread[k]
    # Fade the pale strip the source projected onto the temples.
    m=a.mask('Hair')&(u>46)&(h<-3)&(y<2)&(z>1591)
    a.rgb[m]=blend(a.rgb[m],(1+.048*thread[m]+.022*n[m])[:,None]*[130,125,120],
                   sat((-h[m]-3)/6)*sat((2-y[m])/12)*sat((u[m]-46)/5)*sat((z[m]-1591)/12))
    m=a.mask('Hair')
    xx,t,field,phase,rear,wave=flow(x[m],y[m],z[m])
    ridge=.043*cos(phase)+.013*cos(phase*2-.45)+.019*sin(phase*.47)
    ridge+=rear*(.042*cos(.61*wave+.66*sin(.14*wave))+.023*sin(1.25*wave)-ridge)
    thread=.039*sin(3.43*field+.41*sin(phase))+.025*sin(2.07*field)
    thread+=rear*(.042*sin(3.65*wave)+.021*sin(1.9*wave)-thread)
    ridge-=.089*exp(-(xx/5.6)**2)*t*(1-rear)
    fine=(ridge+thread)*(1-b[m]*(y[m]<0))
    a.rgb[m]*=1+fine[:,None]
    a.relief[m]=.82*ridge+.63*thread
    m=a.mask('Moustache')
    lock=u+.33*(z-1525)+.011*(z-1525)**2+.075*y+.43*sin(.27*z+.14*u)
    hair=.043*sin(3.16*lock)+.038*sin(.86*lock)+.016*n
    a.rgb[m]*=(1+hair[m,None]-.15*sat((1529-z[m,None])/10))
    a.relief[m]=.39*hair[m]
    m=a.mask('Neck')
    a.rgb[m]=[203,144,111]*(1+.018*n[m,None])
    a.grade(a.mask('Gold'),[213,182,75],.28,.86,1.19,.06)
    collar(a)
    a.rgb*=1+.011*n[:,:,None]

def collar(a):
    lo,hi=s['collar']
    table=np.zeros((len(a.v),2),'f')
    for row,h in [(s['mantle'][0],0),(s['mantle_in'][0],0),(range(lo,lo+21),1),(range(hi-21,hi),1)]:
        points=a.v[list(row)]
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        table[list(row),0]=dist/dist[-1]*2-1
        table[list(row),1]=h
    m=a.mask('Collar')
    t,h=a.interpolate(m,table)
    # Symmetric brocade registered to the rising red band in the profile master.
    arc=1-abs(t)
    u=1-abs((arc*3)%2-1)
    px=466+393*u
    top=np.interp(u,[0,.1,.25,.5,.75,1],[745,720,694,674,665,667])
    bot=np.interp(u,[0,.1,.25,.5,.75,1],[858,825,803,778,765,755])
    colour=at(np.array(reference(8)[0].convert('RGB'),'f'),px,bot-h*(bot-top))
    metallic=sat((colour[:,1]-48)/64)
    edge=sat((.022-arc)*160)
    metallic=np.maximum(metallic,edge)
    a.rgb[m]=blend([133,27,39]*(.91+.14*a.lum[m,None]/95),
                   [222,189,78]*(.75+.28*np.maximum(edge,colour[:,1]/172))[:,None],metallic)
    a.relief[m]=.37*metallic+.027*a.noise[m]

def flow(x,y,z):
    u=abs(x)
    # Part to temple on the dome, comb down the sides and nape below the ear.
    t=sat((z-1580)/105)
    t=t*t*(3-2*t)
    xx,yy,zz=u,y-26,z-1580
    side=91*np.arctan2(yy,xx+.01)+.036*zz
    crown=yy-.38*xx+.0014*xx**2
    field=side+(crown-side)*t
    field+=1.3*sin(zz*.036+field*.035)+.83*cos(.043*xx+.06*field)
    rear=sat((yy-27)/43)
    # Continue down the back in soft waves, letting the part dissolve at the crown.
    wave=x+2.16*sin(zz*.063+.021*x)+1.57*sin(zz*.037-.044*x)
    field+=1.36*sin(.063*zz+.051*field)+.41*sin(.051*xx+.17*yy)
    phase=field*.67+.97*sin(field*.108)
    return xx,t,field,phase,rear,wave
