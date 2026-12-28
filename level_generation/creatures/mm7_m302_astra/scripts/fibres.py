"""Coordinates follow the actual locks, including around the sides and underneath."""
import numpy as np
from numpy import sin,cos,pi,exp

def roots(k,count):
    rings,sides,length={
        'hook':(17,16,450),'beard':(12,44,419),'burn':(6,7,188),'brow':(6,7,80),'nape':(5,16,-145)
    }[k]
    row,column=divmod(np.arange(count)%(rings*sides),sides)
    t=row*length/(rings-1)
    u=column/sides
    if k=='beard':
        # The back has fewer vertices. Keep the same hair density around its edge.
        u=np.interp(column,[0,34,35,43,44],[0,.46,.54,.92,1])
        t=np.interp(row,np.arange(12),[0,18,44,75,105,144,197,261,313,361,406,433])
    if k=='hook':
        t=np.interp(row,np.arange(17),[0,12,22,47,51,55,83,125,167,213,260,307,356,387,412,430,449])
    return np.c_[cos(2*pi*u),sin(2*pi*u),t]

def strands(k,coords):
    a,b,t=coords.T
    theta=np.arctan2(b,a)
    def wave(n,phase=0):
        return sin(n*theta+phase)
    count={'beard':18,'burn':7,'brow':3,'nape':23}[k]
    if k=='brow':
        theta+=.067*t+.04*sin(.17*t)
    else:
        theta+=(.67*wave(4,.019*t)+.46*wave(3,-.03*t)+.18*wave(9,.065*t)+.16*sin(.081*t))/count
    if k=='beard':
        # Split the long ridges into offset tufts as they curl over the chest.
        theta+=.017*wave(7,.052*t)+.010*wave(13,-.061*t)+.004*wave(29,.102*t)
    phi=count*theta+1.12*wave(max(1,count//3),.015*t)+.55*wave(count//2,.011*t)
    lock=.56*cos(phi)-.14*cos(2*phi)+.30*wave(count-1,-.027*t)+.22*wave(count+3,.013*t)
    mid=wave(3*count,.95*sin(phi)+.024*t)+.5*wave(4*count,-.043*t)
    fine=wave(6*count,.6*sin(phi)+.019*t)+.7*wave(8*count+1,-.013*t)+.4*wave(10*count,.7*mid+.04*t)
    # Broken highlights follow individual hairs along either side of a lock.
    glint=exp(-((1-wave(5*count+1,.75*sin(phi)+.022*t))/.2)**2)*(.5+.5*wave(count+6,.073*t))
    fade=1
    if k=='beard':fade=np.interp(t,[0,40,265,366,433],[.36,.91,1,.65,.16])
    if k=='burn':fade=np.interp(t,[0,85,188],[.28,.88,1])
    return lock,mid,fine,glint,fade

def knit(coords):
    # Work around the bent centreline so the ribs follow the tail through its turn.
    x,z,t=coords.T
    a=np.arctan2(z,x)
    rib=72*a+1.23*sin(.064*t+3*a)+.68*sin(5*a-.04*t)
    def hollow(s):
        return .58*exp(-((s+1.55)/1.22)**2)-exp(-s*s)
    rim=hollow((t-54)/4.6)+.28*exp(-((t-28)/15)**2)-.43*exp(-((t-12)/8)**2)
    folds=np.zeros_like(t)
    for start,slope,angle in [(106,31,.27),(179,44,-.46),(272,39,.63)]:
        s=t-start+slope*sin(2*a+angle)+9*cos(3*a+.011*t)
        folds+=hollow(s/12)*(.6-.42*cos(2*a+angle+.006*t))
    return t,rib,rim,folds

def wool(p):
    # Overlap small open curls in three directions so the trim can turn any way.
    x,y,z=p.T
    layers=[]
    for a,b,c in [(x,y,z),(y,z,x),(z,x,y)]:
        u=(a+2*sin(.16*b+.09*c)+1.2*sin(.27*c))/12
        v=(b+1.7*cos(.15*c-.19*a)+.8*sin(.27*a))/12
        x0=np.round(u)
        y0=np.round(v)
        du,dv=u-x0,v-y0
        angle=np.arctan2(dv,du)+2.4*sin(4.23*x0+7.61*y0+.1*c)
        r=np.hypot(du,dv)
        fade=.56+.44*cos(angle)
        hoop=exp(-((r-.257-.052*sin(angle))/.112)**2)
        layers.append((hoop*fade-.32*exp(-(r/.155)**2))*(.72+.28*sin(.24*c+.08*a)))
    return sum(layers)-.47
