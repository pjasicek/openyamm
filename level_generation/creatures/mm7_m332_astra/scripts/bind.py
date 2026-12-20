"""MM9 peasantm1 joint frames and four-influence skin, in Blender millimetres."""
from takes import *
src=np.load(work/'surface.npz')
V,T,tags=src['v'].astype(float),src['tri'],src['tags']
sections=json.loads((work/'sections.json').read_text())
paths=np.array(json.loads((work/'rings.json').read_text()),dtype=object)
armspec=sections['arms']
first=armspec[0][0]
def parts(*labels):return set(np.unique(T[np.isin(tags,labels)]))
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
def dot(a,b):return (a*b).sum(-1)
def trans(a):return np.swapaxes(a,-1,-2)
def mv(a,b):return (a@np.asarray(b)[...,None])[...,0]
def mix(a,b,t):return a+(b-a)*t
def sat(x):return np.clip(x,0,1)
def ease(x):
    w=sat(x)
    return w*w*(3-2*w)
def rot(v):
    v=np.asarray(v)
    return Rotation.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(v.shape+(3,))
def log(R):
    return Rotation.from_matrix(R.reshape(-1,3,3)).as_rotvec().reshape(R.shape[:-1])
def blend(A,B,t):return rot(log(B@trans(A))*np.asarray(t)[...,None])@A
def swing(a,b):
    a,b=unit(np.asarray(a)),unit(np.asarray(b))
    axis=np.cross(a,b)
    return rot(unit(axis)*np.arctan2(np.linalg.norm(axis,axis=-1),dot(a,b))[...,None])
def full(k):
    return {'Scene Root':'Scene Root','Spine1':'B_Spine','Neck':'B_Neck','Head':'B_Head'}.get(k,'Bip01 '+k)

o=model('peasantm1')
nodes=[label(n.get('name','')) for n in o.glb.json['nodes']]
rest=o.world({})
keys=[]
parent=[]
basis=[]
H={}
def bone(k,p,h):
    parent.append(keys.index(p) if p else -1)
    keys.append(k)
    H[k]=np.array(h,float)
    basis.append(Rotation.from_matrix(C@rest[nodes.index(k),:3,:3]).as_matrix() if k in nodes else I)
bone('Scene Root',None,[0,8,897])
for k,p,h in zip(spine,['Scene Root',*spine],[(0,0,956),(0,0,1094),(0,0,1232),(0,0,1374),
                                               (0,-20,1509),(0,-20,1532)]):
    bone(k,p,h)
# The torso owns the fall of the tail. Only the knot and the upper roots inherit the full additive look.
for j,row in enumerate(sections['tail'][4:]):
    bone('Fall'+str(j),'Spine3' if not j else 'Fall'+str(j-1),V[row].mean(0))
bone('Placket','Spine',[0,-124,1070])
bone('PlacketTop','Spine3',[0,-149,1386])
for n,side in enumerate(sides):
    s=1-2*n
    begin,end,sleeves=armspec[n]
    for name,p,x,y,z in [('Thigh','Spine',97,5,893),('Calf',side+'Thigh',147,-4,524),
                         ('Foot',side+'Calf',202,39,112),('Toe0',side+'Foot',226,-84,23),
                         ('Clavicle','Spine3',64,7,1438),('UpperArm',side+'Clavicle',177,12+4*n,1374),
                         ('Forearm',side+'UpperArm',307,22+17*n,1157),('Hand',side+'Forearm',412,-37+32*n,956)]:
        bone(side+name,p,[s*x,y,z])
    for d,digit in enumerate(digits):
        chain=paths[5*n+d]
        anchor=V[np.array(chain,int)].mean(1)
        p=side+'Hand'
        for j,r in enumerate([0,3,6] if d==0 else [0,3,5]):
            k=side+digit+str(j+1)
            bone(k,p,anchor[r])
            p=k
    for i in range(5):
        bone(side+'Cap'+str(i),side+'UpperArm',V[sleeves[i]].mean(0))
    bone(side+'Bicep',side+'UpperArm',H[side+'UpperArm'])
    bone(side+'Axilla',side+'Clavicle',H[side+'UpperArm'])
    for j in range(3):
        bone(side+'Elbow'+str(j),side+'Forearm',H[side+'Forearm'])
    bone(side+'Rim',side+'Clavicle',H[side+'UpperArm'])
    for j in range(2):
        bone(side+'Twist'+str(j),side+'Forearm',mix(H[side+'Forearm'],H[side+'Hand'],.4+.4*j))
    for j in range(3):
        bone(side+'Knee'+str(j),side+'Calf',H[side+'Calf'])
assert len(keys)<=110
axes=np.array(basis)
heads=np.array(list(H.values()))
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1.):W[i,keys.index(k)]+=w
def between(i,a,b,w):
    put(i,a,1-w)
    put(i,b,w)
def chain(i,ks,t):
    j=min(len(ks)-2,max(0,int(t)))
    between(i,ks[j],ks[j+1],sat(t-j))
