"""Fitted joint centres. World bases from MM9. All construction coordinates in mm, Z up."""
from donors import *
from details import surface,s,stats,posed,unit
import ctypes
I=np.eye(3)
def mv(a,b):return (a@np.asarray(b)[...,None])[...,0]
def trans(a):return a.swapaxes(-1,-2)
def dot(a,b):return np.sum(a*b,axis=-1)
def rotvec(v):
    v=np.asarray(v)
    return Rotation.from_rotvec(v.reshape(-1,3)).as_matrix().reshape(v.shape[:-1]+(3,3))
def log(a):return Rotation.from_matrix(a.reshape(-1,3,3)).as_rotvec().reshape(a.shape[:-2]+(3,))
def turn(axis,d):return rotvec(np.deg2rad(np.asarray(d))[...,None]*I[axis])
def swing(a,b):
    a,b=unit(np.asarray(a)),unit(np.asarray(b))
    c=np.cross(a,b)
    return rotvec(unit(c)*np.arctan2(np.linalg.norm(c,axis=-1),dot(a,b))[...,None])
def mix(a,b,t):return a+(b-a)*t
def blend(a,b,t):return rotvec(log(b@trans(a))*np.asarray(t)[...,None])@a
def clamp(x):return np.clip(x,0.,1.)
def ease(x):
    x=clamp(x)
    return x*x*(3-2*x)
def basis(x,y):
    z=unit(np.cross(x,y))
    return np.stack((unit(x),np.cross(z,unit(x)),z),axis=-1)
V=posed('fist')['v'][:len(surface['v'])].copy()
fist=posed('fist')
T=fist['tri'][:len(surface['tri'])]
bindNormals=fist['n'][:len(T)].copy()
from instep import fit
instep_vertices=fit(V,T,surface['tags'],bindNormals)
assert T.max()<len(V)
blade=posed('sword')
vprop=posed('fist')['v'][len(V):]
# The right glove is closed in bind as it never releases the hilt.
B=np.array(s['basis']).T*np.array([-1,1,1])[:,None]
socket=B@np.array([[0,-1.,0],[0,0,1],[1,0,0]])
anchor=vprop.mean(0)-socket@blade['v'].mean(0)
assert np.max(abs(blade['v']@socket.T+anchor-vprop))<.002
sides=[('R ',-1,'other'),('L ',1,'sleeve')]
where=dict(Pelvis=[0,5,909],Spine=[0,5,970],Spine1=[0,8,1105],Spine2=[0,12,1247],Spine3=[0,17,1355],
           Neck=[0,19,1475],Head=[0,25,1568])
for part,sign,sleeve in sides:
    for key,p in zip(('Thigh','Calf','Foot','Toe0','Clavicle','UpperArm','Forearm','Hand'),
            ([93,5,909],[148,18,500],[177,16,138],[203,-143,17],[52,17,1395],[177,15,1375],
             V[s['sleeve'][5]].mean(0),V[s['sleeve'][-1]].mean(0))):
        where[part+key]=np.array(p)*[sign,1,1]
    for j,digit in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
        rows=s['paths'][j+(5 if sign<0 else 0)]
        for n,i in enumerate([0,2,4]):where[part+digit+str(n+1)]=V[rows[i]].mean(0)
model,ns=data('nobleman')
srcX,srcB=poses('nobleman',None,None)
heads=[];axes=[];keys=[];parent=[];ids={}
def add(name,position,ancestor,axis=I):
    ids[name]=len(keys)
    keys.append('Bip01 '+name if name in ns else name)
    heads.append(position)
    axes.append(axis)
    parent.append(ids.get(ancestor,-1))
for index in model.order:
    k=ns[index]
    if k in where:add(k,where[k],ns[model.parent[index]],srcB[index])
