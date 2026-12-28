"""Adapt the house archer's hand pattern and joint conventions. Build elf skin and gear."""
import math, os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Ro, Slerp
from scipy.ndimage import gaussian_filter1d
P = Path(__file__).resolve().parents[1]; g = dict(np.load(P.parent / 'mm7_m154_opus/work/rig.npz')); MIR = True; MM = np.diag([-1., 1, 1])
sw = lambda n: n.replace('_L_', '_#_').replace('_R_', '_L_').replace('_#_', '_R_') if '_L_' in n or '_R_' in n else n[:-2] + ('.R' if n.endswith('.L') else '.L') if n[-2:] in ('.L', '.R') else n
def flip_axes(n):                                          # the mirrored rest axes keep each joint's convention (x back along the bone, + about y closes)
    return np.diag([-1., 1, 1]) if n.startswith(('Bow', 'Arrow', 'Socket')) else np.diag([1., 1, -1]) if n.endswith('_Hand') else np.diag([1., -1, 1])
RR = g['R'].copy()
if MIR:
    g['v'] = g['v'] * [-1, 1, 1]; g['n'] = g['n'] * [-1, 1, 1]; g['f'] = g['f'][:, ::-1]; g['pos'] = g['pos'] * [-1, 1, 1]; g['R'] = np.array([MM @ r @ flip_axes(str(n)) for r, n in zip(g['R'], g['names'])]); g['names'] = np.array([sw(str(n)) for n in g['names']]); g['parts'] = np.array([sw(str(n)) for n in g['parts']])
    hl, hr = g['handL'] * [-1, 1, 1], g['handR'] * [-1, 1, 1]; g['handL'], g['handR'] = hr, hl; tl, tr = g['tipsL'] * [-1, 1, 1], g['tipsR'] * [-1, 1, 1]; g['tipsL'], g['tipsR'] = tr, tl

ix={n:i for i,n in enumerate(g['names'])}
pos,R=g['pos'],g['R']
old=pos.copy()
X,Y,Z=np.eye(3)
def unit(v): return v/np.linalg.norm(v)
def basis(i,j,y):
    x=unit(pos[i]-pos[j])
    y=unit(y-x*(x@y))
    R[i]=np.c_[x,y,np.cross(x,y)]

pos[:6]=[[0,0,.953],[0,.015,1.05],[0,.01,1.16],[0,0,1.483],[0,-.02,1.542],[-.154,.121,1.513]]
for side,d in [('L',1),('R',-1)]:
    k=lambda n:ix[f'B_{side}_{n}']
    a,b,c=k('UpperArm'),k('Forearm'),k('Hand')
    pos[k('Clavicle')]=[d*.020,-.025,1.405]
    pos[a]=[d*.155,-.007,1.385]
    pos[b]=[d*.247,.011,1.187]
    pos[c]=[d*.363,-.011,.946]
    pos[c+1:c+16]=pos[c]+.94*(old[c+1:c+16]-old[c])
    pos[k('Pauldron')]=pos[a+1]=pos[a]
    pos[b+1]=.5*(pos[c]+pos[b])
    basis(a,b,X)
    basis(b,c,X)
    R[a+1]=R[a]
    R[b+1]=R[b]
    a,b,c=k('Thigh'),k('Calf'),k('Foot')
    pos[a]=[d*.088,.003,.935]
    pos[b]=[d*.13,-.012,.546]
    pos[c]=[d*.196,.010,.08]
    pos[c+1]=[d*.196,-.122,.023]
    basis(a,b,-X)
    basis(b,c,-X)
h=ix['B_L_Hand']
bo=ix['Bow']
pos[bo]=pos[h]+.94*(old[bo]-old[h])
for k,z in zip(['BowTop','BowBottom','BowNock'],[.59,-.59,.074]):
    pos[ix[k]]=pos[bo]+R[bo]@[0,.178,z]
pos[ix['Arrow']]=pos[ix['Socket_Arrow_Release']]=pos[bo]+R[bo]@[.018,-.203,.075]
body=np.load(P/'work/figure.npz')
V,F,M,W,A=[],[],[],[],[]
def append(v,f,m,w,a):
    F.extend(np.array(f)+len(V))
    V.extend(v)
    M.extend([m]*len(f) if isinstance(m,str) else m)
    W.extend(np.eye(len(pos))[ix[w]][None].repeat(len(v),0) if isinstance(w,str) else w)
    A.extend([a]*len(v) if isinstance(a,str) else a)
