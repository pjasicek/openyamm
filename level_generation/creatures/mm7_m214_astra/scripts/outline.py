"""B3 corrections to the approved bind. Millimetres in the sculpt, metres on disk."""
from pathlib import Path
import numpy as np
from shading import finish
from scipy.spatial import cKDTree
import hashlib

work=Path(__file__).resolve().parents[1]/'work'
src=work/'bind_b2'
g=dict(np.load(src/'rig.npz'))
v=g['v']*1000
f=g['f']
tags=g['parts'][g['part']]
mt=g['mats'][g['mat']]
def sel(*prefixes):return np.array([s.startswith(prefixes) for s in tags])
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def ga(x,d):return np.exp(-(x/d)**2)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
X,y,z=v.T.copy()
x=abs(X)
side=np.sign(X)
# Hold the eyes in the head frame. Ease into the existing neck at the jaw.
head=sel('Head','Neck')
scale=1+.08*head*ss(1481,1514,z)
centre=np.array([0,-6,1610])
v[:]=centre+(v-centre)*scale[:,None]
# Lift the deltoid and clavicle surface, carry the upper arm out and return
# smoothly to the fixed elbow. Keep the centre opening and quiver seat.
top=sel('Chest','Arm','Collar','Neck','Skin')
lift=top*ss(1265,1430,z)*ss(1522,1468,z)*ss(28,114,x)
rear=ss(-20,55,y)
lift*=ss(1328,1420,z)*(1-.88*rear)
v[:,2]+=lift*26*(1-ss(-20,-58,y))
v[:,1]-=11*top*ss(1240,1310,z)*ss(130,159,x)*ss(1490,1440,z)*ss(8,41,y)
widen=top*ss(50,121,x)*ss(1485,1425,z)*ss(1030,1136,z)
widen*=1-(.96*ss(1210,1255,z)*ss(1400,1300,z)+.04)*ss(90,115,x)
widen*=(1-.88*rear)*(1-ss(1240,1310,z)*(1-ss(139,192,x)))
v[:,0]+=side*widen*np.interp(z,[1070,1120,1190,1270,1320,1455],[0,24,24,13,16,19])*ss(255,195,x)
# Narrow the seat and drape about each leg axis. Keep the two pockets seated.
legs=sel('Leg','Pocket','Pouch','Tooth','Tab','Skin')*(z<1060)
axis=np.interp(z,[240,430,535,684,820,980],[179,153,132,108,97,92])
outer=ss(axis-54,axis+60,x)
out=np.interp(z,[207,313,412,487,550,626,736,846,906,957,1015,1050],[1,4,8,14,19,23,29,25,20,15,3,0])
inside=np.interp(z,[207,319,420,525,576,649,739,814,875],[0,2,7,8,10,12,14,9,0])
v[:,0]+=side*legs*ss(0,30,x)*((1-outer)*inside-outer*out)
front=ss(20,-58,y)
d=np.interp(z,[211,339,421,510,590,691,816,923,1004],[0,3,8,12,14,17,18,11,0])
v[:,1]+=legs*(front*d-ss(16,87,y)*(d+30*ga(z-858,117)+17*ga(z-961,57)))
# Let both inner seams fall straighter from under the thigh to the calf.
v[:,0]-=side*legs*ss(0,55,x)*(np.interp(z,[216,275,367,539,710,839],[0,6,9,10,5,0])
        +(1-outer)*16*ga(z-554,127)+9*ga(z-955,44)*outer)
# Keep the cheekbone full, taper through the angle of the jaw. Return the
# corners of the mouth to the plane of the centre seam.
jaw=head*ss(1580,1533,z)*ss(1488,1516,z)
chin=ga(z-1522,16)*ss(-18,-54,y)
v[:,0]*=1-jaw*(.077+.137*chin)
mouth=head*ss(-60,-84,y)*ss(42,25,x)*ss(26,7,abs(z-1550))
v[:,0]*=1-.264*mouth
v[:,1]+=mouth*(1.8-4.1*ss(6,24,x))+head*ga(x,12)*ga(z-1576,15)*ss(-83,-102,y)*4.3
v[:,2]+=mouth*4.05*ss(3,22,x)+jaw*ss(22,47,x)*3.1
v[:,1]-=head*ga(z-1584,22)*ga(x-38,17)*ss(-36,-67,y)*.65
v[:,2]+=head*ss(77,95,x)*8
a,b=f.ravel(),f[:,[1,2,0]].ravel()
blend=head*ss(13,28,x)*ss(1594,1565,z)*ss(1522,1544,z)*ss(67,49,x)*ss(-7,-51,y)
for _ in range(5):
    mean=np.zeros_like(v)
    np.add.at(mean,a,v[b])
    v+=(mean/np.bincount(a)[:,None]-v)*(.48*blend[:,None])