assert len(where)==len(keys) and parent.count(-1)==1 and keys[0]=='Bip01 Pelvis'
add('Sword',anchor,'R Hand',socket)
add("Hook",[0,-137,912],"Pelvis")
add('Scabbard',[188,-23,1000],'Pelvis')
for part,sign,sleeve in sides:
    add(part+'Knee',where[part+'Calf'],part+'Calf')
    add(part+'Greave',where[part+'Calf'],part+'Calf')
    add(part+'Cuff',where[part+'Forearm'],part+'Forearm')
    add(part+'Elbow',where[part+'Forearm'],part+'UpperArm')
    add(part+'Deltoid',V[s[sleeve][1]].mean(0),part+'Clavicle')
    for i,k in enumerate([2,5,8,11]):
        add(part+'Mantle'+str(i),V[s['mantle'][-1][k if sign<0 else -k-1]],part+'Clavicle')
    for kind,depth,zs in [('Panel',-125,[918,755,558]),('Tail',124,[810])]:
        p='Pelvis'
        for i,z in enumerate(zs):
            child=part+kind+str(i)
            add(child,[90*sign,depth,z],p)
            p=child
for i,k in enumerate([0,4,9,13,17,22,26]):
    p='Spine3'
    for j,row in enumerate([2,3,5,6]):
        child=f'Cape_{i}_{j}'
        add(child,V[s['cape'][row][k]],p)
        p=child
heads,axes=np.array(heads),np.array(axes)
assert len(keys)<=110
weights=np.zeros((len(V),len(keys)))
def weight(index,*args):
    weights[index]=0.
    for name,value in args:weights[index,ids[name]]=value
def pair(index,a,b,t):weight(index,(a,1-t),(b,t))
def rigid(index,k):weight(index,(k,1.))
rigid(slice(None),'Pelvis')
end=stats['head_end']
rigid(slice(0,end),'Head')
hair=np.unique(T[np.isin(surface['tags'],['Hair','Neck'])])
# Rotate the entire jaw as a unit. Let the nape slide over the shirt stock.
low=hair[(V[hair,2]<1558)&(V[hair,1]>-22)]
pair(low,'Head','Neck',ease((1575-V[low,2])/81)*ease((V[low,1]+22)/79))
for j,row in enumerate(s['throat']):pair(row,'Spine3','Head',[1,1,.90,0][j])
for j,row in enumerate(s['chest'][:8]):
    pair([k for k in row if k is not None],'Pelvis','Spine3',[1,1,1,.92,.59,.23,.02,0][j])
for name in ['clasp','collar','back','shoulders']:
    rigid(slice(*s[name]),'Spine3')
row=np.arange(*s['collar'])
h=np.repeat([.905,.905,.905],21)
pair(row,'Spine3','Neck',h-.11*h*ease((V[row,1]-88)/24))
for j,row in enumerate(s['throat'][:3]):
    pair(row,'Head','Neck',mix(ease((V[row,1]-12)/28),1.,.48*ease((abs(V[row,0])-15)/22) if j==2 else 0))
