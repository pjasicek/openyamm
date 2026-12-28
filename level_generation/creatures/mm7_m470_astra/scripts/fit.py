"""Fit one continuous MakeHuman skin to the ghoul's rest skeleton. Units are mm."""
from rig import *
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from numpy.linalg import norm

def mm(q): return q[:,[0,2,1]]*[1000,1000,-1000]
def ramp(a,b,t):
    v=np.clip((t-a)/(b-a),0,1)
    return v*v*(3-2*v)
def g(t,w): return np.exp(-(t/w)**2)
def align(a,b):
    v=np.cross(unit(a),unit(b))
    return Rotation.from_rotvec(unit(v)*np.arctan2(norm(v),unit(a)@unit(b))).as_matrix()

data=np.load(W/'base.npz')
n=len(data['g_body'])
v=mm(data['co'][:n])
f=data['faces']
f=f[(f<n).all(1)]
assert np.all(np.diff(np.sort(f,axis=1),axis=1)>0)
tree=cKDTree(v)
mirror=tree.query(v*[-1,1,1])[1]
T=data['T']
target=lambda key:mm(T[list(data['tn']).index(key),:n])
ears=sum(target(k+'-ear-flap-incr') for k in ('l','r'))
tips=sum(target(k+'-ear-shape-pointed') for k in ('l','r'))
for k in ('l','r'):
    v+=.57*target(k+'-cheek-bones-incr')+.58*target(k+'-cheek-volume-decr')
v+=.38*target('chin-prominent-incr')+.35*target('chin-width-incr')
bn=list(data['bn'])
H0=dict(zip(bn,mm(data['head'])))
T0=dict(zip(bn,mm(data['tail'])))
wt=data['W'][:n].astype(float)
wt/=wt.sum(1,keepdims=True)
skin=np.zeros((n,len(names)))
# Rest-pose warp through the skeleton. Preserve MPFB's shoulder and armpit gradients.
x,y,z=v.T
body=v.copy()
body[:,0]*=np.interp(y,[0,1000,1120,1360,1470,1530],[.85,.88,.90,.86,.88,1.04])
body[:,1]=np.interp(y,[0,80,525,960,1120,1310,1429,1510,1600,1785],[0,82,503,923,1078,1254,1367,1430,1513,1700])
body[:,2]=(z-np.interp(y,[0,920,1100,1350,1460,1600],[0,21,34,24,18,0]))*.90
face=body.copy()
xa=abs(x)
front=ramp(57,114,z)
face[:,0]=x*1.065
face[:,1]=y-78-front*(12*g(y-1560,42)+6*g(y-1600,50))
face[:,2]=z*1.045-14+front*(15*g(y-1559,28)-10*g(y-1636,34))
# Elongate the helix, rotate the bowl out and lift the outer tip.
ear=ramp(.15,5,norm(ears,axis=1))
flared=v+ears*1.45+tips*1.65
dx=flared[:,0]*np.sign(x)-68
h=flared[:,1]-1640
depth=flared[:,2]-44
earpos=np.c_[np.sign(x)*(73+1.26*dx+ .79*h-.71*depth),1557+1.58*h+.36*dx,37-1.08*dx+.9*depth-.31*h]
face+=ear[:,None]*(earpos-face)
face[:,0]*=1-.075*g(y-1683,26)*g(z-95,51)+.06*g(y-1640,22)*g(z-109,35)
# Carve the orbital plane and zygomatic arch into the existing skin.
face[:,2]+=front*(9*g(y-1679-.35*xa,12)*g(xa-29,30)-13*g(y-1668-.32*(xa-31),16)*g(xa-32,21)
                   +9*g(y-1640-.17*xa,11)*g(xa-48,20)-10*g(y-1612,24)*g(xa-50,16))
# Draw the nose into a short piriform fossa with a raised bone edge.
r=np.hypot(x/(14-.24*np.clip(y-1634,-8,14)),(y-1632)/12)
nose=front*ramp(135,154,z)*ramp(2.2,1.12,r)
face[:,2]+=nose*(141+5*g(r-1,.24)-17*ramp(1.05,.60,r)-face[:,2])
face[:,1]+=nose*4
b=ramp(1470,1550,y)
body+=(face-body)*b[:,None]
def add_weight(w,k):
    skin[:,names.index(k)]+=w
dst=np.zeros_like(body)
used=np.zeros(n)
def assign(bones,k,q):
    u=wt[:,[bn.index(i) for i in bones]].sum(1)
    dst[:]+=q*u[:,None]
    used[:]+=u
    add_weight(u,k)
