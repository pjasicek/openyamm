"""Fit one continuous CC0 MPFB skin to the retained skeleton. Millimetres, Y up."""
from pathlib import Path
import numpy as np,json
from scipy.sparse import coo_matrix
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parents[1]
A=np.array
X,Y,Z=np.eye(3)
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def smooth(a,b,t):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)
def g(t,w):return np.exp(-(t/w)**2)
def Rz(a):return Rotation.from_euler('z',a,degrees=True).as_matrix()
def seg(a,b,z):
    y=unit(a-b);x=unit(np.cross(y,z))
    return np.stack((x,y,np.cross(x,y)),1)
def mix(a,b,t):return a+(b-a)*t[:,None]
def xyz(v):return v[:,[0,2,1]]*[1000,1000,-1000]
m=np.load(P/'work/base.npz')
V=xyz(m['co'])
tn=m['tn'].tolist()
T=m['T']
for name,val in {'chin-width-incr':1.32,'chin-bones-incr':.78,'chin-prognathism-incr':.83,
                 'chin-prominent-incr':.65,'chin-cleft-incr':.35,'nose-scale-horiz-incr':.9,
                 'nose-hump-incr':.65,'nose-scale-depth-decr':.35,'nose-flaring-incr':.74,
                 'eyebrows-angle-down':.57,'eyebrows-trans-forward':.92,'eyebrows-trans-down':.48,
                 'cheek-bones-incr':.86,'cheek-volume-incr':.42,'ear-scale-vert-decr':.62,
                 'mouth-lowerlip-volume-incr':.62,'mouth-scale-horiz-incr':.82,
                 'mouth-angles-down':.53,'torso-muscle-pectoral-incr':.55,
                 'neck-scale-horiz-incr':.53,'hand-fingers-diameter-incr':.6}.items():
    for k in ([name] if name in tn else ['l-'+name,'r-'+name]):
        V+=val*xyz(T[tn.index(k)])
N=len(m['g_body'])
V=V[:N]
F=m['faces']; F=F[(F<N).all(1)]
assert len(F)==N-2
bn=m['bn'].tolist()
W=m['W'][:N].astype(float)
W/=W.sum(1,keepdims=True)
H=dict(zip(bn,xyz(m['head'])));T=dict(zip(bn,xyz(m['tail'])))
rig=json.loads((P/'scripts/rig.json').read_text())
J=list(rig)
B={k:1000*A(p) for k,(b,p) in rig.items()}
def group(*keys):
    return W[:,[i for i,k in enumerate(bn) if k.startswith(keys)]].sum(1)
def spline(r):return PchipInterpolator(*np.array(r).T)
def interp(z,rows):return np.interp(z,*np.array(rows).T)
def average(f,n):
    i,j=f.ravel(),np.roll(f,1,1).ravel()
    return coo_matrix((1/np.bincount(i)[i],(i,j)),shape=(n,n)).tocsr()
adj=average(F,N)
x,y,z=V.T
ax=abs(x)
s=np.sign(x)
aW=group('upperarm','lowerarm','wrist','metacarpal','finger')
lW=group('upperleg','lowerleg','foot','toe')
weight=np.zeros((N,len(J)))
def setwt(k,v):weight[:,J.index(k)]+=v
# Barrel, traps and shoulder blades. A short neck bends forward under the jaw.
yt=interp(y,[(0,0),(940,840),(1060,934),(1230,1060),(1434,1294),(1510,1379),(1580,1410),(1800,1530)])
xt=x*interp(y,[(920,1.19),(1070,1.30),(1200,1.55),(1330,1.64),(1460,1.50),(1550,1.65)])
zt=interp(y,[(934,0),(1050,5),(1230,46),(1433,108),(1515,158),(1590,238)])+(z-interp(y,[(942,12),(1070,40),(1220,33),(1430,14),(1530,10)]))*interp(y,[(920,1.48),(1060,1.61),(1200,1.52),(1400,1.54),(1560,1.9)])
torso=np.c_[xt,yt,zt]
# Fit the eye line to the helmet, expand the muzzle and project the underside of the jaw.
ids=json.loads((P/'scripts/face_ids.json').read_text())
eye=V[ids['R1']].mean(0)
mouth=V[468]
print('landmarks',eye,mouth,V[ids['WING']],V[494])
e=y-eye[1]
lip=y-(V[468,1]+V[494,1])*.5
front=smooth(63,132,z)
hd=np.c_[x*(1.59+.48*g(lip,40)*front+.30*g(e+90,61)),1401+1.39*e,
         504+(z-eye[2])*1.34]