def smooth(a,b,z):
    t=np.clip((z-a)/(b-a),0,1)
    return t*t*(3-2*t)
v,f,mat=body['v'],body['f'],body['mat']
tags=np.empty(len(v),'U24')
tags[f]=mat[:,None]
weights=np.zeros((len(v),len(pos)))
for i,(x,y,z) in enumerate(v):
    tag=tags[i]
    side='L' if x>0 else 'R'
    x=abs(x)
    w=weights[i]
    def put(n,q):
        w[ix['B_'+(side+'_' if n in limb else '')+n]]+=q
    limb=['Thigh','Calf','Toe0','Foot','UpperArm','UpperArmTwist','Forearm','ForearmTwist','Clavicle','Hand']
    if tag in ('Collar',):
        put('Spine1',1)
    elif z>1.462 and x<.124:
        neck=smooth(1.44,1.514,z)
        head=smooth(1.501,1.555,z) if y>-.063 or z<1.515 else 1
        put('Head',head)
        put('Neck',neck*(1-head))
        put('Spine1',(1-neck)*(1-head))
        tags[i]='Head' if head>.45 else 'Neck'
    elif tag in ('Pouch','Tooth') or (tag=='Tab' and z<1.07):
        put('Pelvis',1)
    elif tag in ('Pocket','Flap','Pin') and z<.89:
        put('Thigh',1)
        tags[i]='Pocket.'+side
    elif z<.91 or (z<1.036 and x<.21):
        hip=smooth(.99,.78,z)*(.68+.32*smooth(0,.082,x))
        calf=smooth(.599,.496,z)
        foot=smooth(.14,.060,z)
        toe=smooth(-.10,-.146,y)
        put('Pelvis',(1-hip)*(1-calf))
        put('Thigh',hip*(1-calf))
        put('Calf',calf*(1-foot))
        put('Foot',foot*(1-toe))
        put('Toe0',foot*toe)
        tags[i]=('Boot.' if z<.19 else 'Leg.')+side
    else:
        arm=smooth(.105,.188,x)*smooth(.14,.068,abs(y)) if z>1.315 else 0.
        if tag in ('Arm','Wrap','Guard') or x>.175: arm=max(arm,smooth(.118,.163,x))
        if tag=='Edge' and x>.16: arm=1.
        clav=(1-arm)*smooth(.047,.149,x)*smooth(1.26,1.436,z)
        u=1-arm-clav
        chest=smooth(1.038,1.16,z)
        hip=smooth(1.13,1.012,z)
        put('Spine1',u*chest)
        put('Spine',u*(1-chest)*(1-hip))
        put('Pelvis',u*(1-chest)*hip)
        put('Clavicle',clav)
        t=(x-.247)*.43-(z-1.187)*.903
        elbow=smooth(-.056,.053,t)
        roll=smooth(-.033,-.168,t)
        twist=smooth(.048,.188,t)
        wrist=smooth(.211,.292,t)
        put('UpperArm',arm*(1-elbow)*(1-roll))
        put('UpperArmTwist',arm*(1-elbow)*roll)
        put('Forearm',arm*elbow*(1-twist))
        put('ForearmTwist',arm*elbow*twist*(1-wrist))
        put('Hand',arm*elbow*twist*wrist)
        if arm>.38: tags[i]=('Mail.' if elbow>.5 else 'Arm.')+side
        elif z>1.057: tags[i]='Chest'
# Smooth across the shared axillary seam without carrying the chest into the elbow.
edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
ids=(v[:,2]>1.195)&(v[:,2]<1.46)&(np.abs(v[:,0])>.086)
for _ in range(4):
    accum=np.zeros_like(weights)
    np.add.at(accum,edges[:,0],weights[edges[:,1]])
    weights[ids]=.43*weights[ids]+.57*accum[ids]/accum[ids].sum(1,keepdims=True)
v=v.copy()
# Match crown to chin height to the native profile. Keep the eye line and
# the side clearance for the arrow, with the change fading out at the neck.
head=(tags=='Head')|(tags=='Neck')
v[head,2]+=.107*(v[head,2]-1.596)*smooth(1.462,1.51,v[head,2])
# Teeth hanging forward from the left hip.
for i in np.flatnonzero(tags=='Tooth'):
    x,y,z=v[i]
    v[i,1]-=.031
    w=.34
    weights[i,ix['B_L_Thigh']]=w
    weights[i,ix['B_Pelvis']]=1-w
