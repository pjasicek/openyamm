"""High surface in the bind pose for the future bake. Geometry only, all measurements m."""
from shape import P, S, colors
import numpy as np
from scipy.sparse import coo_matrix
import fast
from actor import O
from math import pi
from numpy import exp,sin,cos,arctan2,sqrt,abs
from collections import defaultdict

def refine(v,f,strength):
    e=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
    edges,inv=np.unique(np.sort(e,axis=1),axis=0,return_inverse=True)
    mid=v[edges].mean(1)
    if strength:
        # Rounded bevel using the two opposite vertices, kept slight on metal edges.
        d=f.T[[2,0,1]].ravel()
        adj=coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))).tocsr()
        degree=np.maximum(1,adj.sum(axis=1).A)
        mid*=1-.25*strength
        np.add.at(mid,inv,.125*strength*v[d])
        v+=.375*strength*((adj@v)/degree-v)
    a,b,c=f.T
    i,j,k=inv.reshape(3,-1)+len(v)
    return np.vstack([v,mid]),np.vstack([np.c_[a,i,k],np.c_[i,b,j],np.c_[k,j,c],np.c_[i,j,k]])

def bell(x,w):return exp(-(x/w)**2)
def groove(x,w):return .62*bell(x+1.4*w,w*1.25)-bell(x,w)
def embroidery(u,z):
    # A shallow repeat of small chain stitches, 15 x 20 mm.
    t=312*z+sin(28*u)+.62*cos(51*z+u*35)
    a=414*u+.39*sin(22*z)+.35*sin(38*u+23*z)
    line=abs((a+pi)%(2*pi)-pi)/414
    w=.0026+.0017*cos(t)
    return .00063*groove(line-w,.0011)
def tufts(u,z):
    # Short clumps in successive offset courses, tilted towards the toe.
    from scipy.ndimage import map_coordinates
    mat=np.random.default_rng(75).normal(size=(256,256))
    t=66*z+.13*sin(126*u)
    r=207*u+.25*sin(51*z+43*u)+.11*sin(t*4.2+92*u)
    return .00096*map_coordinates(mat,[t,r],order=1,mode='wrap')+.00053*map_coordinates(mat,[1.7*t,1.56*r],order=1,mode='wrap')
def relief(tag,v,n):
    X,y,z=v.T
    x=abs(X)
    a=arctan2(X,-y)
    d=np.zeros(len(v))
    if tag in ('Fleece','Hem'):
        # Knotted curls at three scales. Jitter their spacing and curl each tip.
        h=v*1000
        q=h+1.3*np.sin(h[:,[1,2,0]]*.61)
        d=.0011*sin(q[:,0]*.39+q[:,1]*.45)*sin(q[:,2]*.59-q[:,0]*.23)
        d+=.00086*(cos(q[:,0]*.61+q[:,2]*.45)+cos(q[:,2]*.57-q[:,1]*.74))
        d+=.00036*sin(q[:,0]+q[:,1]*1.18+q[:,2]*.79)
    if tag=='Skin':
        front=S(-.112,-.16,y)
        d+=front*(.0012*groove(x-.007-.21*(z-1.636),.0032)*bell(z-1.636,.012)
                 +.0023*groove(z-1.656-.006*cos(47*x)-.002*sin(171*X),.0019)*bell(x-.026,.023)
                 +.0019*groove(z-1.671-.004*cos(52*x)+.002*cos(146*X),.002)*bell(x-.019,.034)*(1-.68*bell(X+.032,.006))
                 +.0013*groove(z-1.601+.008*cos(106*(x-.033)),.0019)*bell(x-.036,.022)
                 +.0014*groove(z-1.604+.002*cos(86*(x-.035)),.0018)*bell(x-.057,.012)
                 +.0023*groove(x-.021+.48*(z-1.557),.0033)*bell(z-1.545,.025)
                 +.0008*groove(z-1.497,.0016)*bell(x,.027)
                 +.0019*bell(z-1.583,.006)*bell(x-.049,.021))
        d+=.0023*groove(x-.061-.42*(z-1.44),.007)*bell(z-1.433,.048)*S(-.02,-.09,y)
        # Restrict pores to the face. The back of the skull stays smooth.
        pores=np.random.default_rng(452).normal(0,.00009,len(v))
        d+=pores*S(1.45,1.51,z)*S(-.121,-.165,y)*S(.073,.051,x)*S(1.686,1.65,z)
        # Diagonal triceps line, then a short forearm tendon.
        u=.615*(x-.206)-.79*(z-1.345)
        d+=(.0023*groove(y+.021+.109*(u-.134),.008)*bell(u-.148,.088)
           +.0018*groove(y+.04-.43*(u-.35),.006)*bell(u-.357,.068))*S(.23,.27,x)
    if tag=='Lock':
        # Longitudinal channels follow the swept-back tail from the crown.
        dx=X-np.where(X<0,-.011,.009)
        angle=arctan2(dy:=y-.07,z-1.704)
        phase=1530*dx+5*sin(angle*1.9)+1.4*sin(73*z)+1.5*sin(50*y)
        d=.0012*cos(phase)+.00115*cos(phase*.39)+.00055*sin(phase*1.41)
    if tag in ['Doublet','Panels']:
        u=.182*abs(a)
        q=z-.022*bell(u-.094,.082)*bell(z-1.25,.092)
        d+=embroidery(u+.016*sin(18*u)*sin(13*z),q)
        if tag=='Doublet':
            front=S(-.05,-.13,y)
            pec=z-1.226-.022*(x/.16)**2
            d+=front*(.013*bell(x-.09,.066)*bell(pec-.054,.046)
                     +.004*groove(pec,.008)*bell(x-.073,.082)
                     -.005*bell(x,.012)*bell(z-1.17,.155))
            for h in (1.055,1.121,1.186):
                rib=z-h+.012*(x/.095)**2
                d+=front*bell(x-.043,.043)*(.011*bell(rib,.029)+.0025*groove(rib+.035,.008))
            d+=.004*groove(z-1.073+.064*sin(4*a),.012)*bell(abs(a)-1.38,.54)
            neck=1.34+.030*S(-.07,.08,y)-.082*S(.121,.19,x)
            d*=S(.022,.048,neck-z)
        else:
            d+=.0022*cos(17*a+5*z)*bell(z-.84,.122)
    if tag=='Hose':
        a=arctan2(x-.099-(.92-z)*.08,-y-.005)
        line=18*a
        d+=(.00125*cos(line)+.00046*cos(2*line+.42))*S(.376,.443,z)*S(.87,.75,z)
        d+=.0026*groove(z-.52-.018*sin(y*23)-.012*cos(x*24),.017)*bell(x-.183,.052)
        d+=.0028*groove(z-.563+.023*cos(24*x)+.009*sin(25*y),.015)*bell(x-.085,.05)
        d+=.0024*groove(z-.468+.01*sin(32*x),.014)*S(-.03,.04,y)
        d+=.0039*groove(z-.753+.049*cos(19*x)+.019*sin(21*y),.01)
        d+=.0034*groove(z-.712-.052*sin(16*x)-.011*sin(26*y),.008)*bell(x-.09,.065)
    if tag=='Instep':
        a=y+.021*cos(x*33)
        d+=.0017*groove(a+.112,.006)*S(.02,.07,z)
        along=-y-.04
        side=x-.160+.13*y
        d+=tufts(side,along)*S(.032,.067,z)*S(.022,-.06,y)
    if tag=='Boot':
        a=arctan2(x-.16+.065*(z-.084),-y)
        t=z+.015*cos(3*a+z*28)+.0037*sin(6*a-13*z)
        d=.0032*groove(t-.145,.007)+.0023*groove(t-.182-.01*sin(4*a),.006)
        d+=.0021*groove(z-.342-.052*exp(-a*a*3),.0045)
        d+=tufts(.078*a,z)*S(.05,.101,z)*S(.396,.358,z)
    if tag.startswith('Cuff'):
        u=(.545-x)*.564-(z-.898)*(-.82)
        d+=.00145*groove(u-.053,.003)+.0016*groove(u-.108,.003)
    if tag=='Belt':d+=.0014*groove(abs(z-.964)-.027,.0015)
    if tag=='Haft':d+=.00045*cos(32*arctan2(y,z)+1.8*cos(X*9))
    return v+d[:,None]*n

