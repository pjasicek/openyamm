"""Townswoman bind. All fitting uses mm, Z up. Only the GLB and Blender files use metres."""
from capture import *
import os
stage6=os.environ.get('ASTRA_STAGE')=='6'
stage5=os.environ.get('ASTRA_STAGE')=='5'
clay_path=work/'s5/clay.glb' if stage5 else P/'export/mm7_m372_astra.glb'
if stage6:clay_path=work/'s6/clay.glb'
animation_path=clay_path if stage5 or stage6 else work/'s4/stage3/mm7_m372_astra.glb'
from review import V,T,N,tone,tags,sections as sec,unit
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter1d
from math import sin,cos,pi,sqrt
I=np.eye(3)
X,Y,Z=I
sides=[('L',1),('R',-1)]
digits=['Thumb','Index','Middle','Ring','Pinky']
capture=np.load(work/'capture.npz')
def trans(a):return a.swapaxes(-1,-2)
def mv(a,b):return (a@b[...,None])[...,0]
def dot(a,b):return (a*b).sum(-1)
def clamp(t):return np.clip(t,0.,1.)
def ease(t):
    t=clamp(t)
    return t*t*(3-2*t)
def rot(v,deg):return Rotation.from_rotvec(unit(np.asarray(v))*np.radians(deg)).as_matrix()
def swing(u,v):
    a,b=unit(np.array(u)),unit(np.array(v))
    q=np.r_[np.cross(a,b),1+a@b]
    return Rotation.from_quat(q).as_matrix()
def blend(a,b,t):
    return Rotation.from_rotvec(t*Rotation.from_matrix(b@a.T).as_rotvec()).as_matrix()@a
def region(*names):return np.unique(T[np.isin(tags,names)])
def name(k):return {'Spine1':'B_Spine','Head':'B_Head','Neck':'B_Neck'}.get(k,'FHP '+k)

H={};B={};parents={}
def bone(k,p,h,b):
    H[k]=np.asarray(h,float);B[k]=np.asarray(b,float);parents[k]=p
    assert (not p or p in H) and np.linalg.norm(B[k]-H[k])>1
spine=links[:6]
last=None
points=[[0,0,935],[0,-4,1114],[0,-5,1218],[0,-5,1295],[0,-4,1483],[0,-5,1526],[0,-5,1660]]
for k,a,b in zip(spine,points,points[1:]):
    bone(k,last,a,b)
    last=k
for j in range(2):
    bone('Veil'+str(j),'Spine3' if not j else 'Veil0',[0,122,1490-90*j],[0,133,1400-90*j])
    bone('Cord'+str(j),'Pelvis' if not j else 'Cord0',[-99-21*j,-64-16*j,1140-88*j],[-120-21*j,-80-16*j,1052-88*j])
for j in range(8):
    a=j*pi/4
    for level,(r,z) in enumerate([(162,896),(222,548),(317,122)]):
        bone(f'Skirt{j}.{level}','Pelvis' if not level else f'Skirt{j}.{level-1}',
            [r*sin(a),-r*.82*cos(a),z],[r*sin(a),-r*.82*cos(a),z-112])
for j in (0,1,7):
    parent_bone=f'Skirt{j}.1'
    bone(f'Lining{j}',parent_bone,H[parent_bone],B[parent_bone])