hd[:,2]+=front*(24*g(lip+31,41)+17*g(lip+60,23)+19*g(e-15,12)+10*g(ax-43,21)*g(e+32,15))
hd[:,2]+=front*(14*g(ax,15)*g(e-12,27)-9*g(ax-32,14)*g(e,7))
hd[:,1]+=front*(.29*(ax-32)*g(e,22)-6*g(ax-17,16)*g(e-10,15))
hd[:,1]+=front*(6*g(ax-23,9)*g(lip+7,10)+3*np.tanh(lip/2)*g(lip,11))
hd[:,2]+=front*(7*g(ax-25+.34*(lip-10),4)*g(lip-13,17)-6*g(ax-30+.34*(lip-10),3)*g(lip-13,16))
hd[:,0]+=front*(3*g(e+22,7)*g(ax,12))
hd[:,2]-=g(ax,4)*g(lip+36,10)*front*6
# Ears, underchin and nape move with the face. Keep the rear neck broad.
headmix=smooth(1498,1630,y+np.maximum(0,z-42)*.84)
torso=mix(torso,hd,headmix)
chin=smooth(-4,-13,lip)*smooth(65,125,z)
neck=smooth(1450,1535,y)*(1-headmix)
hw=smooth(.03,.85,headmix)
tw=1-aW-lW
setwt('Jaw',tw*hw*chin)
setwt('B_Head',tw*hw*(1-chin))
setwt('B_Neck',tw*(1-hw)*neck)
lower=tw*(1-hw)*(1-neck)
for i,k in enumerate(['B_Pelvis','B_Spine','B_Spine1','B_Spine2']):
    setwt(k,lower*np.interp(yt,[864,962,1070,1178],np.eye(4)[i]))
