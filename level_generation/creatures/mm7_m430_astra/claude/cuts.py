"""Cut maps of the torn cloth and the loose hair: where there is cloth, in the garment's own coordinates (metres), drawn once and used for the
grey model, for the paint guides and for the alpha of the final atlas. Every map: PNG, luma = tone of thread or strand, alpha = cloth.
Row 0 of a map is its upper edge. Functions edge_*() give the same outline as numbers, for far levels and shadows without alpha."""
import numpy as np
from pathlib import Path
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,gaussian_filter1d,distance_transform_edt,map_coordinates
OUT=Path(__file__).resolve().parent/'out'
# hem: s runs once round the robe, drawn HEM_W metres long; t = metres up from the outermost row; the map holds t < HEM_H
HEM_W,HEM_H=2.80,.60
PX=.0005
def walk(rng,n,step,amp,wrap=True):
    """a ripped line: straight pieces between random points `step` samples apart"""
    k=max(4,int(n/step));x=np.sort(rng.random(k));y=rng.normal(0,amp,k);g=(np.arange(n)+.5)/n
    if wrap:x=np.r_[x[-1]-1,x,x[0]+1];y=np.r_[y[-1],y,y[0]]
    return np.interp(g,x,y)
def tongues(n,W,strips,rng,rough=1.,wrap=True):
    """strips: (left, right, tip 0..1 between them, offset of the tip, depth of the slit left, right, power). Returns the height of the edge per column."""
    s=(np.arange(n)+.5)/n*W;e=np.full(n,np.nan)
    for a,b,tip,o,dl,dr,q in strips:
        c=a+(b-a)*tip
        for shift in ((-W,0,W) if wrap else (0,)):
            x=s+shift;k=(x>=a)&(x<b)
            u=np.where(x<c,(c-x)/(c-a),(x-c)/(b-c))[k];d=np.where(x<c,dl,dr)[k]
            e[k]=o+(d-o)*u**q
    e+=rough*(walk(rng,n,.030/W*n,.0060,wrap)+walk(rng,n,.011/W*n,.0034,wrap)+walk(rng,n,.004/W*n,.0017,wrap))
    return np.maximum(e,.001)
def hem_edge(n=5600):
    rng=np.random.default_rng(4301);b=[0.]
    while b[-1]<HEM_W-.05:b.append(b[-1]+float(np.clip(rng.lognormal(np.log(.078),.50),.034,.20)))
    b=np.array(b)*HEM_W/b[-1];far=np.array([.98,2.62,4.61])/(2*np.pi)*HEM_W
    depth=np.clip(rng.lognormal(np.log(.115),.46,len(b)),.050,.250);depth[-1]=depth[0];st=[]
    for i in range(len(b)-1):
        o=.020+.050*rng.random();c=(b[i]+b[i+1])/2
        if min(abs(far-c))<.07:o=.0
        st.append((b[i],b[i+1],.2+.6*rng.random(),o,depth[i],depth[i+1],rng.uniform(1.15,3.2)))
    return tongues(n,HEM_W,st,rng,1.5)
class Sheet:
    """a drawing in metres; y up from the lower edge"""
    def __init__(s,W,H,px=PX,wrap=False):s.W,s.H,s.px,s.wrap=W,H,px,wrap;s.n,s.m=round(W/px),round(H/px);s.a=Image.new('L',(s.n,s.m),0);s.t=Image.new('L',(s.n,s.m),128);s.da,s.dt=ImageDraw.Draw(s.a),ImageDraw.Draw(s.t)
    def line(s,p,w,tone,taper=False):
        p=np.asarray(p,float)
        for o in ((-s.W,0,s.W) if s.wrap else (0,)):
            q=np.c_[(p[:,0]+o)/s.px,s.m-p[:,1]/s.px]
            if q[:,0].max()<0 or q[:,0].min()>s.n:continue
            for i in range(len(q)-1):
                k=(1-.75*i/(len(q)-1)) if taper else 1;r=max(1,round(w*k/s.px));c=[tuple(q[i]),tuple(q[i+1])]
                s.da.line(c,fill=255,width=r);s.dt.line(c,fill=int(tone),width=r)
    def thread(s,rng,x,y,dx,dy,length,w,tone,curl=.5):
        """a loose thread from (x, y): starts along (dx, dy), then gravity and its own twist take over"""
        n=max(3,int(length/.0035));p=[(x,y)];a=np.arctan2(dy,dx);turn=rng.normal(0,curl)
        for i in range(n):
            turn=.75*turn+rng.normal(0,curl*.45);a+=turn*.35;d=np.array([np.cos(a),np.sin(a)-.32]);d/=np.linalg.norm(d);a=np.arctan2(d[1],d[0]);p.append((p[-1][0]+d[0]*length/n,p[-1][1]+d[1]*length/n))
        s.line(p,w,tone,True)
    def arrays(s):return np.asarray(s.a).astype('f4')/255,np.asarray(s.t).astype('f4')