mirror=dict(zip(sec['arm'],sec['mirror']))
def side_ids(r,s):return np.asarray(r if s==1 else [mirror[i] for i in r])
for h,(side,s) in enumerate(sides):
    d=side+' '
    def sidebone(k,p,a,b):
        bone(d+k,p if p in spine else d+p,np.array(a)*[s,1,1],np.array(b)*[s,1,1])
    shoulder=[157,8,1354];elbow=[235,20,1168];wrist=[316,67,982]
    hip=[72,0,935];knee=[110,-10,550];ankle=[137,1,94];toe=[146,-121,32]
    sidebone('Thigh','Pelvis',hip,knee)
    sidebone('Calf','Thigh',knee,ankle)
    sidebone('Foot','Calf',ankle,toe)
    sidebone('Toe0','Foot',toe,[148,-182,32])
    sidebone('Clavicle','Spine3',[36,0,1370],shoulder)
    sidebone('UpperArm','Clavicle',shoulder,elbow)
    sidebone('Forearm','UpperArm',elbow,wrist)
    sidebone('Hand','Forearm',wrist,[321,37,895])
    for digit,path in zip(digits,sec['paths'][h*5:]):
        p=d+'Hand'
        q=np.array([V[r].mean(0) for r in path])
        for j,(a,b) in enumerate([(0,3),(3,5),(5,7)]):
            k=d+digit+str(j+1)
            bone(k,p,q[a],q[b])
            p=k
    sidebone('Twist','Forearm',elbow,wrist)
    sidebone('XhalfForearm','UpperArm',elbow,[254,17,1113])
    sidebone('XhalfUpperArm','Clavicle',shoulder,[193,14,1261])
    sidebone('Sleeve1','Forearm',elbow,[300,-30,901])
    sidebone('Sleeve2','Sleeve1',[300,-30,901],[310,40,536])
    sidebone('Inner','Forearm',elbow,[254,17,1113])
    sidebone('Return','Forearm',elbow,[254,17,1113])
    sidebone('Round','Forearm',elbow,[254,17,1113])
    sidebone('Bend','UpperArm',elbow,[254,17,1113])
    sidebone('BellFront','Forearm',elbow,[305,-104,1090])
    sidebone('BellSide','Forearm',elbow,[400,30,820])

keys=list(H);nk=len(keys);assert nk<=110
heads=np.stack(list(H.values()));tails=np.stack(list(B.values()))
parent=np.array([keys.index(p) if p else -1 for p in parents.values()])
axes=np.tile(I,(nk,1,1))
for k,q in zip(links,capture['bind']):
    axes[keys.index(k)]=q[:,:3]
W=np.zeros((len(V),nk))
def set_weight(ids,k,value=1):W[ids,keys.index(k)]=value
def mix(ids,first,second,t):
    W[ids]=0.
    set_weight(ids,first,1-t)
    set_weight(ids,second,t)
def linear(ids,names,levels):
    W[ids]=0.
    for k,row in zip(names,np.eye(len(names))):set_weight(ids,k,np.interp(V[ids,2],levels,row))
linear(np.arange(len(V)),spine[:4],[968,1132,1220,1285])
# One rigid island includes the face roll, wire, setting and all 26 opening beads.
hood=sec['hood']
rigid=np.unique(np.r_[0:sec['head'],region('Bead'),[i for i in region('Gold') if V[i,2]>1440],hood[0],hood[1]])
neck=np.setdiff1d(region('Neck'),rigid)
linear(neck,['Spine3','Neck','Head'],[1428,1447,1471])
for j,r in enumerate(hood):
    for i,k in enumerate(r):
        front=.5-.5*cos(2*pi*i/len(r))
        f=clamp((V[k,2]-1418)/116)
        jj={19:6,20:4,21:2}.get(j,j)
        if j>=19:
            outer=hood[jj]
            f=clamp((V[outer[round(len(outer)*i/len(r))%len(outer)],2]-1418)/116)
        if jj<7:f=max(f,(1-(jj-1)/7)*front)
        w=clamp((V[k,1]-50)/67)*clamp((1505-V[k,2])/85)
        W[k]=0
        set_weight(k,'Head',f*f)
        set_weight(k,'Neck',2*f*(1-f))
        set_weight(k,'Spine3',(1-w)*(1-f)**2)
        set_weight(k,'Veil0' if V[k,2]>1390 else 'Veil1',w*(1-f)**2)
W[rigid]=0;set_weight(rigid,'Head')
for r in sec['drops']:mix(r,'Cord0','Cord1',ease((1130-V[r,2])/120))
fixed=np.setdiff1d(np.r_[region('Cord','Stone'),[i for i in region('Gold') if V[i,2]<1200]],sum(sec['drops'],[]))
W[fixed]=0;set_weight(fixed,'Spine1')
for r in sec['skirt']+sec['lining']:
    for k in r:
        x,y,z=V[k]
        phase=np.arctan2(x,-y/.82)*4/pi%8
        j=int(phase);q=phase-j
        t=np.interp(z,[35,550,895,1125],[2,1,0,-1])
        W[k]=0
        if t<0:set_weight(k,'Pelvis',-t)
        for seg,a in ((j,1-q),((j+1)%8,q)):
            for l,b in enumerate(np.maximum(0,1-abs(t-np.arange(3)))):set_weight(k,f'Skirt{seg}.{l}',a*b)
