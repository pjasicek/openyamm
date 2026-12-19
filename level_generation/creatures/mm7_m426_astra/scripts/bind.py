"""Warlock bind, mm. X left, -Y forward. The grasp is the reopened left fist study."""
from review import V,T,N,tone,sections as sec,tags,unit
from donor import *
import json
from scipy.spatial.transform import Rotation
def ids(*labels):return np.unique(T[np.isin(tags,labels)])
def clamp(x):return np.clip(x,0,1)
def mix(a,b,u):return a+(b-a)*u
def norm(a):return np.linalg.norm(a,axis=-1)
I=np.eye(3)
X,Y,Z=I
def rot(axis,angle):return Rotation.from_rotvec(np.radians(angle)*unit(axis)).as_matrix()
def swing(a,b):
    v=np.cross(a,b)
    return rot(v,np.degrees(np.arctan2(norm(v),a@b)))
def frac(r,u):return Rotation.from_rotvec(Rotation.from_matrix(r).as_rotvec()*u).as_matrix()
def lerp(a,b,u):return frac(b@a.T,u)@a
def frame(axis,up):
    w=unit(axis)
    v=unit(np.cross(w,up))
    return np.column_stack((np.cross(v,w),v,w))
wand=np.load(work/'wand.npz')
gripStudy=P/'review/before_2b'
carry=json.loads((gripStudy/'controls.json').read_text())['carry']
basis=np.array(sec['axes']).T
grasp=np.array(carry['hand_frame'])@basis.T
grip_lean=31
cant=rot(Y,grip_lean)
staff_axes=basis@cant@basis.T@grasp.T@carry['staff_axes']
grip_offset=basis@[0,-29.5,91]
bind=V.copy()
hands=ids('Hand')
fist=np.setdiff1d(hands[V[hands,0]>0],sec['arms'][0][-1])
bind[fist]=(np.load(gripStudy/'carry.npz')['v'][fist]-carry['hand_base'])@grasp+sec['base']
# Pass the grip diagonally from hypothenar eminence to index. Preserve the closed digits.
local=(bind[fist]-sec['base'])@basis
pivot=np.array([0,-29.5,91])
a=clamp((local[:,2]-6)/54)
a[fist>=3364]=1
moved=(local-pivot)@cant.T+pivot
bind[fist]=mix(local,moved,a[:,None])@basis.T+sec['base']
# Curl the fingertips toward the shaft in the grip frame.
for j,path in enumerate(sec['paths'][:5]):
    for k,row in enumerate(path[1:],1):
        v=(bind[row]-sec['base']-grip_offset)@staff_axes
        if j==0:
            v+=np.array([[0,0,0],[4.9,-1,-2],[6.25,0,-.55],[4.2,0,0],[3.1,0,0]])[k-1]
        else:
            v[:,:2]*=1-(.026 if j==4 else .018)*clamp((k-1)*1.0)
        bind[row]=v@staff_axes.T+sec['base']+grip_offset
base={}
parent={}
def bone(k,p,b):
    assert b is None or b in base,b
    base[k]=np.array(p,dtype=float)
    parent[k]=b
    return k
weight=np.zeros((len(V),116))
def index(k):return list(base).index(k)
def skin(i,k,w=1):weight[i,index(k)]=w
def rigid(i,k):
    weight[i]=0
    skin(i,k)
def bands(i,bones,amount):
    weight[i]=0
    for j,k in enumerate(bones):skin(i,k,clamp(1-abs(amount-j)))
root=bone('Pelvis',[0,-20,935],None)
trunk=[root]
for k,h in zip(['Spine','Spine1','Spine2','Spine3','Neck','Head'],[1015,1120,1240,1350,1454,1526.04]):
    trunk.append(bone(k,[0,-15,h],trunk[-1]))
bands(np.arange(len(V)),trunk,np.interp(V[:,2],[950,1015,1120,1240,1300,1455,1532],np.arange(7)))
rigid(np.r_[np.arange(sec['head']),ids('Face','Brow','Ear','Earring')],'Head')
rigid(np.flatnonzero((V[:,2]>=1250)&(V[:,2]<1450)&(np.arange(len(V))>2507)),'Spine3')
rigid(np.ravel(sec['neck'][3]),'Spine3')
fall=[bone('Hair'+str(j),[0,y,z],'Head' if not j else 'Hair'+str(j-1))
      for j,(y,z) in enumerate([(90.47,1499),(100,1452),(112,1400),(138,1320),(129,1230)])]
