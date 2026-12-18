"""Anatomical bind and weights. Distances are in metres, Blender axes."""
from source import P,np
from scipy.spatial.transform import Rotation
from math import sin,cos,pi,radians
import json
work=P/'work'
surface=np.load(work/'surface.npz')
V,E,T,tags=[surface[x] for x in ('v','e','tri','tag')]
rings=json.loads((work/'rings.json').read_text())
sides=(('L',1),('R',-1))
digits=('Thumb','Index','Middle','Ring','Little')
I=np.eye(3)
def unit(v): return v/np.linalg.norm(v)
def between(a,b,x): return (1-x)*a+x*b
def ramp(v,a,b): return min(1,max(0,(v-a)/(b-a)))
def ease(v,a,b):
    f=ramp(v,a,b)
    return f*f*(3-2*f)
def swing(a,b):
    a,b=unit(a),unit(b)
    return Rotation.from_quat([*np.cross(a,b),1+a@b]).as_matrix()
def basis(d,n):
    d=unit(d)
    u=unit(np.cross(d,n))
    return np.stack((d,np.cross(u,d),u),1)
def rot(d,degree): return Rotation.from_rotvec(unit(np.asarray(d))*radians(degree)).as_matrix()
def rx(a): return rot(I[0],a)
def ry(a): return rot(I[1],a)
def rz(a): return rot(I[2],a)
def blend(a,b,t): return Rotation.from_rotvec(t*Rotation.from_matrix(b@a.T).as_rotvec()).as_matrix()@a

# Armature topology. The knuckle line and thumb chain are taken from the actual web and digit loops.
parent,H,B={},{},{}
def bone(name,p,h,b):
    assert name not in parent and (p is None or p in parent)
    parent[name]=p
    H[name]=np.array(h,dtype=float)
    B[name]=np.array(b,dtype=float)
def chain(prefix,p,joints):
    for k,(a,b) in enumerate(zip(joints,joints[1:]),1):
        bone(prefix+str(k),p,a,b)
        p=prefix+str(k)

bone('Pelvis',None,(0,0,.92),(0,0,1.05))
bone('Spine','Pelvis',B['Pelvis'],(0,0,1.15))
bone('Ribs','Spine',B['Spine'],(0,0,1.22))
bone('Chest','Ribs',B['Ribs'],(0,.01,1.35))
bone('Neck','Chest',B['Chest'],(0,.005,1.455))
bone('Head','Neck',B['Neck'],(0,0,1.635))
chain('Plait','Head',[(0,.098,1.42),(0,.12,1.36),(0,.12,1.30),(0,.11,1.23),(0,.11,1.17)])
for j in range(8):
    a=j*pi/4
    chain(f'Skirt{j}.','Pelvis',[(x*sin(a),-y*cos(a),z) for x,y,z in
                 [(.14,.11,.975),(.24,.18,.72),(.31,.24,.43),(.36,.28,.16)]])
    # Paired fold controls follow the low rail during locomotion. During the fall
    # their different depths let the pleats compress to the floor around the ankles.
    for stem,y in [('Under',.012),('Wing',-.012),('Edge',.024)]:
        if stem=='Edge' and 3<=j<=5: continue
        b=f'Skirt{j}.3'
        bone(f'Skirt{j}.{stem}',b,H[b]+[0,y,-.12],B[b]+[0,y,0])
frames={}
for side,s in sides:
    centers=[[V[r].mean(0) for r in path] for path in (rings[:5] if s>0 else rings[5:])]
    bone('Thigh'+side,'Pelvis',(.095*s,0,.92),(.111*s,-.013,.498))
    bone('Calf'+side,'Thigh'+side,B['Thigh'+side],(.133*s,.018,.089))
    bone('Foot'+side,'Calf'+side,B['Calf'+side],(.147*s,-.119,.019))
    bone('Clavicle'+side,'Chest',(.031*s,-.043,1.31),(.156*s,.015,1.28))
    bone('Upper'+side,'Clavicle'+side,B['Clavicle'+side],(.262*s,.018,1.098))
    bone('Fore'+side,'Upper'+side,B['Upper'+side],(.396*s,.001,.919))
    for label,p in [('Counter','Upper'),('Twist','Fore')]:
        k=p+side
        bone(label+side,k,between(H[k],B[k],.33),between(H[k],B[k],.92))
    wrist=B['Fore'+side]
    line=np.array([p[0] for p in centers[1:]])
    bone('Hand'+side,'Fore'+side,wrist,line.mean(0))
    direction=unit(line.mean(0)-wrist)
    frames[side]=basis(direction,s*np.cross(direction,line[-1]-line[0]))
    for d,cs in enumerate(centers):
        pivots=[cs[i] for i in ([0,2,5,-1] if d==0 else [0,3,6,-1])]
        chain(digits[d]+side,'Hand'+side,pivots)
