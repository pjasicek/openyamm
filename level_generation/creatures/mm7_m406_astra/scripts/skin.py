"""Calibrate Dook's rest frames and attach continuous sections of the new body."""
import sys
from fit import *
from contacts import hits
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
work=W
out=P/'review/s2b'
out.mkdir(exist_ok=True)
C=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
I=np.eye(3)
X,Y,Z=I
flip=np.diag([-1,1,1])
def trans(x):return np.swapaxes(x,-2,-1)
def dot(a,b):return (a*b).sum(-1)
def mv(a,b):return (a@np.asarray(b)[...,None])[...,0]
def norm(a):return np.linalg.norm(a,axis=-1)
def rotmix(a,b,f):
    return Rotation.from_rotvec(Rotation.from_matrix(b@a.T).as_rotvec()*f).as_matrix()@a
def source(name):
    return Model(Glb(P.parents[2]/f'assets_source/worlds/mm9/models/mm9_{name}.glb'))
def labels(m):return [n['name'].removeprefix('Bip01 ') for n in m.glb.json['nodes']]
def full(k):return k if k=='Sword' or k.startswith('Skirt') else 'Bip01 '+k
m=source('dookmilitia')
bones=labels(m)
bind=m.world({})
don={k:C@bind[i][:3,:3] for i,k in enumerate(bones)}
raw=V.copy().astype(float)
V=raw.copy()
sides=['L ','R ']
wrist=[base,flip@base]
elbow=[raw[a[7]].mean(0) for a in s['arms']]
socket=weapon['frame']
# Roll in the cylindrical grip until the installed R Hand is at the cuff.
blade=flip@B@axes@R(Y,np.deg2rad(31))
palm=flip@base+flip@B@origin
anchor=palm-blade@socket[:3,:3].T@socket[:3,3]
neutral=don['R Hand']@socket[:3,:3]@blade.T
def twist(k):return rotmix(I,neutral,np.clip((k-3)/7,0,1))
def change(v):return (v-elbow[1])@neutral.T+elbow[1]
hc=s['hands'][1]
V[hc]=change(np.load(W/'closed.npz')['v'][hc])
for j,row in enumerate(s['arms'][1]):
    V[row]=(raw[row]-elbow[1])@twist(j).T+elbow[1]
# Left fingers retain their own three rigid segments. Flex from each joint into the glove.
for path in paths[1:]:
    for j,a in [(1,.18),(3,.24),(5,.21)]:
        ids=sum(path[j:],[])
        c=V[path[j-1]].mean(0)
        V[ids]=(V[ids]-c)@R(B[:,0],a).T+c
keys=[]
parent=[]
axes=[]
heads=[]
index={}
def add(k,x,par=None,ax=None):
    index[k]=len(keys)
    keys.append(k)
    axes.append(don[k] if ax is None else ax)
    heads.append(np.array(x,float))
    parent.append(index[par] if par else -1)
    return index[k]
def H(k):return heads[index[k]]
add('Pelvis',[0,9,855])
chain='Pelvis Spine Spine1 Spine2 Spine3 Neck Head'.split()
for k,p,y,z in zip(chain[1:],chain,[4,3,3,6,-33,-48],[950,1055,1160,1292,1375,1412]):
    add(k,[0,y,z],p)
digits='Thumb Index Middle Ring Pinky'.split()
for j,l in enumerate(sides):
    sign=1-2*j
    groups=s['legs'][j]
    add(l+'Thigh',[109*sign,5,850],'Pelvis')
    knee=raw[groups['704']].mean(0)+[0,35,0]
    add(l+'Calf',knee,l+'Thigh')
    add(l+'Calf_h',knee,l+'Thigh')
    add(l+'Foot',raw[groups['945']].mean(0),l+'Calf')
    add(l+'Toe0',[sign*194,-55,24],l+'Foot')
    add(l+'Toe01',[sign*207,-136,13],l+'Toe0')
    add(l+'Clavicle',[sign*102,16,1308],'Neck')
    add(l+'UpperArm',[sign*185,17,1260],l+'Clavicle')
    add(l+'Forearm',elbow[j],l+'UpperArm')
    add(l+'Hand',change(anchor) if j else base,l+'Forearm')
    for i,d in enumerate(digits):
        path=s['paths'][5*j+i]
        for r in range(3):
            add(l+d+str(r+1),V[path[r*2]].mean(0),l+d+str(r) if r else l+'Hand')
    for i in [0,1,2,3,5,6,7,8,9,10]:
        add(l+'UpperArm_'+str(i),V[s['arms'][j][i]].mean(0),l+'UpperArm',I)
    for facet in ['F','B','SF','SB']:
        name='Skirt_'+facet+l[0]
        add(name,[sign*(146 if 'S' in facet else 60),-109 if 'F' in facet else 109,966],'Spine')
        add(name+'_Hem',H(name)-Z*245,name,I)