for j,r in enumerate(sec['fall']):
    bands(r,['Head',*fall],np.interp(j,[0,3,6,9,13],[1,2,3,4,5]))
for j,row in enumerate(sec['neck'][:3]):
    if j==2:bands(row,['Spine3','Neck'],.77)
    nape=np.array(row)[V[row,1]>0]
    bands(nape,['Head','Hair0','Hair1','Spine3'],[1,1.58,2.1][j])
sides=[('L_',1),('R_',-1)]
for a,(s,sign) in enumerate(sides):
    M=np.diag([sign,1,1])
    c=bone(s+'Clavicle',M@[66,0,1370],'Spine3')
    u=bone(s+'UpperArm',M@[161,0,1350],c)
    d=bone(s+'UpperArmTwist',M@[177,0,1340],u)
    f=bone(s+'Forearm',M@[299,8,1151],u)
    t=bone(s+'ForearmTwist',M@[370,-18,1058],f)
    h=bone(s+'Hand',M@sec['base'],f)
    bone(s+'Roll',M@[160,20,1415],'Spine3')
    for j,r in enumerate(sec['arms'][a]):
        if not r:continue
        if j<5:bands(r,['Spine3',d,u],np.array([.22,.67,1.15,1.62,2])[j])
        elif j<10:bands(r,[u,f],.09 if j==9 else 0)
        else:bands(r,[u,f,t],np.interp(j,[10,11,12,13,15],[.31,.46,.63,1.04,2]))
    rigid(hands[V[hands,0]*sign>0],h)
    rigid(sec['arms'][a][-1],t)
    palm=np.arange(3803,3851) if a else np.arange(3301,3348)
    z=(V[palm]@M-base["L_Hand"])@basis[:,2]
    bands(palm,[t,h],clamp((z-2)/33))
    for j,path in enumerate(sec['paths'][a*5:a*5+5]):
        bones=[h]
        for m,row in enumerate([0,2,4]):
            k=s+'Finger'+str(j)+('' if not m else str(m))
            joint=bind[path[row]].mean(0)
            if a==0 and j and not m:
                # The MCP pivot lies inside the palm, proximal to the webbing.
                joint=base[h]+basis@[(j-2.5)*16,-5,63]
            bones.append(bone(k,joint,bones[-1]))
        for m,row in enumerate(path[1:],1):bands(row,bones,min(3,(m+1)/2))
    b=bone(s+'Thigh',M@[80,-20,935],root)
    k=bone(s+'Calf',M@[120,-29,511],b)
    foot=bone(s+'Foot',M@[172,-7,89],k)
    toe=bone(s+'Toe0',M@[194,-155,9],foot)
    legs=sec['legs'][a]
    bands(legs,[b,k,foot,toe],np.interp(V[legs,2],[80,150,410,621],[2,1,1,0])+clamp((-V[legs,1]-136)/35))
    bands(legs[:12],[root,b],.89)
# Paired edge loops on the hem and the cloak share identical panel interpolation.
skirt=np.r_[np.arange(min(sec['gown'][0]),min(sec['legs'][0])),np.arange(len(V)-8,len(V))]
cape=np.ravel([sec['cloak'],sec['lining']])
waist=np.flatnonzero((V[:,2]>=994)&(V[:,2]<1120)&(np.arange(len(V))>2450)&(np.arange(len(V))<3039))
waistHeight=np.interp(V[waist,2],[994,1075,1120],[0,.50,2])
waistHeight+=clamp((V[waist,1]-5)/50)*.065*clamp((1120-V[waist,2])/50)
bands(waist,trunk,waistHeight)
rigid(sec['turn'],'Spine3')
levels={'G':[770,510,330,152],'C':[785,542,325,150]}
panels={'G':8,'C':5}
def panel(l,j,h):return l+str(j)+'_'+str(h)
for l,heights in levels.items():
    count=panels[l]
    for j in range(count):
        if l=='C' and j==3:continue
        b=root
        for h,z in enumerate(heights):
            if l=='G':p=V[sec['gown'][[4,6,7,9][h]][5*j]]
            else:p=V[sec['cloak'][[8,9,10,12][h]][[0,6,13,20,26][j]]]
            b=bone(panel(l,j,h),p,b)
    if l=='G':
        i=skirt
        z=V[i,2]
        u=np.interp(z,[153,460,735,994],[4,2,1,0])
        u[280:320]=3
        u[320:440]=4
        u[440:]=3.23
        # Each radial control is shared by the lining and the outer folds on the same thread.
        a=np.tile(np.arange(40)/5,12)
        a[240:245]+=[0,.015,.025,.038,.045]
        # Ease the hem diagonals where the short, turned binding crosses a fold.
        a[384]+=.036
        a[425]-=.007
        a[355]+=.012
        a[435:438]-=[.026,.018,.009]
        a[395]+=.012
        a[399]+=.026
        for start in [400,440]:a[start+6:start+10]-=[.006,.013,.017,.007]
    else:
        for lay in ['cloak','lining']:
            for j in range(6):rigid(sec[lay][j],'Spine3')
            bands(sec[lay][6],trunk,2.34)
            rigid(sec[lay][7],root)
        continue
    weight[i]=0
    skin(i,root,clamp(1-u))
    for j in range(count):
        w=clamp(1-abs(a-j))
        if j==0 and l=='G':w+=clamp(a-7)
        for h in range(4):skin(i,panel(l,j,h),w*clamp(1-abs(u-h-1)))