p=torso*tw[:,None]
parts=np.where(hw>.6,'Face','Barrel').astype('U24')
parts[(neck>.38)&(hw<=.6)]='Nape'
for side,sign in [('R',-1),('L',1)]:
    sk='.'+side;b='B_'+side+'_'
    def joint(k):return H[k+sk]
    def amount(*s):
        return W[:,[i for i,k in enumerate(bn) if k.endswith(sk) and k.startswith(s)]].sum(1)
    leg=amount('upperleg','lowerleg','foot','toe')
    L,K,D=map(joint,['upperleg01','lowerleg01','foot'])
    ly=interp(y,[(0,0),(74,116),(K[1],463),(L[1],840),(1050,945)])
    center=np.array([np.interp(y,[D[1],K[1],L[1]],row) for row in np.stack([D,K,L],1)]).T
    lc=V-center
    thick=interp(ly,[(0,1.65),(146,1.5),(334,1.31),(470,1.36),(610,1.51),(760,1.39),(870,1.15)])
    lp=np.c_[135*sign+lc[:,0]*thick,ly,lc[:,2]*thick+12*g(ly-600,96)]
    # Spread the metatarsals and build the ankle prominence into the same skin.
    f=smooth(206,122,ly)
    feet=np.c_[135*sign+(x-D[0]-sign*5)*(1.57+.36*smooth(96,210,z)),y*1.567,(z-D[2])*1.24]
    feet[:,0]+=sign*7*g(ly-123,22)*g(z,21)
    feet[:,1]=np.maximum(feet[:,1]-5,0)
    lp=mix(lp,feet,f)
    p+=lp*leg[:,None]
    low=smooth(518,405,ly)
    ft=smooth(205,128,ly);toe=smooth(135,184,z)*ft
    for k,t in [('Thigh',1-low),('Calf',low-ft),('Foot',ft-toe),('Toe0',toe)]:setwt(b+k,t*leg)
    parts[leg>.5]='Leg'+side
    parts[ft*leg>.5]='Foot'+side
    parts[toe*leg>.5]='Toes'+side
    arm=amount('upperarm','lowerarm','wrist','finger','metacarpal')
    U,C,R=map(joint,['upperarm01','lowerarm01','wrist'])
    pivot=B[b+'UpperArm'];hand=B[b+'Hand']
    E=B[b+'Forearm']
    # Unfold each segment into the neutral frame. A blended elbow preserves the flexor bulge.
    ua=(V-U)@seg(U,C,Z)
    fa=(V-C)@seg(C,R,Z)
    d=-ua[:,1]*315/np.linalg.norm(C-U)
    dist=-fa[:,1]*288/np.linalg.norm(R-C)
    blend=np.divide(amount('lowerarm','wrist','finger','metacarpal'),np.maximum(arm,1e-8))
    upper=pivot+ua*[1.42,1,1.38]
    upper[:,1]=pivot[1]-d
    fore=E+fa*[1.49,1,1.55];fore[:,1]=E[1]-dist
    ap=mix(upper,fore,blend)
    fingers=[joint('finger%d-1'%i) for i in range(2,6)]
    al=unit(np.mean(fingers,0)-R)
    axis=unit(fingers[0]-fingers[3]-al*((fingers[0]-fingers[3])@al))
    local=(V-R)@seg(R,R+al,axis)
    palm=local*[2.,1.02,1.70]
    reach=-local[:,1]
    if sign<0:
        palm[:,0]-=54*smooth(0,93,reach)
        palm[:,1]*=1.00
    palm+=hand
    hwrist=amount('wrist','finger','metacarpal')
    ap=mix(ap,palm,hwrist)
    setwt(b+'UpperArm',arm*(1-blend))
    twist=smooth(120,240,dist)
    lower=arm*blend-hwrist
    setwt(b+'Forearm',lower*(1-twist))
    setwt(b+'ForearmTwist',lower*twist)
    parts[arm>.5]='Arm'+side
    parts[hwrist>.5]='Palm'+side
    rem=hwrist.copy()
    for finger in range(5):
        digit=b+'Finger'+str(finger)
        # Repose the actual phalanges, including the nail bed and distal pads.
        v=94-38*finger
        if finger==0:
            route=([[9,-46,76],[54,-71,76],[74,-115,50],[56,-141,21]] if sign<0 else
                   [[-31,-49,55],[-56,-81,75],[-71,-118,82],[-70,-150,69]])
        elif sign<0:
            route=[[-53,-92,v],[-29,-145,v],[23,-146,v],[49,-98,v]]
        else:
            route=[[4,-101,v],[6,-154+finger*3,v*1.13],[-15,-186+finger*4,v*1.17],[-53,-200+finger*6,v*1.2]]
        route=hand+A(route)
        amt=np.zeros(N)
        for segix in range(3):
            name='finger%d-%d%s'%(finger+1,segix+1,sk)
            d1,d2=H[name],T[name]
            e1,e2=route[segix:segix+2]
            axis1=axis if finger else -al
            axis2=Z if finger else Y
            q=(V-d1)@seg(d1,d2,axis1)
            scale=np.linalg.norm(e2-e1)/np.linalg.norm(d2-d1)
            fv=e1+(q*[2.05,scale,1.88])@seg(e1,e2,axis2).T
            fweight=W[:,bn.index(name)]
            ap+=(fv-palm)*fweight[:,None]
            amt+=fweight
            setwt(digit+('' if not segix else str(segix)),fweight)
        parts[amt>.47]='Digit'+side+str(finger)
        rem-=amt
    setwt(b+'Hand',rem)
    p+=(pivot+(ap-pivot)@Rz(sign*36).T)*arm[:,None]
# Smooth the changes of frame in the armpit, groin and wrist.
assert np.allclose(weight.sum(1),1)
for i in range(7):
    alpha=np.clip((aW*(1-aW)+lW*(1-lW))*5+.42*g(y-1517,61)*(z<100),0,.62)
    alpha+=.32*((np.char.startswith(parts,'Palm'))|(np.char.startswith(parts,'Digit')&(i<2)))
    p=mix(p,adj@p,alpha)
    weight=mix(weight,adj@weight,.32*alpha)
# Hold the grip rigid from the base of the palm.
sel=np.char.startswith(parts,'DigitR')|(parts=='PalmR')
weight[sel]=0
weight[sel,J.index('B_R_Hand')]=1.
for i in range(5):weight[parts=='DigitR'+str(i)]=np.eye(len(J))[J.index('B_R_Finger'+str(i))]
# The top of the thigh is anchored under the belt, including in a high kick.
for side in 'RL':
    joint=J.index('B_'+side+'_Thigh')
    pin=weight[:,joint]*smooth(697,824,p[:,1])
    weight[:,joint]-=pin
    weight[:,0]+=pin
