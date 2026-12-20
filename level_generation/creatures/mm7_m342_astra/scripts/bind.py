"""MM9 peasantf1 joint frames and four-influence skin, in Blender millimetres."""
from takes import *
src=np.load(work/'surface.npz')
V,T,tags=src['v'].astype(float),src['tri'],src['tags']
sections=json.loads((work/'sections.json').read_text())
paths=json.loads((work/'rings.json').read_text())
first=sections['arms']
size=(len(V)-first)//2
sleeves=sections['sleeve']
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
    return k if k.startswith(('Scene','x','XCOM','Dagger')) else 'FHP '+k
o=model('peasantf1')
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
bone('Scene Root',None,[0,0,930])
for k,p,z in zip(spine,['Scene Root',*spine],[930,1100,1230,1310,1420,1490]):
    bone(k,p,[0,0,z])
bone('XhalfHead','Neck',H['Head'])
hairchains=[['Ponytail1','Ponytail11','Ponytail12'],['xpony','xpony1','xpony2'],['xpony_a','xpony_a1','xpony_a2']]
for chain,s in zip(hairchains,[0,1,-1]):
    # Each lock has a neck guide at the nape and two joints suspended from the torso.
    p='Neck'
    for k,z in zip(chain,[1470,1350,1200]):
        bone(k,p,[92*s,120,z])
        p='Spine2' if k==chain[0] else k
bone('Dagger','Pelvis',[159,-57,1034])
for n,side in enumerate(sides):
    s=1-2*n
    for name,p,x,y,z in [('Thigh','Pelvis',74,6,846),('Calf',side+'Thigh',104,-6,495),
                         ('Foot',side+'Calf',132,9,92),('Toe0',side+'Foot',151,-114,21),
                         ('Clavicle','Spine3',64,7,1365),('UpperArm',side+'Clavicle',163,10,1334),
                         ('Forearm',side+'UpperArm',259,9,1111),('Hand',side+'Forearm',349,1,956)]:
        bone(side+name,p,[s*x,y,z])
    for d,digit in enumerate(digits):
        chain=paths[5*n+d]
        p=side+'Hand'
        for j,r in enumerate([0,2,3]):
            k=side+digit+str(j+1)
            bone(k,p,V[chain[r]].mean(0))
            p=k
    for k,b,p in [('XhalfUpperArm','UpperArm','Clavicle'),('XhalfForearm','Forearm','UpperArm'),
                  ('Twist','Forearm','Forearm'),('UpperArmCap','UpperArm','Clavicle'),
                  ('UpperArmBand','UpperArm','UpperArm'),('UpperArmPuff','Forearm','UpperArm')]:
        bone(side+k,side+p,H[side+b])
bone('XCOM_skirt','Pelvis',[0,0,1045])
panels=[]
for j,(name,start) in enumerate([('xfr',0),('xfr_rt',0),('xrt',0),('xbk_rt',0),('xbk',1),
                                 ('xbk_rt_a',0),('xrt_a',0),('xfr_rt_a',0)]):
    zs=[1040,985,860,510,90]
    if j in (1,7): zs=zs[-3:]
    if j==4:zs=zs[1:]
    p='XCOM_skirt'
    chain=[]
    a=j*np.pi/4
    for i,z in enumerate(zs,start):
        k=name+(str(i) if i else '')
        radius=np.interp(z,[130,860,1040],[295,166,123])
        bone(k,p,[radius*np.sin(a),-radius*np.cos(a),z])
        p=k
        chain.append(k)
    panels.append(chain)
# Take in the skirt at the sides when it stretches along the stride.
# Use the unweighted upper guides for the centre and two helpers on the knee ring.
pleats={}
for j,side in zip((2,6),sides):
    h,g,hip,knee,hem=panels[j]
    inner=side+'Lining'
    middle=side+'Gather'
    for k in [inner,middle]:bone(k,knee,H[knee])
    pleats[hip]=[h,hip]
    pleats[knee]=[g,inner,middle,knee]
lining=parts('Lining','Stocking')
heads=np.array(list(H.values()))
axes=np.array(basis)
assert len(keys)<=116
W=np.zeros((len(V),len(keys)))
def put(i,k,w=1.):W[i,keys.index(k)]+=w
def split(i,k,l,t):
    put(i,k,1-t)
    put(i,l,t)