add('Sword',change(palm),'R Hand',neutral@blade)
heads=np.array(heads)
axes=np.array(axes)
parent=np.array(parent)
assert len(keys)<=110
dense=np.zeros((len(V),len(keys)))
def give(ids,k,w=1):
    dense[ids]=0
    dense[ids,index[k]]=w
def mix(ids,k,a,u):
    give(ids,k,1-u)
    dense[ids,index[a]]=u
ids=np.arange(len(V))
give(ids,'Pelvis')
for k,a in zip(chain,chain[1:]):
    lo,hi=H(k)[2],H(a)[2]
    band=np.where((V[:,2]>=lo)&(V[:,2]<hi))[0]
    mix(band,k,a,(V[band,2]-lo)/(hi-lo))
give(ids[:s['head']],'Head')
hood=np.unique(T[tags=='Coif'])
rim=np.unique(T[(T.max(1)<s['head'])&np.isin(tags,['Binding','Rivet'])&(V[T[:,0],2]<1410)])
free=np.setdiff1d(hood,T[tags=='Gusset'])
mix(free,'Neck','Head',np.clip((V[free,2]-1360)/124,0,1))
mix(np.union1d(rim,s['bound']),'Spine3','Neck',.68)
give(np.unique(T[np.isin(tags,['Buckle','Belt'])&(V[T[:,0],2]>970)&(V[T[:,0],2]<1070)&(abs(V[T[:,0],0])<155)]),'Spine')
for j,l in enumerate(sides):
    sign=1-2*j
    side=V[:,0]*sign
    # The donor parents both shoulders to Neck. Graduate the same turn through the whole yoke.
    for a in s['chest'][:6]:
        ix=[i for i in a if i is not None and side[i]>=0]
        u=np.clip((V[ix,2]-1120)/250,0,.92)
        u=np.maximum(u,.91*np.clip((side[ix]-96)/55,0,1))
        mix(ix,'Spine3',l+'Clavicle',u)
    give(s['holes'][j],l+'Clavicle')
    for i,row in enumerate(s['arms'][j]):
        give(row,l+('UpperArm_'+str(i) if i<=10 and i!=4 else ('UpperArm' if i==4 else 'Forearm')))
    give(s['hands'][j],l+'Hand')
    for d,path in zip(digits,s['paths'][5*j:]):
        for i in range(1,8):
            give(path[i],l+d+str(min(3,(i+1)//2)))
    g=s['legs'][j]
    for d,row in g.items():give(row,l+('Thigh' if int(d)<=661 else ('Calf_h' if int(d)<729 else 'Calf')))
    give(np.unique(T[(tags=='Rivet')&(V[T[:,0],2]<710)&(side[T[:,0]]>0)]),l+'Calf_h')
    for row in s['hiprows'][1:]:
        ix=[i for i in row if side[i]>0]
        mix(ix,'Pelvis',l+'Thigh',np.minimum(.94,side[ix]/100)*(.4 if row==s['hiprows'][1] else 1))
    foot=np.array(s['feet'][j])
    for i,k in enumerate(['Foot','Toe0','Toe01']):
        give(foot[np.digitize(-V[foot,1],[55,119])==i],l+k)
for sign,panel in zip(('F','B'),s['panels']):
    for i,(a,b) in enumerate(panel[1:]):
        for col,pair in enumerate(zip(a,b)):
            x=V[pair[0],0]
            l='L' if x>=0 else 'R'
            side=np.clip((abs(x)-58)/75,0,1)
            w=np.clip(.5+x/118,0,1)
            q=[index['Skirt_'+z+sign+r] for z,r in [('', 'L'),('', 'R'),('S',l)]]
            dense[list(pair)]=0
            f=[.23,.56,.93,1,1][i]
            dense[np.ix_(pair,q)]=np.array([w*(1-side),(1-w)*(1-side),side])*f
            dense[list(pair),index['Spine']]=1-f
            if i>=3:
                hem=[index[keys[k]+'_Hem'] for k in q]
                v=[.43,1][i-3]
                dense[np.ix_(pair,hem)]=dense[np.ix_(pair,q)]*v
                dense[np.ix_(pair,q)]*=1-v
idx=np.argsort(-dense,axis=1)[:,:4]
weights=np.take_along_axis(dense,idx,axis=1)
assert np.allclose(weights.sum(1),1)
if __name__=='__main__':
    print(len(keys),[k for k,w in zip(keys,dense.T) if not w.any()])
    h=hits(np.vstack((V,weapon['v']@axes[-1].T+heads[-1])),np.vstack((T,F+len(V))))
    print(len(h))
    for a,b in h[::max(1,len(h)//8)]:print(tags[a],tags[b] if b<len(T) else 'Sword',T[a],T[b] if b<len(T) else b,V[T[a]].mean(0).round())
