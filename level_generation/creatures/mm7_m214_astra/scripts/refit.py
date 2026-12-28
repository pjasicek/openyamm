"""Review 3. Shape keys on the frozen bind in mm. Keep triangle order, UVs and weights."""
from motion import *
from shading import finish
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import hashlib

work=P/'work'
basis=work/'shape_basis.npy'
if not basis.exists():
    assert hashlib.sha256((work/'rig.npz').read_bytes()).hexdigest()=='4db48f705d31abaf97f0a3bf82aa0871cf98fee5c77394a3443b670a2a058aee'
    np.save(basis,V)
v=np.load(basis)*1000
X,y,z=v.T.copy()
x=abs(X)
ga=lambda x,w:np.exp(-(x/w)**2)
def sign(d):return np.sign(X)*d
def vertices(*names):
    return np.isin(np.arange(len(v)),FC[np.isin(g['mats'][g['mat']],names)])
# Push out the side seams and the enclosed volume. The pocket and its flap translate together.
lower=isp('Leg','Pocket','Skin','Tab','Tooth','Pouch','Chest')*(z<1145)*(x<260)
dx=np.interp(z,[248,353,440,515,592,700,795,894,962,1014,1080,1145],[0,-3,-5,-2,5,17,28,26,20,17,11,0])
centre=np.interp(z,[245,425,545,670,780,870,939],[185,154,130,109,96,88,0])
dx*=ss(centre-48,centre+57,x)
dx+=np.interp(z,[254,355,440,530,616,823,903],[0,-3,-4,-1,4,8,0])*(np.clip((x-centre)/62,-1,1)-ss(centre-48,centre+57,x))
v[:,0]+=sign(dx)*lower
front=ss(0,-85,y)
seat=ss(12,104,y)*ga(z-861,97)*ga(x-89,84)
v[:,1]+=lower*(25*seat+np.clip(y/87,-1,1)*np.interp(z,[246,365,466,560,694,817,913,1041,1145],[0,-5,-7,-1,11,17,10,7,0]))
# Round the cloth from the underarm to the centre facing. Leave lace length and coverage unchanged.
bust=isp('Chest','Skin','Tab')*ss(157,122,x)*ss(-22,-104,y)*ss(1163,1210,z)
v[:,1]-=bust*(ga(x-69,50)*(31*ga(z-1285,85)+6*ga(z-1318,27)+4*ga(z-1231,25))-5*ga(x,20)*ga(z-1271,51))
v[:,0]+=sign(10*ga(z-1283,70)*ga(x-111,36))*bust
# The jaw turns just below the ear. Shorten and recess the eye openings, keep a firm straight bridge.
head=isp('Head','Neck')
face=ss(-25,-65,y)*head
eye=ga(x-31,20)*ga(z-1609,10)*face
mouth=ga(z-1551,12)*face*ga(x,27)
v[:,0]+=sign(-.18*(x-31)*eye-3.1*ga(x-12,7)*ga(z-1573,9)*face
    +3.8*ga(x-18,12)*mouth+5.7*ga(x-22,17)*ga(z-1528,17)*face
    +3.5*ga(x-46,14)*ga(y+26,27)*ga(z-1548,22)*head)
v[:,1]+=3.8*eye-2.25*ga(z-1621,9)*ga(x-28,19)*face-2.3*ga(z-1548,8)*mouth
v[:,2]+=-.14*(z-1609)*eye+(.22*(z-1551)-2.8*ss(6,23,x))*mouth
v[:,2]-=head*(3.5*ga(x-44,18)*ga(y+20,31)*ga(z-1550,17)+2*ga(z-1521,14)*face)
# Smooth the rear neck into the crop, stagger its bottom ring, ease the side planes.
rear=head*ss(12,49,y)
v[:,1]-=rear*(14.3*ga(z-1548,27)+3.6*ga(z-1578,23))
hair=vertices('Hair')
v[:,0]-=sign(4.5*ga(z-1641,64)*ss(47,78,x))*hair
v[:,2]+=hair*rear*ga(z-1570,16)*(6+5.8*np.sin(.221*X)+2.2*np.sin(.49*X))
# Ease the cheekbone into the masseter and the neck into the back of the jaw.
v[:,0]+=sign(3.2*ga(z-1540,19)*ga(x-38,16)*ga(y+63,32))*head
v[:,1]-=face*(3.4*ga(z-1564,17)*ga(x-24,20)+1.4*ga(z-1574,10)*ga(x,9))
a,b0=FC.ravel(),FC[:,[1,2,0]].ravel()
blend=head*ss(15,38,x)*ss(1598,1567,z)*ss(1490,1526,z)*ss(75,41,x)
blend=np.maximum(blend,head*ss(5,37,y)*ss(1575,1540,z)*ss(1485,1519,z))
for i in range(3):
    avg=np.zeros_like(v)
    np.add.at(avg,a,v[b0])
    avg/=np.maximum(1,np.bincount(a,minlength=len(v)))[:,None]
    v+=(avg-v)*(.4*blend[:,None])