rigid(slice(*s['sheath']),'Scabbard')
first,n=s['legs']
legIndices={}
for part,sign,sleeve in sides:
    leg=first if sign>0 else first+n-4
    rings=np.array([i for r in s['leg'] for i in r])+leg-first
    legIndices[part]=np.arange(leg+4,leg+n)
    rigid(legIndices[part],part+'Calf')
    for j,r in enumerate(s['leg'][:7]):
        row=np.array(r)+leg-first
        if j>=2:pair(row,part+'Thigh',part+'Calf',[0,.12,.27,.54,.91][j-2])
        if j==0:
            f=ease((abs(V[row,0])-15)/77)
            pair(row,'Pelvis',part+'Thigh',.38*f)
        if j==1:pair(row,'Pelvis',part+'Thigh',.72)
        if 2<=j<=6:
            rear=ease((V[row,1]-2)/47)
            f=[.11,.47,.77,.71,.36][j-2]*rear
            weights[row]*=(1-f[:,None])
            weights[row,ids[part+'Knee']]=f
    endsole=T[(surface['tags']=='Sole')&(sign*V[T[:,0],0]>0)].max()
    instep=T[(surface['tags']=='Inlay')&(sign*V[T[:,0],0]>0)].max()+1
    rigid(slice(rings[-1]+1,endsole+1),part+'Foot')
    rigid(slice(endsole+1,instep),part+'Greave')
    rigid(slice(instep,leg+n),part+'Foot')
    pair(rings[-8:],part+'Calf',part+'Foot',.56)
    rows=s[sleeve]
    for j,r in enumerate(rows[:8]):
        if j<3:pair(r,part+'Deltoid',part+'UpperArm',[0,.14,.82][j])
        elif j<5:pair(r,part+'UpperArm',part+'Elbow',[.25,.62][j-3])
        else:pair(r,part+'Elbow',part+'Cuff',[.07,.50,.84][j-5])
    rigid(slice(rows[8][0],rows[11][0]),part+'Cuff')
    rigid(slice(rows[11][0],len(V) if sign<0 else s['other'][0][0]),part+'Hand')
    for j,digit in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
        for a,r in enumerate(s['paths'][j+(5 if sign<0 else 0)][1:]):
            rigid(r,part+digit+str(min(3,1+a//2)))
start=s['panels'][0]
for j in range(1,5):
    row=np.arange(start+11*j,start+11*(j+1))
    v=np.r_[row,row+55]
    if j==1:rigid(v,'Hook')
    else:pair(v,'R Panel'+str(j-2),'L Panel'+str(j-2),clamp(.5+V[v,0]/np.ptp(V[v,0])))
for k in range(start+110,s['panels'][1]):
    t=[0,.29,1][(k-start-110)//11%3]
    f=clamp(.5+V[k,0]/190)
    weight(k,('Pelvis',1-t),('R Tail0',t*(1-f)),('L Tail0',t*f))
rigid(slice(s['buckles'][1]-20,s['buckles'][1]),'Hook')
for j,(outer,inner) in enumerate(zip(s['cape'],s['cape_inside'])):
    if j<2:continue
    for i,(k,l) in enumerate(zip(outer,inner)):
        a=np.interp(i,[0,4,9,13,17,22,26],np.arange(7))
        b=[0,0,0,1,1.5,2,3][j]
        weight([k,l],*[(f'Cape_{x}_{y}',(1-abs(x-a))*(1-abs(y-b))) for x in set([int(a),int(np.ceil(a))]) for y in set([int(b),int(np.ceil(b))])])
for k in range(*s['shoulders']):
    x,y,z=V[k]
    side='R ' if x<0 else 'L '
    a=np.logaddexp(0.,(abs(x)-99)/15)*.070
    a*=ease((abs(x)-78)/36)
    if a==0:continue
    b=np.clip((y+126)*3/260,0,2.999)
    i=int(b)
    weight(k,('Spine3',1-a),(side+'Mantle'+str(i),a*(1-b+i)),(side+'Mantle'+str(i+1),a*(b-i)))
for j,f in enumerate((.86,.42,.21,.08)):
    v=np.r_[s['mantle'][j],s['mantle_in'][j]]
    w=f-.10*f*ease((V[v,1]-88)/24)
    weights[v]*=1-w[:,None]
    weights[v,ids['Neck']]=w
assert weights.min()>=0 and (abs(weights.sum(1)-1)<1e-6).all() and (weights>0).sum(1).max()<=4
idx=weights.argsort(axis=1)[:,-4:]
wg=np.take_along_axis(weights,idx,axis=1)
def skin(x,r):
    a=np.concatenate((r,x[...,None]-r@heads[...,None]),axis=-1)
    mat=np.einsum('nk,nkij->nij',wg,a[idx])
    body=mv(mat[:,:,:3],V)+mat[:,:,3]
    b=ids['Sword']
    return np.vstack((body,blade['v']@socket.T@r[b].T+x[b]))
faces=np.ascontiguousarray(np.vstack((T,blade['tri']+len(V))),np.int32)
labels=np.r_[surface['tags'],np.full(len(blade['tri']),'Sword')].astype('<U16')
for name in ('back','clasp','shoulders','panels','collar','buckles','sheath','hanger'):
    a,b=s[name]
    labels[(faces[:,0]>=a)&(faces[:,0]<b)]=name
lib=ctypes.CDLL(str(W/'pairs.so')).pairs
lib.argtypes=[ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_int]
def pairs(v):
    a=np.ascontiguousarray(v,float)
    out=np.empty((30000,2),np.int32)
    n=lib(len(faces),a.ctypes.data,faces.ctypes.data,len(T),len(T),out.ctypes.data,len(out))
    assert n>=0
    return out[:n]
if __name__=='__main__':
    print(len(keys),keys[:22],len(pairs(skin(heads,np.broadcast_to(I,axes.shape)))))