tie=(tags=='Tab')&(v[:,0]>.04)&(v[:,0]<.13)&(v[:,2]<1.01)&(v[:,1]<-.058)
weights[tie,ix['B_L_Thigh']]=.34
weights[tie,ix['B_Pelvis']]=.66
append(v,f,mat,weights,tags)
for side in 'LR':
    c=ix[f'B_{side}_Hand']
    sel=(g['parts'][g['part']]=='Hand.'+side)
    v=pos[c]+.94*(g['v'][sel]-old[c])
    f=g['f'][sel[g['f']].all(1)]
    # Tuck the top end of the hand pattern under the leather gauntlet.
    u=unit(pos[ix[f'B_{side}_Forearm']]-pos[c])
    L=(v-pos[c])@u
    v-=((v-pos[c])-L[:,None]*u)*(.48*smooth(-.018,.034,L))[:,None]
    w=g['w'][sel].copy()
    fh=sel.cumsum()[f]-1
    edges={(a,b) for face in fh for a,b in zip(face,np.roll(face,-1))}
    rim=[(b,a) for a,b in edges if (b,a) not in edges]
    assert len(rim)==16
    ids=[a for a,b in rim]
    end=len(v)
    v=np.vstack([v,v[ids].mean(0)])
    w=np.vstack([w,w[ids].mean(0)])
    fh=np.vstack([fh,[(a,b,end) for a,b in rim]])
    append(v,fh,'Skin',w,'Hand.'+side)
# The quiver tapers to a blunt cap. All exposed pins and vanes have closed backs.
q=pos[5]
axis=unit(q-[.129,.134,1.074])
u=unit(np.cross(Y,axis))
b=np.cross(axis,u)
def tube(org,u,b,rows,n,mat,part):
    v=[]; f=[]
    a=np.cross(u,b)
    for j,(z,x,y) in enumerate(rows):
        for i in range(n):
            t=math.tau*i/n
            d=org+z*a+x*math.cos(t)*u+y*math.sin(t)*b
            if mat=='Pouch':
                d+=u*(.012*math.sin(14*z)+.003*math.cos(3*t+17*z))
                d+=b*.002*math.sin(4*t+24*z)
                if z>=-.026:
                    d+=a*.0033*math.sin(3*t+.4)+u*.002*math.sin(4*t)
            v.append(d)
            if j:
                k=(j-1)*n+i
                l=(j-1)*n+(i+1)%n
                f.extend([(k,l,l+n),(k,l+n,k+n)])
    k=len(v)-n
    for i in range(1,n-1): f.extend([(0,i+1,i),(k,k+i,k+i+1)])
    append(v,f,mat,'B_Quiver',part)
tube(q,u,b,[(z,r,r*.81) for z,r in [(-.442,.044),(-.434,.055),(-.414,.056),(-.407,.051),
    (-.328,.050),(-.233,.048),(-.100,.045),(-.014,.045),(-.011,.048),(0,.047),(0,.041),(-.074,.039)]],10,'Pouch','Quiver')
for z in np.linspace(-.394,-.046,8):
    r=.045-.013*z
    tube(q+axis*z+u*(.012*np.sin(14*z)+.006),axis,u,[(r*.81-.007,.008,.008),(r*.81+.003,.009,.009),(r*.81+.006,.006,.006)],5,'Pin','Quiver')
for j,(x,y,h) in enumerate([(-.018,0,.172),(.018,0,.169),(0,.013,.19),(0,-.013,.199)]):
    o=q+u*x+b*y
    tube(o,u,b,[(-.07,.004,.004),(h,.005,.005)],5,'Shaft','Arrows')
    for s in [-1,1]:
        tube(o+s*u*.013,u,b,[(h-.126,.003,.002),(h-.077,.019,.005),(h-.022,.020,.005),(h-.009,.008,.001)],4,'Fletch','Fletching')