inside=np.concatenate(sec['lining'])
for j in (0,1,7):
    i=keys.index(f'Skirt{j}.1')
    set_weight(inside,f'Lining{j}',W[inside,i])
    W[inside,i]=0
for h,(side,s) in enumerate(sides):
    d=side+' '
    leg=sec['legs'][h]
    linear(leg,[d+'Foot',d+'Calf',d+'Thigh','Pelvis'],[120,369,730,940])
    mix(leg[:12],'Pelvis',d+'Thigh',.38)
    mix(leg[12:24],'Pelvis',d+'Thigh',.85)
    shoe=np.intersect1d(region('Shoe','Sole'),leg)
    mix(shoe,d+'Foot',d+'Toe0',ease((-V[shoe,1]-100)/56))
    for j,r in enumerate(sec['upper'][1:],1):
        ids=side_ids(r,s)
        if j<=3:mix(ids,'Spine3',d+'XhalfUpperArm',[0,.18,.50,.92][j])
        elif j==4:mix(ids,d+'XhalfUpperArm',d+'UpperArm',.56)
        elif j==5:mix(ids,d+'UpperArm',d+'Bend',.34)
        else:mix(ids,d+'UpperArm',d+'XhalfForearm',(.44,1)[j-6])
    start=sec['forearm']
    for j in range(4):
        r=side_ids(range(start+14*j,start+14*(j+1)),s)
        mix(r,d+'Forearm',d+'Twist',(0,.30,.64,1)[j])
    W[r]=0;set_weight(r,d+'Hand')
    palm=side_ids(range(sec['palm'],sec['arm'][-1]+1),s)
    W[palm]=0;set_weight(palm,d+'Hand')
    for digit,path in zip(digits,sec['paths'][h*5:]):
        chain=[d+'Hand']+[d+digit+str(j+1) for j in range(3)]
        for r,(step,weight) in zip(path,[(0,.3),(0,.88),(0,1),(1,.5),(1,1),(2,.48),(2,1),(2,1)]):
            mix(r,chain[step],chain[step+1],weight)
    # Four influences describe the sleeve volume in a tetrahedron. A shared rotation transports
    # normals, while the translations can shear the opening under gravity without separating its walls.
    ids=side_ids(sum(sec['bell'][1:9],[]),s)
    cuff=np.load(work/'cuffs.npz')
    coords=cuff['coords']
    cuff_basis=cuff['basis']
    cuff_shift=cuff['shift']
    cage=np.array([[-325,-2.3,-.55],[0,0,2.4],[-280,2.5,-.55],[410,-.20,-.55]])
    # Let the lining follow the drop at the narrow end, with extra ease at the forearm.
    a=np.arange(16)*pi/8
    coords[-16:,0]+=np.cos(a)*(23*ease((np.sin(a)+.68)/.31)-12)
    weights=np.c_[coords,np.ones(len(ids))]@np.linalg.inv(np.c_[cage,np.ones(4)])
    W[ids]=0
    for i,k in enumerate(['Sleeve1','Sleeve2','BellFront','BellSide']):set_weight(ids,d+k,weights[:,i])
    for rail,k in [(range(start+14,start+28),'Round'),(sec['bell'][9],'Return'),(range(start,start+14),'Inner'),(sec['upper'][6],'Bend')]:
        ids=side_ids(rail,s)
        W[ids]=0;set_weight(ids,d+k)
if stage6:W[:]=np.load(work/'motion.npz')['weights']
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
assert weights.min()>=-1e-10 and np.allclose(weights.sum(1),1) and np.allclose(W.sum(1),1),W.min()
def skin(x,r,ids=slice(None)):
    j=idx[ids]
    return ((x[j]+mv(r[j],V[ids,None]-heads[j]))*weights[ids,:,None]).sum(1)
assert abs(skin(heads,np.tile(I,(nk,1,1)))-V).max()<1e-6
if __name__=='__main__':print(nk,'bones',weights.min(),[keys[i] for i in np.where(W.max(0)==0)[0]])