for s,sign in sides:
    ids_=np.r_[np.ravel([sec['cloak'][:6],sec['lining'][:6]]),sec['turn']]
    i=ids_[V[ids_,0]*sign>105]
    bands(i,['Spine3',s+'Roll'],clamp((abs(V[i,0])-105)/61)*clamp((V[i,2]-1315)/90))
# Store the planar coordinates of the train as three weights. At impact it opens
# laterally while keeping each pair of lining samples on the same side of the cloth.
for layer in ['cloak','lining']:
    for b,row in enumerate(sec[layer][8:]):
        h=min(3,b)
        i=np.array(row)
        u=np.linspace(-1,1,27)
        target=u*[380,514,604,625,639][b]+[8,19,-6,-37,-41][b]*u**2
        target[1]=target[0]+37
        target[-2]=target[-1]-37
        x=target-V[i,0]
        y=(V[i,1]+165+(-3 if layer=="cloak" else 4))/930
        weight[i]=0
        skin(i,panel('C',0,h),clamp(x/720))
        skin(i,panel('C',4,h),clamp(-x/720))
        skin(i,panel('C',1,h),y)
        skin(i,panel('C',2,h),1-y-abs(x)/720)
for j in [0,4]:
    i=np.arange(4485,4525)
    driver=index(panel('G',j,3))
    target=index(bone('Return'+str(j),base[panel('G',j,3)],panel('G',j,3)))
    weight[i,target]=weight[i,driver]*.64
    weight[i,driver]*=.36
# Give the inner elbow room to fold when the hand comes up beside the head.
crease=bone('R_Crease',base['R_Forearm'],'R_Forearm')
for row,amt in [(12,.23),(13,.81),(14,.35)]:
    for j,factor in zip([8,9,10,11,0,1],[.12,.74,1,.92,.52,.11]):
        i=sec['arms'][1][row][j]
        delta=min(weight[i,index('R_Forearm')],amt*factor)
        weight[i,index('R_Forearm')]-=delta
        skin(i,crease,delta)
seat=bone('Seat',base[root],root)
for lay in ('cloak','lining'):
    for j in [6,7]:
        i=np.array(sec[lay][j])
        u=clamp((V[i,1]+20)/202)*(.00 if j==6 else .635)
        if j==7:u[0],u[-1]=u[1],u[-2]
        weight[i]*=1-u[:,None]
        skin(i,seat,u)
i=np.arange(4085,4245)
w=clamp((V[i,1]+20)/144)*np.repeat([.33,.38,.26,.115],40)
w=np.minimum(w,weight[i,0])
weight[i,0]-=w
skin(i,seat,w)
weight[np.ravel(sec['neck'])]=np.load(P/'review/before_4/bound.npz')['W'][np.ravel(sec['neck'])]
assert np.all(weight>=-1e-8)
bones=list(base)
J=np.argsort(-weight,axis=1)[:,:4]
W=np.take_along_axis(weight,J,axis=1)
assert len(bones)<=116 and np.allclose(W.sum(1),1)
origins=np.array(list(base.values()))
def skin_at(r,p,i):
    matrix=r[J[i]]
    q=p[J[i]]+np.einsum('...ij,...j->...i',matrix,bind[i,None]-origins[J[i]])
    return (q*W[i,:,None]).sum(1)
if __name__=='__main__':
    print(len(bones),len(V),W.min(),np.unique((W>0).sum(1),return_counts=True))
    for s,sign in sides:
        print(s,[((base[s+'Finger'+str(k)]-base[s+'Hand'])*[sign,1,1]@basis).round() for k in range(5)])