rigid=parts('Face','Brow','Eye','Pupil','Iris','Limbus','Lash','Lip','Ear','Hair','Tie')
tail=parts('Tail','End')-rigid
feet=parts('Sole','Shoe')
pants=parts('Trousers')
neck=parts('Neck')
# The frog and all 15 rings of the dagger are extruded consecutively.
dagger=np.arange(min(parts('Grip'))-24,min(parts('Grip'))+96)
assert parts('Grip','Sheath')<=set(dagger)
for i,(x,y,z) in enumerate(V[:first]):
    side=sides[int(x<0)]
    if i in rigid:put(i,'Head')
    elif i in tail:
        j=next(j for j,row in enumerate(sections['tail'][4:]) if i in row)
        between(i,'Head','Fall'+str(j),[.13,.37,.73,1,1,1,1,1,1,1][j])
    elif i in neck or i<sections['head']:
        t=1.
        for j,row in enumerate(sections['neck']):
            if i in row:t=mix([.91,.73,.55,.365][j],[.99,.936,.852,.728][j],ease((y+77)/111))
        # Ease the oblique left throat seam into the jaw before turning the wider lower rings.
        t+={2429:.029,2430:.032,2431:.019,2461:.045,2462:.055,2463:.021,
            2495:.016,2496:.024,2497:.01,2527:.023,2528:.04,2529:.025}.get(i,0)
        chain(i,['Spine3','Neck','Head'],2*t)
    elif z>1390 and abs(x)<122:
        t=.4*ease((z-1388)/89)*ease((132-abs(x))/54)
        if z>1445 and y>-80:
            t=max(t,np.interp(abs(x),[53,74,96,123],[.46,.425,.345,.09])*ease((z-1405)/64))
        # Carry the throat's yaw into the low corner of the V and its outside edge.
        t=max(t,{2856:.21,2857:.24,2858:.235,2880:.195,2881:.202,2882:.22}.get(i,0))
        chain(i,['Spine3','Neck','Head'],2*t)
    elif i in dagger:put(i,'Spine')
    elif i in feet or z<166:put(i,side+'Foot')
    elif i in pants and z>=645:
        w=sat((979-z)/275)*mix(.42,1,ease((abs(x)-19)/117))
        w=mix(1.,w,ease((z-645)/138))
        blend_l=ease(.5+x/99)
        put(i,'Spine',1-w)
        put(i,'L Thigh',w*blend_l)
        put(i,'R Thigh',w*(1-blend_l))
    elif i in pants:
        chain(i,[side+k for k in ['Foot','Calf','Knee2','Knee1','Knee0','Thigh']],
              np.interp(z,[160,292,450,524,595,655],[0,1,2,3,4,5]))
    elif z>=970:
        if y<-86 and abs(x)<82 and 1067<z<1395:
            between(i,'Placket','PlacketTop',sat((z-1070)/316))
        else:
            between(i,'Spine','Spine3',sat((z-1070)/np.interp(y,[-115,-70,0],[303,203,162])))
    else:raise ValueError((i,V[i]))
for n,side in enumerate(sides):
    begin,end,rows=armspec[n]
    hole=sections['armholes'][n]
    for j,i in enumerate(hole):
        W[i]=0
        between(i,side+'Rim',side+'Axilla',.67*ease((1410-V[i,2])/132))
    # Blend by distance along the folded inner skin, where consecutive rings can be 2 mm apart.
    for col in range(16):
        shaft=np.array([row[col] for row in rows[:6]])
        path=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V[shaft],axis=0),axis=1))]
        inner=ease((.45-np.cos(col*np.pi/8))/.95)
        for j,k in enumerate(shaft[:5]):
            if j<2:
                between(k,side+'Cap'+str(j),side+'Axilla',inner)
            else:
                u=(path[j]-path[1])/(path[-1]-path[1])
                # Share more motion over the long inner segments before the short fold.
                if col in (8,9) and j>=3:u+=.033 if j==3 else .018
                if col==5:u+=(.016,.018,.032)[j-2]
                put(k,side+'Cap'+str(j),1-inner)
                put(k,side+'Axilla',inner*(1-u))
                put(k,side+'Bicep',inner*u)
    # Keep the metal band rigid. Assign whole cross-sections, including the raised bracer studs.
    put(slice(rows[5][0],rows[-13][0]),side+'Bicep')
    between(rows[-13],side+'UpperArm',side+'Bicep',.53)
    for j in range(3):put(rows[-12+j],side+'Elbow'+str(j))
    between(rows[-9],side+'Twist0',side+'Twist1',.83)
    put(slice(rows[-8][0],rows[-2][0]),side+'Twist1')
    put(slice(rows[-2][0],end),side+'Hand')
    for d,digit in enumerate(digits):
        for j,row in enumerate(paths[5*n+d]):
            # The webs are shared. They remain on the metacarpal.
            if j==0 and d:continue
            u=([.16,.65,.95,1.5,2,2.1,2.5,3,3,3] if d==0 else [0,.82,1,1.5,1.95,2.45,2.88,3,3])[j]
            W[row]=0
            chain(row,[side+'Hand']+[side+digit+str(k) for k in (1,2,3)],u)
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
def skin(X,R,ids=None):
    ii=idx if ids is None else idx[ids]
    v=V if ids is None else V[ids]
    w=weights if ids is None else weights[ids]
    return np.einsum('ij,ijk->ik',w,mv(R[ii],v[:,None]-heads[ii])+X[ii])
if __name__=='__main__':
    print(len(keys),len(V))
    assert np.max(abs(skin(heads,np.tile(I,(len(keys),1,1)))-V))<1e-5