# Restore the straight modelling axes for use with the existing forearm and prop sockets.
for side,sign in [('R',-1),('L',1)]:
    b='B_'+side+'_'
    pivot=B[b+'UpperArm']
    u=weight[:,[i for i,n in enumerate(J) if n.startswith(b) and any(k in n for k in ['Arm','Forearm','Hand','Finger'])]].sum(1)
    M=np.eye(3)+u[:,None,None]*(Rz(sign*36)-np.eye(3))
    p=pivot+np.linalg.solve(M,(p-pivot)[:,:,None])[:,:,0]
# Redistribute the upper thigh flesh towards the outer quadriceps, keeping the groin joined.
x,y,z=p.T.copy()
leg=np.char.startswith(parts,'Leg')
p[leg,0]=np.sign(V[leg,0])*np.maximum(abs(x[leg])*.86+20,19)
p[leg,2]-=g(y[leg]-682,148)*26
# Shorten the ridge over the deltoid and thicken biceps and extensors.
arm=np.char.startswith(parts,'Arm')
a=np.sign(x)*267
q=p[arm]-np.c_[a[arm],y[arm],y[arm]*0+119]
q[:,2]+=19*g(y[arm]-1162,163)
q[:,0]*=1+.24*g(y[arm]-1130,110)+.18*g(y[arm]-884,80)
q[:,2]*=1+.09*g(y[arm]-1140,100)
p[arm,0]=a[arm]+q[:,0]-np.sign(x[arm])*26*g(y[arm]-1270,92)
p[arm,2]=119+q[:,2]
p[arm,1]-=22*g(y[arm]-1344,70)
wp=np.char.startswith(parts,'Palm')|np.char.startswith(parts,'Digit')
for i in range(3):
    p=mix(p,adj@p,.42*(leg|arm|((y<890)&(y>719)&(parts=='Barrel'))))
# Subdivide the entire manifold, including the eyelids and mouth.
E,inv=np.unique(np.sort(np.stack([F,np.roll(F,-1,1)],2).reshape(-1,2),1),axis=0,return_inverse=True)
ef=inv.reshape(-1,4)+N
ff=np.arange(len(F))+N+len(E)
quad=np.stack([F,ef,np.broadcast_to(ff[:,None],F.shape),np.roll(ef,1,1)],2).reshape(-1,4)
def sub(d):return np.vstack([d,d[E].mean(1),d[F].mean(1)])
parts=np.r_[parts,parts[E[:,0]],parts[F[:,0]]]
p=sub(p)
weight=sub(weight)
avg=average(quad,len(p))
for i in range(2):p+=.42*(avg@p-p)
assert len(p)>50000
x,y,z=p.T.copy();ax=abs(x)
tr=np.isin(parts,['Barrel','Nape'])
fr=tr*smooth(50,164,z)
back=tr*smooth(115,-40,z)
# Pectoral planes, compression at the belt and serratus.
pec=((np.abs(ax-119)/104)**3+(np.abs(y-1180-.17*ax)/75)**3)**(1/3)
p[:,2]+=fr*(32*np.clip(1-pec**2,0,1)**.69-16*g(x,17)*g(y-1190,95)
         -15*g(y-1100-.20*ax,14)*g(ax-122,105)+23*g(y-993,68)*g(x,123)
         -9*g(y-943+.0009*x*x,10)-10*g(x,10)*g(y-990,11))
for i in range(3):p[:,2]+=fr*6*g(ax-184,39)*g(y-1035-i*35-.57*(ax-176),15)
p[:,2]-=back*(22*g(ax-128,84)*g(y-1200,93)+29*g(ax-57,49)*g(y-1290,134)
              -17*g(x,16)*g(y-1191,217)+9*g(ax-54,31)*g(y-1045,131))