def frays(sh,edge,rng,dens=1.,long=1.):
    """short fibres of the open weave and long pulled threads along a lower edge given per column"""
    n=len(edge);slope=np.gradient(gaussian_filter1d(edge,6,mode='wrap'),sh.W/n)
    for x in np.arange(0,sh.W,.0021/dens):
        i=int(x/sh.W*n)%n;k=1/np.hypot(1,slope[i]);dx,dy=slope[i]*k,-k
        sh.thread(rng,x,edge[i]+.003,dx,dy,.003+rng.exponential(.0042),.0010,rng.uniform(95,185),.25)
    for x in np.sort(rng.random(int(sh.W*46*dens)))*sh.W:
        i=int(x/sh.W*n)%n;k=1/np.hypot(1,slope[i]);sh.thread(rng,x,edge[i]+.006,slope[i]*k+rng.normal(0,.4),-k,long*(.010+rng.exponential(.016)),rng.uniform(.0014,.0021),rng.uniform(80,190))
def fill(sh,edge):
    """cloth above the edge"""
    y=(sh.m-np.arange(sh.m)-.5)*sh.px;x=np.interp((np.arange(sh.n)+.5)/sh.n*len(edge),np.arange(len(edge))+.5,edge);m=(y[:,None]>x[None])
    sh.a=Image.fromarray((m*255).astype('u1'));sh.da=ImageDraw.Draw(sh.a)
def hole(sh,rng,x,y,w,h):
    """a torn hole: ragged outline, fibres round it, a few warp threads that still hold across it"""
    n=26;a=np.arange(n)*2*np.pi/n;r=1+.24*np.sin(2*a+rng.random()*6)+rng.normal(0,.13,n);lean=rng.normal(0,.35);px=x+w/2*r*np.cos(a)+lean*h/2*np.sin(a);py=y+h/2*r*np.sin(a)
    for o in ((-sh.W,0,sh.W) if sh.wrap else (0,)):sh.da.polygon([((u+o)/sh.px,sh.m-v/sh.px) for u,v in zip(px,py)],fill=0)
    for i in range(n):
        j=(i+1)%n
        for f in rng.random(max(1,int(np.hypot(px[j]-px[i],py[j]-py[i])/.0024))):
            u,v=px[i]+(px[j]-px[i])*f,py[i]+(py[j]-py[i])*f;d=np.array([x-u,y-v]);d/=np.linalg.norm(d)+1e-9;sh.thread(rng,u-.002*d[0],v-.002*d[1],*d,.002+rng.exponential(.0035),.0010,rng.uniform(100,185),.3)
    for i in range(rng.integers(1,4)):
        u=x+rng.uniform(-.36,.36)*w;top=y+.62*h;broken=rng.random()<.5
        sh.line([(u+rng.normal(0,.0015),top-(top-y+.62*h)*k*(.6 if broken else 1)) for k in np.linspace(0,1,7)],.0016,rng.uniform(110,180),broken)
def write(name,sh,extra=None):
    a,t=sh.arrays();a=np.clip(gaussian_filter(a,.6)*1.0,0,1);full=np.where(a>.02,t,128)
    Image.fromarray(np.dstack([full.astype('u1')]*3+[(a*255).astype('u1')])).save(OUT/f'cut_{name}.png',compress_level=3);print(name,sh.n,sh.m,'cloth %.1f %%'%(100*(a>.5).mean()),flush=True)
def curtain_edge(side,n=520):
    """length of the torn sleeve end below the lip, metres, per column across it"""
    rng=np.random.default_rng(77 if side=='L' else 78);W=CUR_W
    if side=='L':st=[(0,.050,.55,.225,.262,.215,2.2),(.050,.082,.5,.150,.235,.205,2.0),(.082,.170,.58,.004,.215,.170,1.15),(.170,.198,.45,.110,.190,.212,1.8),(.198,.26,.4,.200,.225,.270,2.6)]
    else:st=[(0,.038,.6,.215,.270,.235,2.0),(.038,.076,.5,.165,.240,.180,2.4),(.076,.110,.45,.085,.190,.205,1.9),(.110,.206,.42,.004,.200,.215,1.1),(.206,.26,.5,.180,.225,.268,2.2)]
    return np.minimum(tongues(n,W,st,rng,1.25,False),CUR_H-.006)
CUR_W,CUR_H=.26,.31
FR_W,FR_H=.64,.036
def fray_edge(n=1280):
    rng=np.random.default_rng(5);return np.clip(.019+walk(rng,n,60,.0055)+walk(rng,n,18,.003)+walk(rng,n,7,.0016),.004,.033)