for i in range(3):
    root=q-axis*(.087+i*.115)-u*.033+b*.011
    d=unit([.022,.044,-1])
    flat=unit(np.cross(d,Y))
    size=[1,.94,.76][i]
    tube(root,flat,np.cross(d,flat),[(0,.004,.004),(.036,.005,.004),
         (.075*size,.023,.005),(.116*size,.027,.004),(.166*size,.002,.001)],5,'Feather','Feather')
for key,j,a in [('bow',bo,'Bow'),('arrow',ix['Arrow'],'Arrow.live')]:
    gear=np.load(P/f'work/{key}.npz')
    vv=gear['v']
    w=np.zeros((len(vv),len(pos)))
    w[:,j]=1
    if key=='bow':
        for name,sign in [('BowTop',1),('BowBottom',-1)]:
            k=np.clip((sign*vv[:,2]-.10)/.49,0,1)**1.62
            w[:,ix[name]]=k
            w[:,j]-=k
    append(pos[j]+vv@R[j].T,gear['f'],gear['mats'][gear['m']],w,a)
vv=[];ff=[];ww=[]
for j,n in enumerate(['BowBottom','BowNock','BowTop']):
    for i in range(5):
        a=i*math.tau/5
        vv.append(pos[ix[n]]+R[bo]@[.002*math.cos(a),.002*math.sin(a),0])
        ww.append(np.eye(len(pos))[ix[n]])
        if j:
            k=(j-1)*5+i
            l=(j-1)*5+(i+1)%5
            ff.extend([(k,l,l+5),(k,l+5,k+5)])
for i in range(1,4): ff.extend([(0,i+1,i),(10,10+i,11+i)])
append(vv,ff,'String',ww,'String')
V,F,W=np.array(V),np.array(F),np.array(W)
N=np.zeros_like(V)
d=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
for i in range(3): np.add.at(N,F[:,i],d/np.maximum(np.linalg.norm(d,axis=1)[:,None],1e-10))
N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-10)
from shading import finish
N=finish(N,F,np.asarray(M))
# Blend the locks into the cap at the root, retaining relief at the tips.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
graph=coo_matrix((np.ones(F.size),(F.ravel(),F[:,[1,2,0]].ravel())),shape=(len(V),len(V)))
_,piece=connected_components(graph,directed=False)
hair=np.unique(F[np.array(M)=='Hair'])
cap=hair[piece[hair]==np.bincount(piece[hair]).argmax()]
locks=np.setdiff1d(hair,cap)
dist,near=cKDTree(V[cap]).query(V[locks],4)
avg=N[cap[near]].mean(1)
w=(.88*smooth(1.626,1.66,V[locks,2])+.08)[:,None]
N[locks]=N[locks]*(1-w)+w*avg
N[locks]/=np.linalg.norm(N[locks],axis=1)[:,None]
W[np.arange(len(W))[:,None],np.argsort(-W,axis=1)[:,4:]]=0
W/=W.sum(1)[:,None]
print('triangle budget',len(F))
assert len(F)<=12000
_,count=np.unique(np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0,return_counts=True)
assert np.all(count==2)
assert np.allclose(W.sum(1),1) and np.allclose(np.linalg.det(R),1)
mats,mat=np.unique(M,return_inverse=True)
parts,part=np.unique(A,return_inverse=True)
print(len(V),len(F),parts)
# Interpose a half-bend and a half-roll on each arm. Linear skinning directly
# between the endpoints collapses the inside of a tight elbow or turning cuff.
parents=list(g['parent'])
joint_names=list(g['names'])
for side in 'LR':
    upper,fore,twist=(ix['B_'+side+'_'+n] for n in ('UpperArm','Forearm','ForearmTwist'))
    for helper,a,b in [('Elbow',upper,fore),('Radius',fore,twist)]:
        joint_names.append('B_'+side+'_'+helper)
        parents.append(fore)
        pos=np.vstack([pos,pos[fore]])
        R=np.concatenate([R,R[fore:fore+1]])
        blend=np.minimum(W[:,a],W[:,b])
        W[:,a]-=blend
        W[:,b]-=blend
        W=np.column_stack([W,2*blend])
assert (W>0).sum(axis=1).max()<=4 and np.allclose(W.sum(1),1)
np.savez(P/'work/rig.npz',v=V,f=F,n=N,w=W,mat=mat,mats=mats,part=part,parts=parts,names=joint_names,
         parent=parents,pos=pos,R=R,nockz=.074,brace=.178,tie=.590)