# Short, asymmetric sweep over the forehead with a less regular contour at the temples.
v[:,2]+=hair*(-4.5*ss(1688,1740,z)+3.8*np.sin(.061*X+.04*y)*ga(z-1682,55))
v[:,1]-=hair*ss(-57,-93,y)*(3.6+3.3*np.sin(.134*X+.046*z))
# Four pairs of vanes. Lengthen down the shaft and separate the pairs in depth.
axis=unit(Bp[5]-[.129,.134,1.074])
u=unit(np.cross(Y,axis))
b=np.cross(axis,u)
ids=np.flatnonzero(isp('Fletching')).reshape(4,2,4,4)
for j,pair in enumerate(ids):
    for side,rows in zip((-1,1),pair):
        for i,row in enumerate(rows):
            t=v[row]
            v[row]+=(t-t.mean(0))@np.outer(u,u)*(-.32)+np.array([-26,-20,-6,0])[i]*axis
            v[row]+=side*(u*(-3)+b*(4 if j%2 else -4))
# Give the tooth tips room as the left thigh rises to brace the shot.
v[:,1]-=isp('Tooth')*(1+14*ss(991,958,z)+6*ss(962,918,z))
trim=isp('Tooth')
depth=np.repeat(z[trim][::12],12)-z[trim]
v[trim,0]+=18*np.interp(depth,[0,16,56],[0,.79,1])
v[trim,2]+=15*np.clip((depth-16)/40,0,1)
for level in [770,850,895,960,1030]:
    ids=(np.abs(z-level)<26)&isp('Leg','Pocket','Skin','Chest')
    print('width at',level,'mm',np.ptp(np.load(basis)[ids,0])*1000,np.ptp(v[ids,0]))
V[:]=v*.001

keep=isp('Bow','String','Arrow.live','Hand','Mail','Boot','Quiver')
assert np.max(abs(v[keep]-np.load(basis)[keep]*1000))<1e-8
V[keep]=np.load(basis)[keep]
N=np.zeros_like(V)
d=np.cross(V[FC[:,1]]-V[FC[:,0]],V[FC[:,2]]-V[FC[:,0]])
assert np.linalg.norm(d,axis=1).min()>1e-11
for i in range(3):np.add.at(N,FC[:,i],unit(d))
N=finish(unit(N),FC,g['mats'][g['mat']])
graph=coo_matrix((np.ones(FC.size),(FC.ravel(),FC[:,[1,2,0]].ravel())),shape=(len(V),len(V)))
_,piece=connected_components(graph,directed=False)
cap=hair&(piece==np.bincount(piece[hair]).argmax())
locks=hair&~cap
_,near=cKDTree(V[cap]).query(V[locks],4)
avg=N[cap][near].mean(1)
w=(.88*ss(1.626,1.66,V[locks,2])+.08)[:,None]
N[locks]=unit(N[locks]*(1-w)+w*avg)
g['n']=N
np.savez(work/'rig.npz',**g)
for group in ('Body','Head'):
    path=work/f'geo_{group}.npz'
    geo=dict(np.load(path))
    assert np.array_equal(geo['f'],FC[geo['tri']])
    geo.update(v=V,n=N[geo["f"]])
    np.savez(path,**geo)
    print(group,'UV and triangle order',hashlib.sha256(geo['uv'].tobytes()+geo['f'].tobytes()).hexdigest())