cap=np.unique(f[mt=='Hair'])
cap=cap[cap<4099]
nx=unit(v[cap]-[0,0,1658])
r=3.1*np.sin(.102*X[cap]+.039*y[cap]+.052*z[cap])+1.9*np.sin(.16*y[cap]-.088*X[cap])
v[cap]+=nx*(r*ss(1595,1670,z[cap]))[:,None]
# Scissor the crop closer just above the right nape for the full look-up arc.
v[cap,1]-=8*ga(X[cap]+38,42)*ga(z[cap]-1620,40)*ss(35,81,y[cap])
# Round the plane either side of the nose down into the small mouth.
u,r,h=v.T.copy()
cheek=head*ss(-42,-81,r)*ss(7,22,abs(u))*ss(1598,1580,h)*ss(1524,1552,h)
plane=-104+.0108*u*u+np.interp(h,[1528,1550,1570,1594],[7,2,0,-3])
v[:,1]+=.79*cheek*(plane-r)
# Keep the rear waistband seated across the centre back.
v[:,1]+=legs*ga(X,26)*ga(z-1007,24)*ss(78,98,y)*ss(1053,1022,z)*12
# Break up the forward sweep. Thin the tips, separate the ends and arc
# the longest lock back toward the brow.
for a,b,tip,drop in [(4099,4120,34,10),(4120,4140,7,13),(4140,4155,-13,4),
                     (4155,4170,-56,-4),(4170,4186,61,11)]:
    p=v[a:b]
    w=ss(p[:,2].max(),p[:,2].min(),p[:,2])
    p[:,0]+=(tip-p[-1,0])*w**2
    p[:,2]-=drop*w
    p[:,1]-=w*(4+17*(1-w))
    p[:,1]+=w*8*(a==4120)
    p[:,0]+=(tip-p[:,0])*w*.21
    p[:,0]+=6*np.sin(w*3.14)
    p[:,1]-=8*ga(p[:,2]-1686,26)
    # Close the split above the right temple. Comb the other tips to
    # unequal lengths, narrowing each end ring towards its own centre.
    if a==4155:
        p[:,0]-=8*w
        p[:,1]-=10*w
    if a==4140:
        p[:,2]+=10*w
        p[:,0]-=8*w
    if a==4099:p[:,0]-=6*w
    for ring in {4099:[(13,18)],4120:[(12,17)],4140:[(7,12)],4155:[],4170:[(9,14)]}[a]:
        q=p[slice(*ring)]
        q[:,:2]+=(q[:,:2].mean(0)-q[:,:2])*(.33 if a!=4170 else .19)
    if a==4120:
        p[:,0]+=6*w**4
        p[:,2]-=2*w
    if a==4170:p[:,2]+=8*w
# A little more lid opening. Soften the Cupid's bow and round the lower lip.
lid=head*ga(z-1609,10)*ga(x-31,20)*ss(-43,-69,y)
v[:,2]+=.235*(z-1609)*lid
v[:,2]+=mouth*(2.45*ss(1549,1541,z)*ga(x,9)+.91*ga(x-7,4)*ss(1551,1555,z))
v[:,1]-=1.65*head*ga(x-12,7)*ga(z-1574,7)*ss(-70,-95,y)
# Scatter the roots across the crown and comb front to back at the temples.
v[cap,1]+=3*ss(-52,-105,y[cap])*ga(z[cap]-1670,41)
for z0,bound in [(1595,-5),(1550,-30),(1522,-50)]:
    a=f[mt=='Face'].ravel()
    b=f[mt=='Face'][:,[1,2,0]].ravel()
    t=(z[a]<z0)&(z[b]>=z0)
    i,j=a[t],b[t]
    w=(z0-z[i])/(z[j]-z[i])
    ring=lambda p:p[i]+(p[j]-p[i])*w[:,None]
    p=ring(g['v']*1000)
    k=p[:,1]<bound
    print('face width at B2',z0,bound,'mm',np.ptp(p[k,0]).round(2),np.ptp(ring(v)[k,0]).round(2))
for name,k in [('Head',sel('Head')),('Shoulders',sel('Arm','Chest')&(z>1370)),('Pockets',legs&(abs(z-837)<45)),('Lip',np.isin(np.arange(len(v)),f[mt=='Lip']))]:
    print(name,'span B2 / B3 mm',np.ptp(g['v'][k]*1000,axis=0).round(2),np.ptp(v[k],axis=0).round(2))
keep=sel('Bow','Boot','String','Arrow','Hand','Mail','Quiver','Fletching','Feather')
assert np.max(abs(v[keep]-g['v'][keep]*1000))<1e-8
g['v'][~keep]=v[~keep]*.001
geo={k:dict(np.load(src/f'geo_{k}.npz')) for k in ('Body','Head')}
from tufts import sweep
sweep(g,geo)
f=g['f']
mt=g['mats'][g['mat']]
v=g['v']*1000
# Finish with the original split normals policy. Blend the fringe into the cap.
n=np.zeros_like(v)
d=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
assert np.linalg.norm(d,axis=1).min()>1e-5
for i in f.T:np.add.at(n,i,unit(d))
n=finish(unit(n),f,mt)
hair=np.unique(f[mt=='Hair'])
cap=hair[hair<4099]
locks=hair[hair>=4099]
_,near=cKDTree(v[cap]).query(v[locks],4)
avg=n[cap][near].mean(1)
w=(.88*ss(1626,1660,v[locks,2])+.08)[:,None]
w=np.where((locks>4216)[:,None],.87,w)
n[locks]=unit(n[locks]*(1-w)+w*avg)
g['n']=n
np.savez(work/'rig.npz',**g)
for group,a in geo.items():
    assert np.array_equal(a['f'],f[a['tri']])
    a.update(v=g['v'],n=n[a["f"]])
    np.savez(work/f'geo_{group}.npz',**a)
    print(group,'UV and triangle order',hashlib.sha256(a['uv'].tobytes()+a['f'].tobytes()).hexdigest())