def make(prop=False):
    base=np.load(P/('work/bill.npz' if prop else 'work/rig.npz'))
    tags=base['mats'][base['mat']]
    data={}
    for tag in base['mats']:
        f=base['f'][tags==tag]
        u,f=np.unique(f,return_inverse=True)
        v=base['v'][u];f=f.reshape(-1,3)
        count=5 if tag in ['Doublet','Boot','Instep'] else 4 if tag in ['Fleece','Hem','Lock','Panels','Hose'] else 2 if tag in ['Buckle','Bands','Eye','Pupil','Iris','Sole'] else 3
        amount=.98 if tag in ['Lock','Fleece','Hem','Skin','Hose'] or tag.startswith('Palm') else .24 if tag in ['Buckle','Hook','Bands','Panels','Belt'] else .61
        for step in range(count):v,f=refine(v,f,amount)
        v=relief(tag,v,fast.vnormals(v,f))
        assert np.isfinite(v).all()
        data[tag+'v']=v.astype('f4');data[tag+'f']=f.astype('i4')
    print('bill' if prop else 'body',sum(len(q) for k,q in data.items() if k.endswith('f')),flush=True)
    np.savez(P/('work/bill_detail.npz' if prop else 'work/detail.npz'),**data)
    return data

def render(data,group):
    v=[];f=[];rgb=[];h=0
    for name in sorted(group):
        a,b=data[name+'v'],data[name+'f']
        if name in ['Haft','Bands','Hook']:a=a+[0,-.26,1.04]
        v.append(a);f.append(b+h);h+=len(a);rgb.append(np.tile(colors[name],(len(b),1)))
    v,f,rgb=map(np.vstack,[v,f,rgb])
    N=fast.vnormals(v,f)
    return lambda a,b,at,size,r:fast.draw(v,f,rgb,a,b,at,size,r,2,N=N)
if __name__=='__main__':
    data=make()
    bill=make(True)
    materials={x[:-1] for x in data if x.endswith('v')}
    full=render(data,materials)

    head=render(data,{'Skin','Eye','Pupil','Iris','Lock','Tie','Doublet','Fleece'})
    boot=render(data,{'Boot','Hose','Instep','Sole'})

    fast.save([[head(a,0,[0,-.015,1.565],.492,512) for a in [0,-42,-90,180]],
               [full(0,0,[0,-.07,1.11],.66,512),full(50,10,[.17,-.017,1.32],.39,512),
                boot(27,0,[.152,0,.231],.49,512),full(0,8,[.466,-.06,.954],.328,512)],
               [full(-28,15,[0,-.16,.896],.38,512),full(155,0,[0,.15,1.13],.63,512),
                boot(0,20,[.16,-.16,.121],.266,512),boot(-12,0,[0,0,.574],.497,512)]],O/'detailClose.png')
