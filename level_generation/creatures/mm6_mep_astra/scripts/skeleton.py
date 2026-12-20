"""Fitted Mep rig. Millimetres and Blender axes until the action bake."""
from trials import *
from scipy.spatial.transform import Rotation as Rot
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline, PchipInterpolator
from flex import arc,spin
folder=out/'s2'
folder.mkdir(exist_ok=True)
I=np.eye(3)
T=t
V,wood=grip()
V=V.astype(float)
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def turn(x=0,y=0,z=0):return Rot.from_euler('xyz',[x,y,z],degrees=True).as_matrix()
def align(a,b):return spin(*arc(unit(a),unit(b)))
def blend(a,b,w):return Rot.from_rotvec(Rot.from_matrix(b@a.T).as_rotvec()*w).as_matrix()@a
def frame(y,z):
    y=unit(y);x=unit(np.cross(y,z))
    return np.column_stack((x,y,np.cross(x,y)))
def ramp(x):return np.clip(x,0,1)
def rise(x,a,b):
    f=ramp((x-a)/(b-a))
    return f*f*(3-2*f)
def band(x,a,b,c,d):return rise(x,a,b)-rise(x,c,d)
def vertices(*names):return np.unique(T[np.isin(tags,names)])
keys=[];heads=[];axes=[];parent=[]
W=np.zeros((len(V),110))
def joint(name,point,p=-1,axis=C):
    keys.append(name);heads.append(np.asarray(point,float));parent.append(p);axes.append(axis)
    return len(keys)-1
def assign(ids,js,weights):
    W[ids]=0
    for j,w in zip(js,weights):W[ids,j]=w
def rigid(ids,j):assign(ids,[j],[1])
def line(ids,a,b,f):assign(ids,[a,b],[1-f,f])
rootjoint=joint('Root',[0,0,0])
hips=joint('B_Hips',[0,0,920],rootjoint)
spine=joint('B_Spine',[0,0,1090],hips)
collar=joint("Collar",[0,0,1440],spine)
neck=joint('B_Neck',[0,-9,1406],spine)
head=joint('B_Head',[0,-12,1483],neck)
for side,key in zip(['Left','Right'],['eye','eye_R']):
    joint('Socket_Eye_'+side,V[marks[key]],head)
beard=joint('Beard',[0,-105,1473],neck)
tip=joint('BeardEnd',[0,-111,1415],spine)
wrap=joint('Nape',[0,73,1538],neck)
trail=joint('WrapTail',[0,98,1474],spine)
coat=joint('Coat',[0,0,1038],hips)
hem=joint('CoatHem',[0,0,932],coat)
sash=joint('Sash',[0,-147,1042],coat)
tie=joint('Tie',[0,-153,933],sash)
end=joint('Tassels',[0,-161,828],tie)
rigid(slice(None),spine)
rigid(slice(sec['head']),head)
for j,row in enumerate(sec['neck']):
    assign(row,[head,neck,collar],[(.77,.29,.035,0)[j],(.23,.68,.77,.48)[j],(0,.03,.195,.52)[j]])