keys=list(H)
labels=[set() for v in V]
for tag,t in zip(tags,T):
    for i in t: labels[i].add(tag)
weights=[]
def pair(a,b,f): return {a:1-f,b:f}
def strip(a,b,f):
    return {i:x for i,x in [(a,1-f),(b,f)] if x>1e-8}
# The first pleated ring starts the 56 longitudinal rails. Keep its indices through the two hem rolls.
skirt_start=min(i for i,ls in enumerate(labels) if ls=={'Skirt'})
for j in range(15):
    assert all(labels[k]&{'Skirt','Hem lower','Hem upper'} for k in range(skirt_start+j*56,skirt_start+(j+1)*56))
def drape(i,a):
    x,y,z=V[i]
    x=abs(x)
    ring=(i-skirt_start)//56
    advance=0
    if ring<15:
        t=a*pi/4
        pleat=(1+cos(14*t))*.5
        lateral=(.416-.16*(z-.15))*sin(t)
        x=abs(lateral)
        arch=ease(x,.00,.135)*ease(x,.34,.24)
        high=np.interp(ring,[6,7,10,11,12,13,14],[.282,.282,.284,.28,.272,.128,.006])
        low=np.interp(ring,[6,7,10,11,12,13,14],[.259,.244,.234,.223,.213,.102,.006])
        wing=ease(x,.275,.382)
        front=between(between(low,high,arch),.029+max(0,z-.16)*.46,wing)
        rear=.004+.012*ramp(z,.16,.47)
        height=between(rear,front,ease(y,.05,-.10))+(.003+.023*ramp(z,.16,.35))*pleat*ease(y,.06,-.10)
        if ring==14:
            height=between(height,.006,ease(cos(t),-.11,.16))
        if ring==13 and abs(cos(t))<.64:
            height+=.011*ease(y,.05,-.10)
        advance=np.interp(ring,[6,7,10,11,12,13,14],[.05,.125,.23,.29,.298,.301,.297])*ease(cos(t),-.206,.72)
    elif z<.30:
        height=between(.022,.224,ease(y,.136,-.128))
        height=between(height,.026,ease(x,.253,.28))
        if x>.25: height=.013-.004*y/.125
        if x<.10 and y<0: height=.161 if x<.04 else .167
        lateral=V[i,0]*1.075
        advance=.263*ease(y,0,-.121)
    else:
        height=between(.041,.192,ease(y,.13,-.11))
        if abs(V[i,0])<.001 and abs(y)<.10: height=.119-.028*y/.067
        if x>.22: height=.103+.046*(-y/.066)
        lateral=V[i,0]
    offset=.159-y-height
    dx=lateral-V[i,0]
    # Transverse fold triangle and forward sweep. Give each control to the
    # adjacent rail that best preserves the original locomotion weights.
    length=advance/1.1
    high=(offset+.54-.54*length)/1.44
    right=(1-high-length+dx/.28)*.5
    assert min(high,right,1-high-right-length)>=0
    remaining=1-a%1
    j=int(a)
    out={}
    controls=[('3',1-high-right-length),('Under',high),('Wing',right),('Edge',length)]
    if length:
        def error(bits):
            return abs(remaining-sum(value for n,(_,value) in enumerate(controls) if bits>>n&1))
        choice=min(range(16),key=error)
    for n,(stem,value) in enumerate(controls):
        u=min(value,remaining) if length==0 else (value if choice>>n&1 else 0)
        out[f'Skirt{j}.{stem}']=u
        out[f'Skirt{(j+1)%8}.{stem}']=value-u
        remaining-=u
    return out