p[:,1]+=tr*55*g(y-1374,92)*g(x,154)*smooth(290,124,z)
p[:,1]-=tr*44*g(ax-244,68)*g(y-1340,79)
p[:,2]-=tr*17*g(ax-223,81)*g(y-1280,121)*smooth(124,250,z)
p[:,0]*=1-.09*g(ax-304,98)*g(y-1277,96)
p[:,2]+=18*(parts=='Nape')*g(y-1312,78)*smooth(161,250,z)
# Straighten the folded occiput in anatomical coordinates. The crest of the trapezius
# continues forward above the throat, even when the head tilts back.
ox,oy,oz=sub(V).T
backbone=smooth(1480,1520,oy)*smooth(1750,1680,oy)*smooth(47,-20,oz)*smooth(103,46,abs(ox))
ridge=interp(oy,[(1500,1420),(1520,1437),(1555,1444),(1590,1441),(1640,1448),(1700,1466),(1740,1495)])
reach=interp(oy,[(1500,31),(1520,75),(1555,138),(1590,177),(1640,201),(1700,236),(1740,255)])
p[:,1]+=backbone*(ridge-.28*abs(ox)-p[:,1])
p[:,2]+=backbone*(reach+1.12*abs(ox)-p[:,2])
throat=smooth(1360,1460,oy)*smooth(1560,1525,oy)*smooth(32,85,oz)*smooth(102,25,abs(ox))
p[:,1]-=throat*44*g(oy-1480,62)
p[:,2]+=throat*64*g(oy-1473,60)
for i in range(5):
    blend=smooth(1410,1500,oy)*smooth(1690,1550,oy)*smooth(130,58,abs(ox))*smooth(127,81,oz)
    p=mix(p,avg@p,.66*blend)
    weight=mix(weight,avg@weight,.63*blend)
# Relax the pinched fold between the underside of the ear and the rising shoulder.
nx,ny,nz=p.T.copy()
blend=.67*g(abs(nx)-155,52)*g(ny-1355,63)*g(nz-220,69)
for i in range(20):
    p=mix(p,avg@p,blend)
    weight=mix(weight,avg@weight,blend)
# Wrist tendons, knuckles, outer elbow and hip line.
arm=np.char.startswith(parts,'Arm')
p[:,2]+=arm*(18*g(y-1113,85)*smooth(112,177,z)-11*g(y-1003,37)*smooth(136,189,z)
             +8*g(y-813,109)*g(ax-300,10)*smooth(116,155,z))
p[:,0]+=np.sign(x)*arm*(9*g(y-1210,63)*g(ax-334,46)+8*g(y-984,24)*g(ax-320,40))
digits=np.char.startswith(parts,'Digit')
p[:,0]+=np.sign(x)*digits*4*g(ax-302,25)*g(y-585,17)
# Gnarled cheek, scar, forehead compression and broken bridge. All marks displace the skin.
def fine(v):
    x,y,z=v.T.copy();u=abs(x)
    face=(parts=='Face')*smooth(440,495,z)
    field=face*(-4*g(y-1418-.19*u,2.4)*g(u-40,19)-2.5*g(y-1430-.11*u,1.8)*g(u,66)
        -3*g(x-88+.39*(y-1355),2)*g(y-1355,32)+4*g(x-84+.39*(y-1355),3)*g(y-1355,30))
    for a,h,r in [(-78,1350,6),(-86,1343,4),(51,1265,4),(81,1372,5),(21,1250,3)]:
        field+=face*(r*1.35)*g(x-a,r)*g(y-h,r)
    for i in range(3):
        field-=face*2.7*g(y-1387+5*i-.006*(u-47)**2,1.7)*g(u-61,22)
    field+=fr*(4*g(y-1116-.17*u,4)*g(u-119,82)-6*g(y-1027-.28*x,7)*g(x+128,90))
    field+=arm*6*g(ax-291-18*np.sin(y/38),8)*smooth(143,182,z)*g(y-1090,118)
    field+=arm*4*g(ax-247-9*np.sin(y/29),6)*smooth(139,178,z)*g(y-908,83)
    v[:,2]+=field
    return v
detail=fine(p.copy())
def bind(v):
    j=np.argsort(-weight,axis=1)[:,:4]
    w=np.maximum(np.take_along_axis(weight,j,1),0)
    w/=w.sum(1,keepdims=True)
    return dict(v=v,f=quad,j=j,w=w,parts=parts)
np.savez(P/'work/skin.npz',**bind(p))
np.savez(P/'work/fine.npz',**bind(detail))
print('skin',len(p),'quads',len(quad),'bounds',p.min(0),p.max(0))