hair=vertices('Beard')
hair=hair[(V[hair,2]<1473)&(V[hair,1]<-62)]
z=V[hair,2]
# Let the inside clear the lapel sooner while the outside follows the jaw farther.
f=rise(z,1495,1484+V[hair,1])
g=.12*rise(z,1410,1342)
assign(hair,[head,beard,tip],[1-f,f*(1-g),f*g])
# Round the two panels together over the collar without flattening their pleats.
panels=V[2526:2606].reshape(4,20,3)
panels[:,:,1:]+=np.array([[0,4],[-5,4],[-10,3],[-1,0]])[:,None,:]
tails=vertices('Tail')
z=V[tails,2]
f=rise(z,1527,1463);g=.86*rise(z,1489,1437)
assign(tails,[head,wrap,trail],[1-f,f*(1-g),f*g])
ids=np.arange(sec['neck'][-1][-1]+1,3694)
z=V[ids,2]
f=rise(z,1250,1130)
g=rise(z,1034,843)
assign(ids,[spine,coat,hem],[1-f,f*(1-g),f*g])
ids=np.arange(2738,2822)
line(ids,spine,collar,rise(V[ids,2],1364,1439))
ids=np.arange(3366,3666)
z=V[ids,2]
f=rise(z,1038,987);g=rise(z,992,890);l=rise(z,876,767)
assign(ids,[coat,sash,tie,end],[1-f,f*(1-g),g*(1-l),l])
pants=[];legs=[];arms=[];digits=[];rings=[];feet=[];palm=[]
for side,name in enumerate(['Left','Right']):
    sign=1-2*side
    flip=np.array([sign,1,1])
    ids=np.arange(3694+459*side,4153+459*side)
    z=V[ids,2]
    thigh=joint(name+'UpLeg',[sign*105,1,911],hips)
    knee=joint(name+'Leg',[sign*137,-20,520],thigh)
    foot=joint(name+'Foot',[sign*163,13,105],knee)
    legs.append((thigh,knee,foot))
    f=rise(z,725,596);g=rise(z,637,413);l=rise(z,285,107)
    assign(ids,[hem,thigh,knee,foot],[1-f,f*(1-g),g*(1-l),l])
    # Reinforce the inner knee on the tight folds of the raised trouser leg.
    arcs=[]
    for j in range(2,8):
        ring=ids[12*j:12*(j+1)]
        arcs.append(joint(name+'Knee'+str(j),V[ring].mean(0),thigh))
        rigid(ring,arcs[-1])
    pants.append(arcs)
    feet.append(ids[z<94])
    # Re-space the sleeve sections in bind. Leave the shoulder seam and the hand fixed.
    for j,d in enumerate([0,0,-6,-12,-12,-8,-3,6,12,11,10,9,9,9,8,6,3]):
        row=np.array(sec['loops'][j])+side*half
        V[row]+=np.array([.6*sign,0,-.8])*d
        if j==1:
            inner=np.array(sec['loops'][0])+side*half
            outer=np.array(sec['loops'][2])+side*half
            f=rise(np.linalg.norm(V[row]-V[inner],axis=1),32,7)
            V[row]+=f[:,None]*((V[inner]+V[outer])*.5-V[row])
    chain=[];prior=spine
    for j,row in enumerate(sec['loops']):
        pts=V[np.array(row)+side*half]
        a=pts.mean(0)
        if j==0:kind='UpperArm'
        elif j==5:kind='Elbow'
        elif j==13:kind='Forearm'
        elif j>13:kind=f'ForearmTwist{j}'
        else:kind=f'UpperArmLoop{j}' if j<5 else f'ForearmCuff{j}'
        prior=joint(name+kind,a,prior)
        chain.append(prior)
        rigid(np.array(row)+side*half,prior)
    rings.append(chain)
    hand=joint(name+'Hand',wrist*flip,prior)
    arms.append((chain[0],chain[5],hand))
    rigid(np.arange(sec['hand']+half*side,sec['arms']+half*(1+side)),hand)
    palm.append(joint('Socket_Palm_'+name,(wrist+basis@[0,-12,53])*flip,hand))
    for j,label in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
        rows=np.array(paths[side*5+j])
        centers=V[rows].mean(1)
        prior=hand
        ph=[]
        at=[0,4,7] if not j else [0,3,6]
        for k,r in enumerate(at):
            d=centers[min(r+2,len(rows)-1)]-centers[r]
            prior=joint(name+label+str(k+1),centers[r],prior,frame(d,flip*basis[:,0]))
            ph.append(prior)
        for k,row in enumerate(rows):
            l=np.interp(k,at,[0,1,2])
            weights=np.maximum(0,1-np.abs(l-np.arange(3)))
            pad=1 if k==0 else .25 if k==1 else 0
            assign(row,[hand,*ph],[pad,*((1-pad)*weights)])
        digits.append(ph)
shaft0=np.diag(right)@basis@np.array([[0,0,-1],[0,1,0],[-1,0,0]])
pole=joint('Staff',(wrist+basis@[0,-26.8,94])*right,arms[1][2],shaft0@C)
socket=joint('Socket_Staff_Head',heads[pole]+330*shaft0[:,2],pole,shaft0@C)
heads=np.array(heads);axes=np.array(axes)
W=W[:,:len(keys)]
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
assert weights.min()>=0 and np.allclose(weights.sum(1),1)
assert np.allclose((V[marks['eye']]-heads[head]),heads[head+1]-heads[head])
assert np.max(abs(wood-staff['v']@shaft0.T*1000-heads[pole]))<.001
def skin(x,q):
    r=(q[idx]*weights[:,:,None,None]).sum(1)
    return (r@V[:,:,None])[:,:,0]+W@(x-(q@heads[:,:,None])[:,:,0])
def carry(x,q,j,p):
    x[j]=x[p]+q[p]@(heads[j]-heads[p])
    q[j]=q[p]
def prop(x,q):
    return (wood-heads[pole])@q[pole].T+x[pole]
if __name__=='__main__':
    print(len(keys),keys)
    print('rest',np.max(abs(skin(heads,np.tile(I,(len(keys),1,1)))-V)))


# Open the underarm for the skin bind. Each ring keeps its cross section, the palm, its
# chains, sockets and actual prop move as one piece. Posed joints stay in donor world space.
def open_bind():
    x=heads.copy();q=np.tile(I,(len(keys),1,1))
    for s,chain in enumerate(rings):
        sign=1-2*s
        pivot=np.array([170*sign,0,1310])
        last=legs[1][0] if not s else len(keys)
        for j in range(chain[0],last):
            w=min(j-chain[0],3)
            q[j]=turn(y=-sign*[15,26,35,36][w])
            x[j]=pivot+q[j]@(heads[j]-pivot)+[sign*9*w,0,0]
    return skin(x,q),x,q
bind,Hbind,Qbind=open_bind()