def garment(i):
    x,y,z=V[i]
    side='L' if x>0 else 'R'
    x=abs(x)
    ls=labels[i]
    if ls&{'Belt','Brass'}: return {'Pelvis':1}
    if ls&{'Skirt','Lining','Hem lower','Hem upper'} and 'Calf' not in ls:
        if z>1.05: return {'Pelvis':1}
        if i<skirt_start+840:
            a=((i-skirt_start)%56)/7
        else:
            a=np.arctan2(V[i,0],-y*1.35)*4/pi%8
        j=int(a)
        if z>.86:
            f=min(.18,ramp(z,1.05,.975)*.18,ramp(z,.86,.97)*.18)
            l=.5+.5*sin(a*pi/4)
            g=ramp(z,1.05,.91)*(1-f)
            return {'Pelvis':1-g-f,'ThighL':f*l,'ThighR':f*(1-l),f'Skirt{round(a)%8}.1':g}
        d=1+ramp(z,.86,.59)+ramp(z,.59,.28-.126*ramp(y,0,.15))
        if i>=skirt_start+6*56:
            if ls=={'Lining'} and abs(V[i,0])<.001 and abs(y)<.10: return drape(i,2+.58*y/.067)
            return drape(i,a)
        return {f'Skirt{j%8}.{k}':u*v for j,u in strip(j,j+1,a-j).items()
                for k,v in strip(int(d),int(d)+1,d%1).items()}
    if ls&{'Shoe','Foot','Strap','Sole','Calf'}:
        if z>.27:
            g=.56 if z>.3 else .22
            return {'Calf'+side:1-g,**{f'Skirt{2 if side=="L" else 6}.{k}':v*g for k,v in [('3',.3125),('Wing',.3125),('Under',.375)]}}
        return pair('Foot'+side,'Calf'+side,ease(z,.085,.184))
    if ls&{'Tie','Braid'}:
        d=1+ramp(z,1.375,1.325)+ramp(z,1.325,1.268)+ramp(z,1.268,1.20)
        if z>1.405: return pair('Head','Plait1',ramp(z,1.425,1.405))
        return {f'Plait{k}':w for k,w in strip(int(d),int(d)+1,d%1).items()}
    if ls&{'Face','Ear','Hair','Band','Eye','Brow','Iris','Lip','Limbus','Lash','Pupil'}:
        return {'Head':1}
    if 'Neck' in ls:
        return pair('Neck','Head',ease(z,1.375,1.433))
    if 'Skin' in ls or 'Chemise' in ls:
        return pair('Chest','Neck',ease(z,1.33,1.38))
    if 'Cuff' in ls: return {'Upper'+side:1}
    if 'Sleeve' in ls:
        t=ramp(x+.25*(1.28-z),.128,.223)
        # Ease out of the torso gradually at the inside of the puff.
        seam=ease(x,.169,.124)*ease(z,1.255,1.20)
        t*=1-.256*seam
        c=.3*(1-t)*(1-.17*seam)
        return {'Chest':1-t-c,'Clavicle'+side:c,'Counter'+side:t*.73,'Upper'+side:t*.27}
    if 'Bodice' in ls:
        if z<1.17: return pair('Pelvis','Spine',ease(z,1.09,1.17))
        if z<1.215: return pair('Spine','Ribs',ramp(z,1.17,1.215))
        return pair('Ribs','Chest',ease(z,1.215,1.27))
    if 'Arm' in ls:
        v=V[i]-H['Fore'+side]
        axis=B['Fore'+side]-H['Fore'+side]
        t=v@axis/(axis@axis)
        if t<.85:
            u=ramp(t,-.31,.32)
            tw=ramp(t,.15,.85)
            return {'Upper'+side:1-u,'Fore'+side:u*(1-tw),'Twist'+side:u*tw}
        return pair('Twist'+side,'Hand'+side,ramp(t,.85,1.09))
    assert ls&{'Hand','Nail'},ls
    return {'Hand'+side:1}
weights=[garment(i) for i in range(len(V))]
for j,path in enumerate(rings):
    side='L' if j<5 else 'R'
    digit=digits[j%5]+side
    for k,row in enumerate(path):
        if j%5==0: t=[.36,.87,1.45,2,2.1,2.52,2.94,3,3,3][k]
        else: t=[0,.79,1,1.5,2,2,2.5,3,3,3,3][k]
        if t==0: continue
        a=int(t)
        for i in row:
            weights[i]=pair('Hand'+side if a==0 else digit+str(a),digit+str(min(3,a+1)),t-a) if t<3 else {digit+'3':1}
W=np.zeros((len(V),len(keys)))
for i,row in enumerate(weights):
    for k,w in row.items():
        if w>1e-7: W[i,keys.index(k)]=w
W/=W.sum(1,keepdims=True)
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4 and np.all(W.sum(0)>0)
assert len(keys)<=110
indices=np.argsort(-W,axis=1)[:,:4]
values=np.take_along_axis(W,indices,axis=1)
def skin(R,X):
    matrices=np.asarray([R[k] for k in keys])
    delta=np.array([X[k]-R[k]@H[k] for k in keys])
    A=matrices[indices]
    return np.einsum('nk,nki->ni',values,np.einsum('nkij,nj->nki',A,V)+delta[indices])
if __name__=='__main__':
    print(len(keys),W.shape,frames)
    assert np.allclose(skin({k:I for k in keys},H),V)
