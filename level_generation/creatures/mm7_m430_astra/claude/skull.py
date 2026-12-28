"""Head of the wight as one implicit solid (mm, bind pose, x mirrored): a skull under dry skin, joined to Astra's neck and chest.
skull.py <grid mm> <out.npz> [fine]: v (m), f, m (labels), s (1 = skull, 0 = neck). fine = with wrinkles, sutures and veins for the bake.
Measures come from the enlarged sprite (review/lead_native/stand.png, 0.65 mm per pixel of work/tmp/sprite_head.png)."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'scripts')]
import numpy as np
from bvh import Tree,vnorm
from scipy.ndimage import gaussian_filter,map_coordinates
P=Path(__file__).resolve().parents[1];W=P/'work';A=np.array
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def cap(p,a,b,ra,rb=None,sq=(1,1,1)):
    """capsule from a to b, radius ra to rb; sq squeezes the distance per axis (>1 = thinner)"""
    rb=ra if rb is None else rb;a,b=A(a,float),A(b,float);d=b-a;t=np.clip(((p-a)@d)/(d@d),0,1);q=(p-a-t[...,None]*d)*A(sq);return np.sqrt((q*q).sum(-1))-(ra+(rb-ra)*t)
def ell(p,c,r,e=2.):
    q=np.abs(p-A(c,float))/A(r,float);k=(q**e).sum(-1)**(1/e);return (k-1)*min(r)*np.clip(k,.6,1.6)**.0
def poly(u,z,pts):
    """signed distance to a polygon, negative inside"""
    v=A(pts,float);n=len(v);best=np.full(u.shape,1e9,'f4');ins=np.zeros(u.shape,bool)
    for i in range(n):
        a,b=v[i],v[(i+1)%n];e=b-a;t=np.clip(((u-a[0])*e[0]+(z-a[1])*e[1])/(e@e),0,1);best=np.minimum(best,(u-a[0]-t*e[0])**2+(z-a[1]-t*e[1])**2);c=((a[1]>z)!=(b[1]>z))
        if a[1]!=b[1]:ins^=c&(u<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])
    return np.where(ins,-1,1)*np.sqrt(best)
# sockets and nose hole are drawn 4 and 1.5 mm small and rounded by that much
SOCKET=[(53,1679),(45,1677.5),(31,1666.5),(21,1658.5),(19.5,1652),(24,1645),(32,1639.5),(44,1636),(52,1638),(57,1647),(57,1672)]
NOSE=[(0,1629),(2,1627),(4.6,1614),(6,1606),(4,1603.5),(0,1605),(-4,1603.5),(-6,1606),(-4.6,1614),(-2,1627)]
def socket(u,y,z):return poly(u-.10*np.clip(y+133,-3,60),z,SOCKET)-4.
def nose(u,y,z):return poly(u,z,NOSE)-1.5
LIP=34.   # half width of the mouth
def lipline(u):return 1560.5-1.5*(u/LIP)**2-3.8*ss(.55,1.05,u/LIP)+.9*np.sin(u/6.)*np.clip(1-u/LIP,0,1)   # corners a little down
def bowed(u):return -1.5*np.exp(-(u/7.)**2)+.6*np.exp(-((u-14)/8.)**2)                                      # soft notch in the middle of the upper lip
def mouth(u,y,z):
    """slit between dried lips, slightly open, dark inside"""
    h=np.interp(u,[0,12,24,LIP-3,LIP+1],[3.6,3.7,2.7,1.1,-1.]);k=np.abs(z-lipline(u)-.5*bowed(u))-h-.5*bowed(u);return smax(smax(k,y-arch(u)-17,3),-(y+205),3)
def arch(u,a=43.,b=48.,c=-138.):
    """front of the tooth row: y at half width u"""
    return c-b*np.sqrt(np.clip(1-(u/a)**2,0.02,1))
def cheek(y,z):
    """half width of the dried skin from temple to jaw: one slope, no ledge under the cheekbone"""
    w=np.interp(y,[-190,-172,-150,-125,-100,-70,-40,-10],[12,28,46,58,65,67,66,58]);return w*np.interp(z,[1495,1510,1530,1552,1580,1605,1630,1655,1680],[.38,.48,.63,.78,.90,1.03,1.15,1.21,1.22])
def way(p,pts):
    """distance to a line of points (mm) and the wanted height there; a point may carry its own height factor"""
    best=np.full(p.shape[:-1],1e9,'f4');h=np.ones(p.shape[:-1],'f4')
    for a,b in zip(pts[:-1],pts[1:]):
        A_,B_=A(a[:3],float),A(b[:3],float);d=B_-A_;t=np.clip(((p-A_)@d)/(d@d),0,1);q=((p-A_-t[...,None]*d)**2).sum(-1);k=q<best;best=np.where(k,q,best);h=np.where(k,(a[3] if len(a)>3 else 1)*(1-t)+(b[3] if len(b)>3 else 1)*t,h)
    return best,h
def relief(p,d,items):
    """soft rolls (height > 0) and furrows (< 0) in the skin: (points, width, height). Only near the surface"""
    k=np.abs(d)<22;q=p[k];g=np.zeros(len(q),'f4')
    for pts,w,amp,see in items:   # drawn as seen from the front (0) or from the side (1), so the depth of the points does not matter
        ax=A([1,0,1.]) if see==0 else A([0,1.,1]);r,h=way(q*ax,[tuple(A(o[:3])*ax)+tuple(o[3:]) for o in pts]);on=ss(-112,-128,q[...,1]) if see==0 else ss(26,40,q[...,0]);g+=amp*h*on*np.exp(-r/w**2)
    d=d.copy();d[k]-=g;return d
def bow(pts,n=9):
    """the same line, rounded"""
    from scipy.interpolate import CubicSpline
    q=A(pts,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))];return [tuple(o) for o in CubicSpline(k,q)(np.linspace(0,k[-1],n))]
off=lambda pts,a,b,c:[(q[0]+a,q[1]+b,q[2]+c)+tuple(q[3:]) for q in pts]
F1=[(56,-133,1604,.3),(52,-146,1585,1),(49,-149,1562,1),(46,-139,1541,1),(43,-128,1527,.2)]     # bent fold from the cheekbone to the corner of the jaw, in front of the hollow
F2=[(66,-92,1602,.3),(63,-93,1583,1),(59,-97,1561,1),(53,-108,1541,1),(46,-122,1525,.3)]        # the one behind it, on the edge of the muscle; both meet at the jaw
E1=[(65,-137,1688,.25),(78,-119,1675,1),(85,-101,1658,1),(88,-76,1648,.4)]        # one oblique crease from the upper corner of the socket to the ear
E2=[(70,-124,1655,.3),(79,-108,1643,1),(84,-88,1636,.4)]
F1,F2,E1,E2=[bow(q) for q in (F1,F2,E1,E2)]
# x (signed), z, height factor: broken rolls over the brow, five rows, none runs across
BROW=[[(-29,1703,.2),(-15,1695,1),(-3,1690,.6)],[(3,1691,.5),(15,1697,.9),(26,1704,.2)],[(-44,1710,.2),(-31,1714,.9),(-18,1709,1),(-7,1703,.3)],[(5,1704,.2),(20,1711,.9),(35,1711,.5),(45,1707,.1)],[(-26,1723,.2),(-11,1719,.8),(4,1716,.9),(17,1721,.2)],[(23,1723,.2),(36,1726,.7),(47,1720,.1)],[(-41,1729,.1),(-27,1733,.7),(-9,1729,.6),(4,1732,.1)],[(9,1735,.2),(23,1737,.5),(34,1735,.1)]]
def frown(v):
    v=back(v);x,y,z=v.T;d=np.zeros(len(v));k=np.flatnonzero((y<-110)&(z>1675));q=v[k]*[1,0,1]
    for i,l in enumerate(BROW):
        p=bow([(a,0,b,c) for a,b,c in l])
        for w,o,amp in ((3.9,0,2.2),(2.7,-5.4,-2.3)):r,h=way(q,off(p,0,0,o));d[k]+=amp*h*np.exp(-r/w**2)*(1-.12*(i%3))
    return d*ss(-110,-125,y)
SKIN_=[(F1,6.5,3.4,1),(off(F1,0,-12,-3),7,-1.8,1),(F2,6.5,3.6,1),(off(F2,0,13,-6),7.,-2.6,1),([(62,-120,1598,.4),(58,-121,1577,1),(53,-123,1556,1),(48,-125,1540,.3)],8.5,-3.6,1),
    (E1,3.5,-6.,1),(off(E1,0,-4,-10),6.,2.4,1),(off(E1,0,2,10),7,2.2,1),(E2,3.8,-1.4,1),(off(E2,0,0,-8),5.5,1.4,1),
    ([(8,0,1676,1),(9.5,0,1690,.5)],3.2,-2.4,0),([(0,0,1668,1),(0,0,1686,.5)],4.5,1.8,0),([(31,0,1600,.3),(40,0,1583,1),(43,0,1560,.6)],4.5,-2.0,0)]
# the game mesh gets the same folds wider and lower: its edges are 8 to 12 mm long, narrow grooves came out as splinters at the temple
SOFT=[(F1,8.5,2.8,1),(F2,8.5,2.8,1),(off(F2,0,14,-6),8.5,-1.8,1),([(62,-120,1598,.4),(58,-121,1577,1),(53,-123,1556,1),(48,-125,1540,.3)],10,-3.6,1),(E1,7.5,-3.2,1),(off(E1,0,2,13),9,1.8,1),(off(E1,0,-4,-13),8.5,1.5,1),
    ([(0,0,1668,1),(0,0,1686,.5)],6,1.2,0),([(31,0,1600,.3),(40,0,1583,1),(43,0,1560,.6)],6.5,-1.6,0)]
FINE=False
def skull(p,carved=True):
    u,y,z=p[...,0],p[...,1],p[...,2]
    d=ell(p,(0,-58,1682),(87,105,88),2.1)
    d=smax(d,.70*(-y)+.714*z-1331.,18)                                             # the forehead slopes back in one line, as the sprite's side view shows
    # brow: two swellings that fall towards the nose; brow and bridge of the nose stand back
    b=cap(p,(3,-139,1671),(36,-136,1689),8,8);b=smin(b,cap(p,(36,-136,1689),(60,-126,1687),8,8),11);d=smin(d,b,16)
    # the tooth region bulges forward past the brow, the face above it stands back
    fr=np.interp(z,[1535,1555,1580,1597,1612,1640,1670],[55,55,54,50,43,38,34]);wd_=np.interp(z,[1540,1560,1590,1625],[41,42,42,46])
    m=smax((np.sqrt((u/wd_)**2+((y+132)/fr)**2)-1)*42,np.abs(z-1585)-40,18);d=smin(d,m,13)
    d=smin(d,ell(p,(0,-131,1656),(19,27,34)),7);d=smin(d,cap(p,(0,-143,1674),(0,-159,1634),8,6.5),11)     # what is left of the nose
    d=smin(d,cap(p,(17,-156,1634),(25,-168,1602),7,6),12)
    # one skin from temple over cheek and jaw joint to the jaw line
    c=(u-cheek(y,z))*.9;c=smax(c,(1509+.33*(y+110))-z,10);c=smax(c,z-1690,26);c=smax(c,np.abs(y+98)-70,16);d=smin(d,c,24)
    d=smin(d,cap(p,(62,-124,1688),(62,-131,1640),7,8),12)                         # outer rim of the socket
    # cheekbone: under the socket and on towards the ear, soft edges
    z_=smin(cap(p,(47,-146,1621),(63,-132,1626),7,8),cap(p,(63,-132,1626),(74,-92,1628),8.5,6),14);z_=smin(z_,cap(p,(74,-92,1628),(74,-70,1626),5,2),12);d=smin(d,z_,24)
    # jaw: chin, then a thin edge that rises in a slope to the ear; a flat muscle on it
    j=ell(p,(0,-166,1519),(26,28,23),2.4);j=smin(j,cap(p,(15,-168,1513),(34,-112,1519),10,8.5),14);j=smin(j,cap(p,(34,-112,1519),(45,-62,1540),8.5,7.5),16);j=smin(j,cap(p,(45,-62,1540),(54,-40,1574),7,5),16);d=smin(d,j,18)
    d=smin(d,ell(p,(47,-72,1576),(13,20,32)),18)
    d=smin(d,ell(p,(69,-36,1598),(15,24,24)),18)          # flesh between the joint of the jaw and the ear, the lobe grows out of it
    # hollows: temple, cheek in front of the muscle, under the lower lip
    d=smax(d,-ell(p,(105,-106,1668),(27,33,24)),24);d=smax(d,-ell(p,(77,-126,1578),(17,17,22)),18);d=smax(d,-cap(p,(0,-209,1540),(26,-199,1541),9,7),12)
    d=relief(p,d,SKIN_ if FINE else SOFT)
    # dried lips, thin and shrunken, a groove round them
    t=np.minimum(u,LIP+2);yy=arch(t);r=np.interp(u,[0,20,LIP+2],[4.2,3.6,.6]);R_=np.interp(u,[0,20,LIP+2],[7.6,6.8,3.])
    for s_ in (1,-1):d=smin(d,np.sqrt((y-yy-2.6)**2+(z-lipline(t)-s_*R_-(bowed(t) if s_>0 else 0))**2+(u-t)**2)-r,10)
    # notch in the chin, open to below; torn lower edge of the jaw
    d=smax(d,-cap(p,(0,-150,1478),(0,-203,1520),16.,2.2),3.)
    for a,b,c,r in ((16,-188,1489,4.),(29,-166,1492,5),(38,-136,1499,5),(45,-108,1505,4.6)):d=smax(d,-ell(p,(a,b,c),(r,r*1.5,r*1.5)),5)
    if not carved:return d
    k=nose(u,y,z)+.10*(y+162);d=smax(d,-smax(k,y+140,3),2.2)
    k=socket(u,y,z)+.20*np.clip(y+133,-3,60);k=smax(k+1.,(y+84),6);d=smax(d,-k,3.)      # walls close in towards the back
    d=smax(d,-mouth(u,y,z),1.8);return d
def ear(p):
    """thin shell, turned out at the back; rim, bowl, lobe"""
    a=np.radians(25);c=A([87.5,-33,1623.]);q=(p-c)/1.19;t=np.radians(-9);Y=q[...,1]*np.cos(t)+q[...,2]*np.sin(t);Z=-q[...,1]*np.sin(t)+q[...,2]*np.cos(t);X=q[...,0]*np.cos(a)-Y*np.sin(a);Y=q[...,0]*np.sin(a)+Y*np.cos(a);Y=Y-6
    hw=np.interp(Z,[-32,-16,10,24,34],[9,14,20,19,11]);r=np.sqrt((Y/hw)**2+(np.clip(abs(Z)-14,0,None)/19)**2);e=(r-1)*12.5
    disc=smax(e,abs(X+1.5)-2.4,3);rim=np.sqrt((e+3)**2+(X-2)**2)-3.6;rim=np.where(Z<-14,rim+ss(-14,-24,Z)*3,rim);inner=np.sqrt((e+10.5)**2+(X-.5)**2)-2.3;inner=inner+4*ss(0,-12,Z);lobe=ell(np.stack([X,Y,Z],-1),(0,-3,-26),(5,9,9))
    d=smin(disc,rim,3);d=smin(d,inner,2.5);d=smin(d,lobe,5);tragus=ell(np.stack([X,Y,Z],-1),(1,-15,-4),(5,5,8));d=smin(d,tragus,4);return 1.19*smax(d,-ell(np.stack([X,Y,Z],-1),(6,-4,-5),(7,8,11)),3)
BK=20.   # mm, the whole head further back than the neck joint asks for (side outline against the sprite)
back=lambda p:p-A([0,BK,0],'f4')
_old=None
def old(p):
    global _old
    if _old is None:
        q=np.load(W/'Visage.npz');_old=Tree(q['v'].astype(float)*1000,q['f'])
    d,i,q,w,n=_old.near(p,60.);d=np.minimum(d,60.);return np.where((((p-q)*n).sum(1)<0)&(d<59),-d,d)
CHEST=[([(11,1441,.7),(38,1452,1),(72,1465,1),(104,1470,.5)],6.5,6.),([(20,1462,.4),(45,1473,1),(75,1484,.5)],8,-4.),([(16,1430,.5),(45,1437,1),(85,1449,.6)],6,-3.2)]+[([(13,1418-24*i,.6),(40,1410-25*i,1),(72,1412-26*i,.8)],5.5,3.4) for i in range(5)]+[([(15,1406-24*i,.5),(42,1398-25*i,1),(72,1400-26*i,.8)],5.,-2.6) for i in range(5)]+[([(0,1432,.4),(0,1400,1),(0,1320,1)],6,-2.4)]
def neck(p):
    u,y,z=p[...,0],p[...,1],p[...,2];sh=p.shape[:-1]
    d=np.full(sh,60.,'f4');k=(z<1520)&(z>1280);d[k]=old(p[k]);d=smax(d,z-1500-.55*(y+60),22)          # Astra's chest and lower neck
    # shoulders under the collar: Astra's neck closes on itself below the old neckline, its underside came out as a second, crumpled skin
    H=np.interp(u,[0,70,90,110,125,140],[1480,1479,1473,1457,1448,1436])-np.where(y>30,((y-30)/20)**2*np.interp(u,[0,40,90,125],[50,22,12,8]),18*(np.clip(10-y,0,None)/60)**2)
    yo=smax((z-H)*.85,(np.sqrt(np.sqrt((u/127)**4+((y+15)/80)**4))-1)*80,6);d=smin(d,np.maximum(yo,1345-z),10)
    s_=np.abs(d)<16;q=p[s_];g=np.zeros(len(q),'f4');on=ss(-45,-60,q[...,1])       # collar bones, breastbone and ribs under the skin of the open neckline
    for pts,w,amp in CHEST:r,k_=way(q*A([1,0,1.]),[(a,0,b,c) for a,b,c in pts]);g+=amp*k_*on*np.exp(-r/w**2)
    d[s_]-=g
    c=.0+np.interp(z,[1440,1500,1600],[-46,-44,-50]);c=c+BK*ss(1475,1575,z);n=np.sqrt((u/np.interp(z,[1480,1520,1590],[43,38,44]))**2+((y-c)/np.interp(z,[1480,1520,1590],[42,37,42]))**2);n=(n-1)*38;n=smax(n,abs(z-1530)-75,10);d=smin(d,n,10)
    d=smin(d,cap(p,(50,-50+BK,1600),(16,-88,1452),8.5,6.5),13)      # sternomastoid as a cord
    d=smin(d,cap(p,(0,-92+.6*BK,1518),(0,-86,1470),9,8),9)          # windpipe
    return d
def solid(p):
    q=back(p);s=smin(skull(q),ear(q),2.5);n=neck(p);return smin(s,n,9),n-s
def grid(h,z0=1285.):
    x=np.arange(-2,int(130/h)+3)*h;y=np.arange(-204,76+h,h);z=np.arange(z0,1782+h,h);D=np.empty((len(x),len(y),len(z)),'f4');S=np.empty_like(D)
    for i in range(0,len(x),8):
        g=np.stack(np.meshgrid(np.abs(x[i:i+8]),y,z,indexing='ij'),-1).astype('f4')
        D[i:i+8],S[i:i+8]=solid(g)
    k=int(round(-x[0]/h));D=np.concatenate([D[:k:-1],D[k:]]);S=np.concatenate([S[:k:-1],S[k:]]);x=np.concatenate([-x[:k:-1],x[k:]]);D[0]=D[-1]=9;D[:,0]=D[:,-1]=9;D[:,:,0]=D[:,:,-1]=9;return x,y,z,D,S
def nets(x,y,z,D):
    """naive surface nets"""
    s=D<0;c=np.zeros(tuple(n-1 for n in D.shape),'u1')
    for i in (0,1):
        for j in (0,1):
            for k in (0,1):c+=s[i:s.shape[0]-1+i,j:s.shape[1]-1+j,k:s.shape[2]-1+k]
    I=np.argwhere((c>0)&(c<8));idx=np.full(c.shape,-1,'i4');idx[tuple(I.T)]=np.arange(len(I));acc=np.zeros((len(I),3));cnt=np.zeros(len(I));cor=A([(i,j,k) for i in (0,1) for j in (0,1) for k in (0,1)])
    for a in range(8):
        for b in range(a+1,8):
            if abs(cor[a]-cor[b]).sum()!=1:continue
            p,q=I+cor[a],I+cor[b];da,db=D[tuple(p.T)],D[tuple(q.T)];k=(da<0)!=(db<0);t=(da[k]/(da[k]-db[k]))[:,None];acc[k]+=p[k]*(1-t)+q[k]*t;cnt[k]+=1
    g=acc/cnt[:,None];v=np.stack([np.interp(g[:,i],np.arange(len(a)),a) for i,a in enumerate((x,y,z))],1);F=[]
    for ax in range(3):
        o=[0,0,0];o[ax]=1;hi=tuple(slice(o[i],None) for i in range(3));lo=tuple(slice(0,D.shape[i]-o[i]) for i in range(3));e=np.argwhere(s[lo]!=s[hi]);b,c_=[(1,2),(2,0),(0,1)][ax];e=e[(e[:,b]>0)&(e[:,c_]>0)]
        def at(db,dc):q=e.copy();q[:,b]-=db;q[:,c_]-=dc;return idx[tuple(q.T)]
        q=np.stack([at(1,1),at(0,1),at(0,0),at(1,0)],1);inv=~s[tuple(e.T)];q[inv]=q[inv][:,::-1];F+=[q[:,[0,1,2]],q[:,[0,2,3]]]
    return v,np.vstack(F)
def relax(v,f,n=2):
    from scipy.sparse import coo_matrix
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]);g=coo_matrix((np.ones(len(e)),e.T),shape=(len(v),)*2).tocsr();g=((g+g.T)>0).astype(float);d=np.asarray(g.sum(1)).ravel()[:,None]
    for lam in (.5,-.53)*n:v=v+lam*(g@v/d-v)
    return v
def label(p,s):
    """p = points in mm, s = 1 on the skull"""
    z=p[:,2];w=back(p);u,y=abs(p[:,0]),w[:,1];q=np.c_[u,w[:,1:]];k=socket(u,y,z)+.22*np.clip(y+137,-20,60);cut=skull(q,False)<-2.6;Y=p[:,1]
    return np.select([cut&(k<4)&(y<-68),cut&(nose(u,y,z)+.1*(y+162)<3)&(y<-128),cut&(mouth(u,y,z)<2.5)&(y<-120),
        (ear(q)<1.2)&(u>83),s>.5,(z>1436)&(abs(u-14-.35*(z-1430))<10)&(Y<-31),(z<1444)&(Y<-67)],['Socket','Nose','Mouth','Ear','Skull','Tendon','Ribs'],'Throat')
def noise3(p,fr,seed):
    g=gaussian_filter(np.random.default_rng(seed).normal(size=(48,)*3),1.,mode='wrap')*4;return map_coordinates(g,(p*fr).T,order=1,mode='grid-wrap')
def line(p,pts,w,axis=(0,2)):
    """distance profile of a groove along a polyline seen along the third axis"""
    q=p[:,axis];best=np.full(len(p),9e9);pts=A(pts,float)
    for a,b in zip(pts[:-1],pts[1:]):
        e=b-a;t=np.clip(((q-a)@e)/(e@e),0,1);best=np.minimum(best,((q-a-t[:,None]*e)**2).sum(1))
    return np.exp(-best/w**2)
def detail(p,lab):
    """mm along the normal: broken frown lines, crack behind the brow, sutures, dry folds in cheek and throat, pores"""
    p=back(p);x,y,z=p.T;u=abs(x);d=np.zeros(len(p));r=np.random.default_rng(7);front=ss(-95,-125,y);top=ss(1688,1697,z-.0*u)
    for i in range(26):  # fine creases that follow the frown and the forehead, short and broken
        c=r.uniform(-58,58);h=r.uniform(1694,1748);L=r.uniform(5,15);t=np.linspace(-1,1,5);q=np.c_[c+L*t,h+3.5*np.sin((c+L*t)/15+i)+r.normal(0,.6,5)];g=line(p,q,.9);d+=front*(-.8*g+.35*line(p,q+[0,2.],1.5))*r.uniform(.5,1.1)
    for s in (-1,1):
        side=(x*s>0)*1.
        for j in range(22):    # thin creases on temple, cheek and jaw muscle, along the folds
            zone=r.integers(3)
            if zone==0:a,b=r.uniform(-128,-85),r.uniform(1650,1690);k=[(a,b),(a+14,b-8),(a+30,b-13)]
            elif zone==1:a,b=r.uniform(-148,-105),r.uniform(1575,1612);k=[(a,b),(a+4,b-14),(a+1,b-30)]
            else:a,b=r.uniform(-104,-62),r.uniform(1565,1622);k=[(a,b),(a+6,b-13),(a+16,b-26)]
            g=line(p,k,.95,(1,2));d+=side*ss(34,46,u)*r.uniform(.5,1.1)*(-.85*g+.4*line(p,A(k)+[2.2,0],1.6,(1,2)))
        for j in range(9):     # lips drawn together: short upright creases, not over the slit
            a=r.uniform(1,40);k=[(a*s,1549+r.uniform(-3,3)),(a*s+r.normal(0,2.5),1556.5)] if j%2 else [(a*s,1573),(a*s+r.normal(0,2.5),1581+r.uniform(-3,4))];d+=front*r.uniform(.15,.5)*(-1.0*line(p,k,1.3)+.3*line(p,A(k)+[2,0],1.7))
        for j in range(4):    # veins on the temple
            k=[(-70-9*j+r.normal(0,3),1660)]
            for m in range(6):k.append((k[-1][0]+r.normal(0,5),k[-1][1]+13))
            d+=side*ss(60,72,u)*.45*line(p,k,1.5,(1,2))
    gro=np.isin(lab,['Throat','Tendon']);w=z-.35*u;d+=gro*ss(1440,1470,z)*(.9*np.sin(w/3.6+1.6*np.sin(u/8)+.8*np.sin(x/5.))*ss(-60,-85,y)*.6)
    keep=np.where(np.isin(lab,['Socket','Nose','Mouth']),.25,1);d=d*keep+.42*noise3(p,.07,1)+.14*noise3(p,.5,2)+.12*noise3(p,1.1,3);return d
# ---- teeth: centre and width of each tooth of a half row, upper and lower
def rows(w):w=A(w,float);return np.cumsum(w)-w/2,w
UP=rows([9.4,7.4,8.6,7.6,7.0]);LO=rows([6.4,6.8,7.6,7.8,7.6]);TEETH_C,TEETH_W=UP
def teeth(n=1):
    """boxes that taper to the root; n = subdivisions (1 = game: front, sides and cutting edge). -> v (mm), f"""
    V=[];F=[];r=np.random.default_rng(3);off=0
    for (C,Wd),z0,z1,up in ((UP,1588,1571.5,1),(LO,1554,1570,0)):
        for s in (-1,1):
            for i,(c,w) in enumerate(zip(C,Wd)):
                zt=z1+r.uniform(-.9,.9)*1.+(0 if i!=2 else (-1.6 if up else 1.2));zz=z0+((-1 if up else 1)*.0)-(abs(c)/40)**2*(5 if up else -3)*1.
                zt-=(abs(c)/40)**2*3.2;tilt=r.uniform(-.7,.7);wd=w*.94/2;rt=wd*.74
                def pt(a,t,b):   # a across -1..1, t root 0..1 edge, b depth 0 front..1 back
                    h=rt+(wd-rt)*min(1,t*1.6);X=s*(c+a*h+tilt*t);y=arch(abs(X),43.5,51.5,-137.)+3.2+(1.2*(1-t))+6.5*b+1.3*a*a*(1 if n==1 else 1)-.9*np.sin(np.pi*min(t,1))*(1-a*a);return X,y,zz+(zt-zz)*t
                if n==1:
                    ring=[pt(-1,0,.55),pt(0,0,0),pt(1,0,.55),pt(-1,1,.55),pt(0,1,.05),pt(1,1,.55),pt(0,1,.75)];f=[(0,1,4),(0,4,3),(1,2,5),(1,5,4),(3,4,6),(4,5,6)]
                else:
                    a=np.linspace(-1,1,n);t=np.linspace(0,1,n);ring=[];f=[]
                    prof=[(q,0.) for q in t]+[(1,q) for q in np.linspace(.1,.8,4)]
                    for t_,b in prof:
                        for a_ in a:
                            X,y,z=pt(a_,t_,0);y+=.55*3.2*abs(a_)**3+6.5*b;z+=(1 if up else -1)*(.9*abs(a_)**4*(t_>.8)+ (b*b*2));ring.append((X,y,z))
                    for i_ in range(len(prof)-1):
                        for j in range(n-1):k=i_*n+j;f+=[(k,k+1,k+n+1),(k,k+n+1,k+n)]
                v=A(ring);f=A(f);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
                if nn[0,1]>0:f=f[:,::-1]
                V.append(v);F.append(f+off);off+=len(v)
    return np.vstack(V),np.vstack(F)
def make(h,fine=False,z0=1285.):
    global FINE;FINE=fine
    x,y,z,D,S=grid(h,z0);v,f=nets(x,y,z,D);g=np.stack([np.interp(v[:,i],a,np.arange(len(a))) for i,a in enumerate((x,y,z))]);s=ss(-7,7,map_coordinates(S,g,order=1));v=relax(v,f,1)
    lab=label(v,s);keep=~np.isin(lab,['Socket','Nose','Mouth']);v=v+vnorm(v,f)*(frown(v)*keep)[:,None]
    if fine:v=v+vnorm(v,f)*detail(v,lab)[:,None]
    return v,f,lab,s
if __name__=='__main__':
    h=float(sys.argv[1]);v,f,lab,s=make(h,len(sys.argv)>3);c=v[f].mean(1);fl=label(c,s[f].mean(1))
    np.savez(sys.argv[2],v=v/1000,f=f,m=fl,s=s);print(len(v),len(f),dict(zip(*[q.tolist() for q in np.unique(fl,return_counts=True)])))