face=parts('Face','Brow','Eye','Iris','Pupil','Lip','Lash','Hoop','Ear')
hair=parts('Hair')-face
knife=set(range(*sections['dagger']))
skirt=parts('Skirt','Lining','Return','Petticoat','Ruffle')-parts('Belt','Brass')
legs=set(range(*sections['legs']))
parts_bridge=parts("Stocking")-legs
feet=parts('Shoe','Sole')
for i,(x,y,z) in enumerate(V[:first]):
    if i in knife:put(i,'Dagger')
    elif i in face:put(i,'Head')
    elif i in hair:
        # The side locks stay with the ear and jaw. Only the rear
        # curtain below the chin blends onto the upper spine.
        f=np.interp(z,[1200,1302,1359,1463],[3,2,1,0])
        j=min(int(f),2)
        u=sat(abs(x)/100)
        for side,w in [(0,1-u),(1 if x>0 else 2,u)]:
            ch=['Head']+hairchains[side]
            put(i,ch[j],w*(1-f+j))
            put(i,ch[j+1],w*(f-j))
    elif i in legs and z<790:
        s='L ' if x>0 else 'R '
        if z>680:split(i,'Pelvis',s+'Thigh',sat((808-z)/172))
        elif z>300:split(i,s+'Thigh',s+'Calf',sat((603-z)/214))
        elif z>118:split(i,s+'Calf',s+'Foot',sat((226-z)/88))
        else:split(i,s+'Foot',s+'Toe0',sat((-y-85)/56))
    elif i in skirt or i in legs or i in parts_bridge:
        # Piecewise linear section weights preserve both sides of the thin, turned hem.
        f=np.interp(z,[90,510,860,1035],[3,2,1,0])
        b=min(2,int(f))
        # Blend front and back displacement in proportion to actual depth. A lining
        # point and a point on the matching fold see a continuous displacement field.
        side=1 if x>=0 else 7
        edge=2 if x>=0 else 6
        if abs(x)<15:side=0
        if y>=0:side=(4-side)%8
        for a,w in [(side,abs(y)/335),(edge,1-abs(y)/335)]:
            ch=['XCOM_skirt']+panels[a][-3:]
            for j,weight in enumerate([1-f+b,f-b],b):
                k=ch[j]
                if k in pleats:
                    group=pleats[k]
                    if len(group)==2:slot=int(abs(x)>74)
                    else:
                        gain=np.interp(z,[300,520,665,830],[0,.67,1.3,1.1])
                        slot=round(3*sat(abs(x)*gain/(610 if i in lining else 260)))
                    k=group[slot]
                put(i,k,w*weight)
    elif z>=1390:
        if z>=1436:split(i,'Neck','Head',sat((z-1436)/26))
        else:split(i,'Spine3','Neck',sat((z-1390)/46))
    elif z>1300:split(i,'Spine1','Spine3',sat((z-1300)/75))
    elif z>1080:split(i,'Pelvis','Spine1',sat((z-1080)/220))
    else:put(i,'Pelvis')
for n,s in enumerate(sides):
    off=size*n
    rim=sections['armhole'][n]
    W[rim]*=.65
    put(rim,s+'Clavicle',.35)
    for row,k in zip(sleeves,['UpperArmCap','UpperArmCap','XhalfUpperArm','UpperArmBand','UpperArmBand',
         'UpperArmBand','UpperArm','UpperArm','UpperArmPuff','XhalfForearm','Twist','Twist',
         'Forearm','Twist','Twist','Twist','Twist','Hand']):
        put(np.array(row)+off,s+k)
    put(np.arange(sections['palm']+off,first+off+size),s+'Hand')
    for d,chain in enumerate(paths[n*5:n*5+5]):
        for j,row in enumerate(chain):
            if not j and d:continue
            W[row]=0
            put(row,s+digits[d]+str([1,1,2,3,3,3][j]))
# Diffuse the shoulder rotation over the deltoid. Short edges across the
# underside receive more weight than the long edges over the sleeve cap.
edge=np.unique(np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1),axis=0)
a,b=np.vstack((edge,edge[:,::-1])).T
for off in (0,size):
    rows=np.array(sum(sleeves[:9],[]))+off
    select=np.isin(a,rows)
    i,j=a[select],b[select]
    coeff=np.linalg.norm(V[i]-V[j],axis=1)**-1.6
    from scipy.sparse import csr_matrix
    op=csr_matrix((coeff,(i,j)),shape=(len(V),len(V)))[rows]
    for _ in range(13):
        W[rows]=.46*W[rows]+.54*(op@W)/np.array(op.sum(1))
    for k in rows:
        W[k,np.argsort(-W[k])[4:]]=0
        W[k]/=W[k].sum()
assert np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
idx=np.argsort(-W,axis=1)[:,:4]
weights=np.take_along_axis(W,idx,axis=1)
s6=sys.argv[1:]==['s6']
if s6:
    # Select the reduced edges only after fitting on the frozen topology. Never diffuse weights again.
    reduced=np.load(work/'s6/surface.npz')
    T,tags=reduced['tri'],reduced['tags']
    assert np.allclose(W[np.unique(T)],np.load(work/'bound.npz')['W'][np.unique(T)],atol=1e-6)
    edge=np.unique(np.sort(np.stack((T,np.roll(T,1,1)),axis=2).reshape(-1,2),axis=1),axis=0)
    feet=parts('Shoe','Sole')
    hair=parts('Hair')-face
def skin(X,R,ids=None):
    ii=idx if ids is None else idx[ids]
    v=V if ids is None else V[ids]
    w=weights if ids is None else weights[ids]
    return np.einsum('ij,ijk->ik',w,mv(R[ii],v[:,None]-heads[ii])+X[ii])
if __name__=='__main__':
    print(len(keys),len(V))
    assert np.max(abs(skin(heads,np.tile(I,(len(keys),1,1)))-V))<1e-5