HAIR_W,HAIR_H=.34,.52
TAIL_L=.555   # length of the hair sheet from hairline to tip as the mesh lays it (m), set by tail()
def tail_edge(x):
    """length of the sheet per place across (0..1), as a part of the map's height: broad, ends in seven unequal points"""
    tips=np.array([.10,.23,.36,.49,.61,.75,.89]);dep=np.array([.80,.885,.955,1.,.93,.875,.79]);gap=np.array([.70,.80,.865,.905,.90,.83,.79,.70]);k=np.array([0,.165,.30,.42,.555,.68,.82,1.])
    p=np.r_[np.c_[tips,dep],np.c_[k,gap]];p=p[p[:,0].argsort()];return np.interp(x,p[:,0],p[:,1])
def hair(name,W,H,seed,clumps,ends,root=.012,px=.0004,gap=0.,body=False):
    """strands from the scalp (top) down: clumps that thin out to single hairs at different lengths. ends(x 0..1) = length of the hair there."""
    rng=np.random.default_rng(seed);sh=Sheet(W,H,px)
    if body:
        g=(np.arange(2000)+.5)/2000;fill(sh,H*(1-(tail_edge(g)-.045+walk(rng,2000,60,.010)+walk(rng,2000,22,.006))))
    x0=(np.arange(clumps)+.5+rng.normal(0,.33,clumps))/clumps*W;order=rng.permutation(clumps)
    for i in order:
        w=W/clumps*rng.uniform(.9,2.3);L=ends(x0[i]/W)*rng.uniform(.80,1.04);y0=H-abs(rng.normal(0,root));ph=rng.random(3)*6;tone=np.clip(rng.normal(150,26),78,220);k=np.linspace(0,1,46);drift=rng.normal(0,.010)
        y=y0-L*k;x=x0[i]+drift*k**2+.0022*np.sin(5*k+ph[0])+.0011*np.sin(13*k+ph[1]);half=w/2*np.minimum(1,(k/.05)**.6)*np.clip((1-k)/(.42+.2*rng.random()),0,1)**.8+.0004
        sh.da.polygon([(u/px,sh.m-v/px) for u,v in zip(np.r_[x-half,(x+half)[::-1]],np.r_[y,y[::-1]])],fill=255);sh.dt.polygon([(u/px,sh.m-v/px) for u,v in zip(np.r_[x-half,(x+half)[::-1]],np.r_[y,y[::-1]])],fill=int(tone))
        for j in range(max(3,int(w/.0011))):
            f=rng.uniform(-1,1);sh.dt.line([(u/px,sh.m-v/px) for u,v in zip(x+half*f,y)],fill=int(np.clip(tone+rng.normal(0,34),50,248)),width=rng.integers(1,3))
        for j in range(2):  # single hairs run on past the clump
            f=rng.uniform(-1,1);z=np.linspace(.55,1.0+.10*rng.random(),16);xx=np.interp(z,k,x)+half.max()*f*(1-.4*z)+.004*rng.normal()*(z-.55)**2*8;sh.line(np.c_[xx,y0-L*z],.0010,np.clip(tone+rng.normal(20,20),70,250))
    write(name,sh)
def main():
    OUT.mkdir(exist_ok=True);rng=np.random.default_rng(99)
    e=hem_edge();sh=Sheet(HEM_W,HEM_H,wrap=True);fill(sh,e)
    # holes: place round the robe in degrees, height, width, height (metres at the drawn scale; the cloth narrows upwards)
    for a,t,w,h in ((14,.335,.070,.052),(-31,.300,.040,.060),(38,.255,.034,.064),(-12,.215,.028,.040),(71,.345,.052,.044),(96,.275,.060,.070),(118,.200,.030,.046),(152,.330,.070,.056),(171,.250,.036,.030),(197,.310,.044,.070),(214,.225,.078,.060),(243,.360,.050,.046),(268,.265,.040,.072),(293,.330,.080,.054),(311,.215,.030,.034)):hole(sh,rng,(a%360)/360*HEM_W,t,w,h)
    # a few splits that start above the hem
    frays(sh,e,rng);write('hem',sh)
    for side in 'LR':
        e=curtain_edge(side);sh=Sheet(CUR_W,CUR_H);fill(sh,e);hole(sh,rng,.12 if side=='L' else .15,.205,.016,.030);frays(sh,e,rng,1.1,.8);write('curtain'+side,sh)
    e=fray_edge();sh=Sheet(FR_W,FR_H,wrap=True);fill(sh,e);frays(sh,e,rng,1.2,.6);write('fray',sh)
    sh=Sheet(.03,.05,.00025)
    for i in range(34):sh.thread(rng,.015+rng.uniform(-.006,.006),.0495,rng.normal(0,.22),-1,rng.uniform(.026,.050),.0014,rng.uniform(90,200),.22)
    write('tuft',sh)
    bell=lambda x:.30+.21*np.maximum(0,1-abs(2*x-1)**1.6)
    hair('shell',HAIR_W,HAIR_H,11,96,bell)
    hair('tail',HAIR_W,HAIR_H,23,84,lambda x:HAIR_H*(tail_edge(x)+.02),body=True)
    hair('locks',.36,.40,12,60,lambda x:.30+.07*np.sin(x*40))
if __name__=='__main__':main()
