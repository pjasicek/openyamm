"""Panel piping, eyelet sockets, boot welts and diagonal tension fitted to the open surface in mm."""
from texels import P
import numpy as np
from numpy import exp,sin,cos
from scipy.spatial import cKDTree
from functools import lru_cache
from finish_head import smooth,gauss,mix

@lru_cache(None)
def details():
    a=np.load(P/'work/surface.npz')
    t,v,tags=a['tri'],a['v'],a['tags']
    def vertices(*names): return np.unique(t[np.isin(tags,names)])
    def line(left,right):
        # Trace the actual shared edge. A vertex at an X is not an edge along the X.
        def edges(names):
            triangles=t[np.isin(tags,names)]
            pairs=np.stack([triangles,np.roll(triangles,-1,axis=1)],-1).reshape(-1,2)
            return set(map(tuple,np.sort(pairs,axis=1)))
        segments=v[list(edges(left.split())&edges(right.split()))]
        return cKDTree(np.concatenate([np.linspace(a,b,int(np.linalg.norm(b-a)*2)+2) for a,b in segments]))
    cord=vertices('Cord')
    panel=v[np.intersect1d(cord,vertices('Trousers'))]
    x,y,z=panel.T
    panel=panel[(abs(x)>16)&((z<1057)|(abs(y+34)>10))]
    # Use the outer join of each cord and the front brass centres.
    def ends(p):
        return p[[not any(abs(o[0])>abs(q[0])+.2 and abs(o[2]-q[2])<4 and abs(o[1]-q[1])<10
                          for o in p) for q in p]]
    rear=v[np.intersect1d(cord,vertices('Edge'))]
    rear=rear[rear[:,1]>0]
    brass=v[vertices('Brass')]
    centres=[]
    for s in [-1,1]:
        for level in (1312,1277,1246,1222,1194,1168):
            centres.append(brass[(brass[:,0]*s>0)&(abs(brass[:,2]-level)<8)].mean(0))
    sockets=np.vstack((ends(panel),ends(rear),centres))
    return (cKDTree(sockets),line('Trousers Seam','Skin Cord'),line('Vest Edge Guard Wrap','Skin Arm Neck Hand'),
            line('Cord','Skin Trousers'),line('Sole','Boot'),line('Hair','Face'))

def garment(tag,p,raw,detail):
    x,y,z=p.T
    q=abs(x)
    holes,rim,edge,lace,welt,_=details()
    # Restrict the Meshy shading contribution to material-compatible samples.
    r,g,b=raw.T
    # Mixed frequencies follow the material in object space, including across chart cuts.
    grain=sin(1.7*x+.93*z+cos(.93*y))*cos(y*1.49+.71*x+sin(z*1.4))
    fleck=sin(.47*x-.29*y+1.1*cos(z*.31))*sin(.74*z+.47*y+cos(x*.59))
    noise=.021*grain+.014*fleck
    trust=smooth((q-102)/28)*smooth((z-1080)/110)
    outer=np.zeros(len(x),bool)
    iscloth=tag in ('Trousers','Seam')
    if iscloth:
        d=rim.query(p,distance_upper_bound=24)[0]
        outer=d<5.4
        tone=smooth((g-r+2)/20)*((g-86)/120).clip(-.7,.45)
        tone*=smooth((92-q)/30)*smooth((y+114)/40)
        tone+=.08*sin(.124*x+.035*z+sin(y*.08))*.5+.05*fleck+.036*grain
        u=q-np.interp(z,[150,350,525,720,900,1080],[193,163,130,103,87,68])
        light=.98+.32*tone+noise+.055*sin(.041*z+.04*x+.48*sin(.072*y))-.16*gauss((q-4)/18)*gauss((z-946)/36)
        for h,k,width,span,sign in [(929,.54,9,83,1),(950,.54,6,79,1),(899,.31,7,66,-1),
                                    (609,-.40,8,66,1),(573,.38,5,50,-1),(537,.42,5,48,1),
                                    (497,-.46,7,54,-1),(226,.37,4,43,1),(194,-.41,4,43,1)]:
            v=z-h-k*u-3*sin(x*.05)-sign*.002*u*u+np.sign(x)*4-.075*y
            strength=gauss((u+sign*16)/span)
            if h>800:
                rear=smooth((y+42)/87)
                side=smooth((x+12)/24)
                bias={929:1,950:-.6,899:-1}[h]
                v+=(side-.5)*(10*bias+.14*u)+rear*(.35*u+8*sin(.038*q+sign)+12*bias)
                width=width*(1+.62*rear+.18*side)
                strength*=smooth((q-6)/38)*(.8-.42*rear)
                if h==950:strength*=.15+.85*side
                if h==899:strength*=(1-.74*side)*(1-.67*rear)
            light+=strength*(.116*gauss((v-width)/width)-.175*gauss(v/width))
        light+=-.29*gauss(d/8)+.145*gauss((d-7)/1.3)
        if tag=='Seam':light*=.8+.09*cos(z*.31)
        rgb=light[:,None]*[47,94,43]
        border=(.76+.31*gauss((d-3)/1.6)+noise)[:,None]*[92,56,31]
        rgb[outer]=border[outer]
    elif tag=='Cord':
        d=lace.query(p,distance_upper_bound=24)[0]
        light=.56+.57*smooth(d/1.7)+.14*gauss((d-1.6)/.6)+noise
        # At each crossing, one band casts a short shadow onto the other.
        side=q>100
        h=np.where(side,y-np.interp(z,[160,350,490,560,780,930,1060],[34,41,20,-11,-18,-13,-32]),x)
        light-=.31*gauss((abs(h)-5)/2.8)*smooth((h*sin(.11*z)+4)/6)
        light+=.04*grain
        rgb=light[:,None]*[105,56,29]
    else:
        d=edge.query(p,distance_upper_bound=24)[0]
        valid=smooth((r-b-9)/20)*smooth((157-r)/54)*smooth((r-30)/30)
        tone=valid*((r-87)/92).clip(-.55,.55)
        texture=.079*grain+.08*fleck+.048*sin(.178*x-.12*y)*sin(.28*z+.29*y)
        if tag in ('Boot','Sole','Guard','Wrap','Cuff'):trust=np.full_like(z,.36)
        texture+=.006*detail*valid*trust
        light=.98+.46*trust*tone+texture-.26*gauss(d/3)+.12*gauss((d-5)/1.6)
        leather=[98,58,32]
        if tag in ('Edge','Cuff'):leather=[78,43,23]
        if tag in ('Wrap','Guard'):
            band=(z+.36*q+.16*y+7*sin(.041*z))%33
            light+=.17*gauss((band-4)/1.5)-.28*gauss((band-1)/2)-.14*gauss((band-33)/2)
        if tag=='Sole':leather=[47,28,21]
        if tag in ('Boot','Sole'):
            k=welt.query(p,distance_upper_bound=24)[0]
            light+=.23*gauss((k-2.8)/1.4)-.23*gauss(k/1.5)+.22*gauss((y+126)/38)*gauss((z-44)/21)
        if tag=='Vest':
            light+=.25*gauss((d-7.8)/1.)*(sin(z*1.23+x*.32)>-.3)
            light+=.11*gauss((q-85)/14)-.14*gauss((z-1220)/21)+.051*cos(.08*x+.04*y)
        if tag=='Boot':
            light+=.23*gauss((z-42)/22)*gauss((y+114)/53)
            light-=.25*gauss((y+94+.5*(z-44))/2.7)
            light+=.13*gauss((y+89+.5*(z-44))/1.8)
        rgb=light[:,None]*leather
    return rgb,outer