for side,s in SIDES:
    tail='.'+side
    pre='B_'+side+'_'
    def from_mh(a): return H0[a+tail]
    def to(a): return joints[pre+a]
    def limb(a,b,c,e,r):
        vec=from_mh(b)-from_mh(a)
        end=to(e)-to(c)
        u=unit(vec)
        mat=align(vec,end)@(r*np.eye(3)+(norm(end)/norm(vec)-r)*np.outer(u,u))
        assign([a+tail,a[:-1]+'2'+tail],pre+c,(v-from_mh(a))@mat.T+to(c))
    limb('upperleg01','lowerleg01','Thigh','Calf',.94)
    limb('lowerleg01','foot','Calf','Foot',.89)
    limb('upperarm01','lowerarm01','UpperArm','Forearm',.92)
    limb('lowerarm01','wrist','Forearm','Hand',.83)
    assign(['shoulder01'+tail,'clavicle'+tail],pre+'Clavicle',body)
    foot=(v-from_mh('foot'))*[1.10,1,.95]+to('Foot')
    foot[:,2]+=.64*np.maximum(0,z-157)
    foot[:,1]=np.maximum(0,y-.8)+9*ramp(0,93,y)
    assign([k for k in bn if k.endswith(tail) and k.startswith(('foot','toe'))],pre+'Foot',foot)
    kn=A([from_mh('finger%d-1'%i) for i in range(2,6)])
    src=frame(kn[0]-kn[-1],kn.mean(0)-from_mh('wrist'))
    palm=frame(Z,-Y)@np.diag([1.37,.82,1.20])@src.T
    palmv=(v-from_mh('wrist'))@palm.T+to('Hand')
    assign([k for k in bn if k.endswith(tail) and k.startswith(('metacarpal','wrist'))],pre+'Hand',palmv)
    for i in range(5):
        digit='Finger'+str(i)
        direction=unit(to(digit+'1')-to(digit))
        for j in range(3):
            old=f'finger{i+1}-{j+1}'+tail
            new=digit+(str(j) if j else '')
            length=[51,43,35][j]*[.90,1,1.08,1,.84][i]
            vec=T0[old]-H0[old]
            scale=1.09 if i else 1.14
            m=align(palm@vec,direction)@palm
            m=scale*(np.eye(3)-np.outer(direction,direction))@m+length*np.outer(direction,unit(vec))/norm(vec)
            assign([old],pre+new,(v-H0[old])@m.T+to(new))
dst+=body*(1-used[:,None])
for i in np.flatnonzero(used<.999999):
    weights=trunk(dst[i])
    if y[i]>1550 or ear[i]>.01: weights='B_Head'
    if isinstance(weights,str): weights={weights:1}
    for b,a in weights.items(): skin[i,names.index(b)]+=a*(1-used[i])
# Retain the outer lip and eyelid loops. Remove the hidden deep bags and return
# those same loops into the jaw and orbits, with a continuous turned edge.
# MPFB landmarks shared with mm7_m422_opus.
half=A([468,7224,7221,7218,7213,11955,7209,7177,7176,7190,
        10401,7188,7189,10374,7203,7198,7231,7237,7243,494])
lip=np.r_[half,mirror[half[-2:0:-1]]]
eye=A([11466,11467,11468,11469,11470,11471,11472,11473,11474,11742,11475,11476,11477,11478,
        11479,11480,11481,11743,11482,11489,11488,11487,11486,11490,11485,11484,11483,11465])
loops=[lip,eye,mirror[eye]]
def edges(f):return f.flatten(),np.roll(f,1,1).flatten()
def graph(f,n):
    i,j=edges(f)
    return coo_matrix((np.ones(len(i)),(i,j)),shape=(n,n)).tocsr()
a=graph(f,n)
assert all(np.all(a[r,np.roll(r,1)]==1) for r in loops)
rim=np.concatenate(loops)
keep=np.ones(n,bool)
keep[rim]=False
_,comp=connected_components(a[keep][:,keep],directed=False)
keep[keep]=comp==np.bincount(comp).argmax()
keep[rim]=True
f=f[keep[f].all(1)]

def lips(u,sg):
    return np.c_[59*np.sin(1.31*u),1509+12*u*u+sg*19*(1-u**4)**.61+1.8*np.sin(u*21+sg)+.8*np.sin(12*u),
                 94+56*np.cos(u*1.31)]
lipgoal=lips(np.r_[np.linspace(0,1,12),np.linspace(1,0,9)[1:]],np.r_[np.ones(12),-np.ones(8)])
goal=[np.vstack([lipgoal,lipgoal[-2:0:-1]*[-1,1,1]])]
for s in (1,-1):
    q=v[eye]
    ang=np.unwrap(np.arctan2((q[:,1]-1667.7)/5,(q[:,0]-30.8)/14))
    u=np.cos(ang)
    goal.append(np.c_[s*(33+18*u),1589+7*u+6.6*np.sin(ang),120-4*u-4*u**2])
goal=np.vstack(goal)
# Fair the transitions in mesh space while pinning the aperture contours.
a=graph(f,n)
L=diags(a.sum(1).A1)-a
free=keep&(y>1540)&(z>83)&(xa<68)
free[rim]=False
d=np.zeros_like(dst)
d[rim]=goal-dst[rim]
A2=(L.T@L+.0004*diags(np.ones(n))).tocsr()
d[free]=spsolve(A2[free][:,free],-(A2@d)[free])
dst+=d
def smooth(mask,steps,amount):
    i=np.flatnonzero(mask&keep)
    mat=a[i].multiply(1/a[i].sum(1)).tocsr()
    for _ in range(steps): dst[i]+=amount*(mat@dst-dst[i])
smooth((y>850)&(y<1010)&(xa<80),40,.60)
smooth((y>1260)&(y<1360)&(abs(xa-97)<38)&(z>88),18,.55)
smooth((y>1530)&(y<1680)&(z>98)&free,3,.32)
# Unwrap round the jaw, then grow each successive loop outwards from the lip.
band=(y>1564)&(y<1619)&(z>83)&free
arc=np.arctan2(dst[:,0],dst[:,2]-94)
rad=np.hypot(dst[:,0],dst[:,2]-94)
field=np.c_[arc,dst[:,1],rad]
field[band]=spsolve(L[band][:,band],-L[band][:,~band]@field[~band])
angle,h,radius=field[band].T
from scipy.sparse.csgraph import dijkstra
dist=dijkstra(a,indices=lip,min_only=True)[band]
u=angle/1.31
w=(h-1509-12*np.minimum(1,u*u))/18
rho=(u**4+w**2)**.5
gain=np.maximum(1,(1+np.minimum(.45,dist*.059))/np.maximum(.01,rho))
angle*=gain**.5
h=1509+12*np.minimum(1,(angle/1.31)**2)+18*w*gain
radius+=2.6+1.6*np.cos(5*angle)
dst[band]=np.c_[radius*np.sin(angle),h,94+radius*np.cos(angle)]
# Ease out the soft nose cartilage then sink the nasal floor.
nostril=(y>1618)&(y<1650)&(z>137)&(xa<23)&free
nostril|=(dst[:,1]>1536)&(dst[:,1]<1575)&(dst[:,2]>111)&(abs(dst[:,0])<25)&free
smooth(nostril,50,.61)
nx,ny,nz=dst[nostril].T
r=np.hypot(nx/(12.5-.42*np.clip(ny-1552,-11,11)),(ny-1552)/13.5)
# Separate recessed fossae and a narrow septum below the bridge.
nz+=ramp(1.7,1.08,r)*(141+6*g(r-1,.25)-22*ramp(1.03,.51,r)+15*g(nx,2.1)*g(ny-1548,9)-nz)
dst[nostril,2]=nz
hx,hy,hz=dst.T
outer=ramp(34,63,abs(hx))*ramp(-29,46,hz)*(1-ear)
hx*=1+outer*(-.12*g(hy-1622,51)+.079*g(hy-1565,19)-.119*g(hy-1460,39))
hz+=ramp(98,120,hz)*g(abs(hx)-22,25)*(10*g(hy-1603-.27*abs(hx),8)-4*g(hy-1586,11))
# Keep the narrow skull firmly seated on its tendons.
dst[:,1]-=10*g(y-1555,31)*front
dst[:,0]*=1+.09*g(y-1567,21)*front
# Separate material regions on the same closed surface.
fs=f.tolist()
paint=['']*len(f)
for k,ring in enumerate(loops):
    if not a[ring[0],ring[1]]:ring=ring[::-1]
    center=dst[ring].mean(0)
    start=dst[ring]
    prev=ring
    for fac,deep,mat in ([(.92,-9,'Gum'),(.89,-24,'Hollow'),(.49,-47,'Hollow')] if k==0 else
                          [(.97,-2,'Bone'),(.77,1.5,'Eye'),(.32,4,'Eye')]):
        p=center+(start-center)*[fac,fac,1]+deep*Z
        curr=np.arange(len(p))+len(dst)
        dst=np.vstack([dst,p])
        skin=np.vstack([skin,skin[ring]])
        for t in range(len(ring)):
            fs.append([prev[t-1],prev[t],curr[t],curr[t-1]])
            paint.append(mat)
        prev=curr
    for t in range(1,len(prev)-1):
        fs.append([prev[0],prev[t],prev[t+1],prev[t+1]])
        paint.append(mat)
fs=A(fs)
u,inv=np.unique(fs.ravel(),return_inverse=True)
fs=inv.reshape(-1,4)
dst=dst[u]
skin=skin[u]
# The front and rear leather panels open between the rows of eyelets.
cent=dst[fs].mean(1)
cx,cy,cz=cent.T
top=1068+np.minimum(1,abs(cx)/67)*190-95*np.clip(abs(cx)/151,0,1)**4
arm=np.flatnonzero([any(k in name for k in ('Arm','Forearm','Hand','Finger')) for name in names])
cloth=((cy>92)|(cz<8+.16*cy))&(cy<top)&(skin[:,arm].sum(1)[fs].mean(1)<.23)
mat=A(paint,dtype='<U12')
mat[mat=='']='Bone'
mat[cloth]='Leather'
mat[(cy>1537)&(cz>99)&(cz<136)&(abs(cx)>1.2)&(np.hypot(cx/(12.5-.42*np.clip(cy-1552,-11,11)),(cy-1552)/13.5)<.97)]='Hollow'
assert np.allclose(skin.sum(1),1,atol=.0002)
np.savez(W/'cage.npz',v=dst,f=fs,skin=skin,mat=mat)
print('fitted',dst.shape,fs.shape,dst.min(0),dst.max(0))
