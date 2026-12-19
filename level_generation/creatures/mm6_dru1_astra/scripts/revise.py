"""Round 2b on the accepted drape and bind. Keep the existing vertex and triangle budgets."""
from pathlib import Path
import numpy as np,sys,json,subprocess
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import *
from fit import surface,seat,pairs
import fairing
w=P/'work'
base=w/'s2'
bpy.ops.wm.open_mainfile(filepath=str(base/'dru1_astra.blend'))
bpy.context.preferences.filepaths.save_version=0
me=bpy.data.objects['Druidess'].data
data=dict(np.load(base/'surface.npz'))
v=data['v'].astype(float)*1000
t,g=data['tri'],data['tag']
creases.update(map(tuple,data['sharp']))
s=json.loads((base/'sections.json').read_text())
wave=s['waves']
coat=np.array(s['Cloak'])
hood=np.array(s['Hood'])
rail=np.array(s['rails'])
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def part(*groups):return np.unique(t[np.isin(g,groups)])

# Use the two old crown ends for a continuous sweep grown from the hairline.
pool=np.array([group[:3] for group in wave]).flatten()
rim=np.r_[768:758:-1,0:11]
upper=np.r_[1450:1446:-1,728:733]
take=np.isin(t,pool).any(1)|np.isin(t,np.r_[rim,upper]).all(1)&np.isin(t,upper).any(1)
faces=[]
def stitch(a,b):
    i=j=0
    while i<len(a)-1 or j<len(b)-1:
        if j==len(b)-1 or (i<len(a)-1 and (i+.5)/(len(a)-1)<(j+.5)/(len(b)-1)):
            faces.append([a[i],a[i+1],b[j]])
            i+=1
        else:
            faces.append([a[i],b[j+1],b[j]])
            j+=1
v[rim,2]=1596+9.3*np.sin(np.pi*.5*np.minimum(1,abs(v[rim,0])/22))**1.5-13*np.maximum(0,(abs(v[rim,0])-22)/28)**1.5
v[upper]=np.array([[0,-106,1659],[12,-106,1659],[26,-101,1652],[44,-87,1645],[60,-68,1626]])[abs(np.arange(-4,5))]*np.c_[np.sign(np.arange(-4,5)),np.ones((9,2))]
for indices in [[738,739,740,741],[738,1455,1456,1457]]:
    sign=np.sign(v[indices[1],0])
    v[indices]=np.array([[0,-83,1659],[18,-79,1656],[34,-62,1651],[49,-32,1633]])*[sign,1,1]
v[[745,746,1460],2]=1657
prev=rim
for j,row in enumerate(np.split(pool,[19,38,55])):
    q=np.linspace(-1,1,len(row))
    u=abs(q)
    h=[.15,.36,.61,.83][j]
    lift=9.6*np.sin(np.pi*u)**.9
    x=q*(51+20*np.sin(h*np.pi))
    z=1596+60*h+lift-(5+14*h)*u**2.5
    y=-105-13*np.sin(h*np.pi)+u*u*(30+8*h)+3.8*np.exp(-(q/.105)**2)
    y+=2.45*np.cos(5*np.pi*(u-.22*h))*np.sin(np.pi*u)
    v[row]=np.c_[x,y,z]
    stitch(prev,row)
    if j:
        faces.extend([[rim[0],prev[0],row[0]],[prev[-1],rim[-1],row[-1]]])
    prev=row
stitch(np.r_[rim[0],prev,rim[-1]],upper)
for index,group in enumerate(wave):
    side=2*index-1
    row=group[3]
    a=np.arange(18)*np.pi/9-.22
    for ring,cx,cy,cz,rx,ry in [(row,73,-36,1603,4,22),(group[4],73,-35,1589,10,37)]:
        y=cy-np.cos(a)*ry
        v[ring]=np.c_[side*(cx+.257*(y-cy)+rx*np.sin(a)),y,cz-(y-cy)*.38]
    start=len(faces)
    stitch(row[:9],row[:8:-1])
    sharp(row,True)
    if not index:faces[start:]=[p[::-1] for p in faces[start:]]
print(len(faces),take.sum())
assert len(faces)==take.sum()
t[take]=faces
creases.difference_update(e for e in list(creases) if any(i in pool for i in e))

# Tuck the lower hood under the hair with a rounded return.
for j in range(7,14):
    d=np.clip((j-7)/6,0,1)**1.3
    for side in range(2):
        for k in range(4):
            ids=s['arch'][side][j] if k==0 else hood[:,j-2,14-k if side else k]
            v[ids]+=np.array([(1-2*side)*23,-9,12])*d*(1-k/4)
# Follow the same draped columns forward along the body.
body=surface(v,t[np.isin(g,['Arm','Bodice','Neck','Skin','Leather edge'])])
mapping=pairs(coat)
for outer,inner in rail:
    for a,b in zip(outer,inner):mapping[b]=[a]
for j in range(1,6):
    for k in range(21):
        a,b=coat[:,j,k]
        amt=[0,26,30,30,22,6][j]*max(0,1-min(k,20-k)/4)
        if not amt:continue
        point=v[b]-[0,amt,0]
        hit,n,_,gap=body.ray_cast((point[0],point[1],1430),(0,0,-1),140)
        if hit and abs(hit.z-point[2])<36:
            v[a]+=point-v[b]
            v[b]=point
            push=max(0,hit.z+4.4-point[2])
            v[[a,b],2]+=push
for edge in rail:
    for row in edge:
        for i in range(1,9,2):v[row[i]]=(v[row[i-1]]+v[row[i+1]])*.5
# Wet folds at the ankle taper out before reaching the rear of the boot.
for i,leg in enumerate(s['legs']):
    side=1-i*2
    for j in range(6,13):
        row=leg[j]
        p=v[row].copy()
        center=p.mean(0)
        q=p-center
        p[:,0]=center[0]+q[:,0]*[1,.99,.97,1.05,1.09,.97,.99][j-6]
        p[:,1]=center[1]+q[:,1]*[1,.98,.95,1.,1.02,.98,1][j-6]
        p[:,2]+=-np.cos(np.arange(len(row))*np.pi/6-.8)*[0,3,7,9,7,4,0][j-6]
        v[row]=p
    start=np.unique(t[g=='Cuff']).reshape(2,4,12)[i,-1,-1]+11
    for j in range(4):
        row=np.arange(start+j*10,start+j*10+10)
        a=np.arange(10)*np.pi/5
        z=[201,178,155,128][j]
        deep=[1.6,-1.7,1.65,-1.2][j]*(.5+.5*np.cos(a))
        y=22-np.cos(a)*(42+deep+2*j)
        v[row]=np.c_[side*(115+np.sin(a)*(34+deep)-.109*(y-24)),y,z+np.sin(a+.55*j)*9+np.sin(2*a+.5*j)*4]
def fair(tags,ids):
    labels=np.isin(g,tags)
    np.savez(w/'form.npz',v=v,tri=t[labels],tags=g[labels],sharp=sorted(creases),free=ids)
    subprocess.run(['python3',fairing.__file__,w/'form.npz',w/'form.npy'],check=True,timeout=100)
    v[:]=np.load(w/'form.npy')
hair=part('Hair')
free=hair[(v[hair,2]>1545)&~np.isin(hair,part('Face'))]
fair(['Hair'],free)
fair(['Hair'],free)
fair(['Leg'],np.array([leg[6:13] for leg in s['legs']]).ravel())
fair(['Hood','Hood lining'],hood[:,5:].ravel())
for group in wave:
    for row in group[11:16]:
        v[row,1]-=np.clip((abs(v[row,0])-84)*.3,0,9)
        v[row,0]-=np.sign(v[row,0])*np.clip((abs(v[row,0])-97)*.37,0,10)
        v[row,1]-=np.clip((v[row,1]+60)/38,0,1)*7
fair(['Hair'],np.array([group[9:17] for group in wave]).ravel())
for _ in range(2):
    p=[Vector(x) for x in v]
    seat(p,t[(g=='Lining')&(v[t,2].min(1)>1200)],body,3.8,mapping,12)
    v[:]=np.array(p)
    fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:9].ravel()])
p=[Vector(x) for x in v]
seat(p,t[(g=='Lining')&(v[t,2].min(1)>1200)],body,1.9,mapping,14)
v[:]=np.array(p)
for outer,inner in rail:
    for j in range(5):
        h,n,_,gap=body.find_nearest(p[inner[j]])
        shift=(h+2.6*n-p[inner[j]])*.85
        p[inner[j]]+=shift
        p[outer[j]]+=shift
v[:]=np.array(p)
fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:9].ravel()])
for j in [1,2]:
    v[coat[:,j],2]+=np.interp(np.arange(21),[0,4,6,14,16,20],[3.3,4,0,0,4,3.3])
for edge in rail:
    v[edge[:,1:4],2]+=[3.3,0,1.65]
fair(['Cloak','Lining'],np.r_[coat[:,1:5].ravel(),rail[:,:,:8].ravel()])
for sign,(outer,inner) in zip([-1,1],rail):
    target=np.array([[79,-14,1383],[98,-16,1380],[117,-15,1378],[135,-9,1378],[151,1,1379],
                     [164,15,1378],[174,34,1371],[179,51,1357],[181,65,1336],[183,72,1297]])*[sign,1,1]
    move=target-v[outer[:10]]
    v[inner[:10]]+=move
    v[outer[:10]]=target
fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:10].ravel()])
p=[Vector(x) for x in v]
seat(p,t[(g=='Lining')&(v[t,2].min(1)>1200)],body,1.8,mapping,14)
v[:]=np.array(p)
fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:10].ravel()])
for col in (1,2,19,18):
    v[coat[:,4:6,col]]+=[0,5,3]
fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:10].ravel()])
for outer,inner in rail:
    for _ in range(10):
        for i in range(1,10):
            a,b,c=v[outer[i-1:i+2]]
            d=unit(c-b)-unit(b-a)
            if np.linalg.norm(d)>.403:
                v[outer[i]]+=.8*(np.linalg.norm(b-a)*np.linalg.norm(c-b)/np.linalg.norm(c-a))*(d-.403*unit(d))
fair(['Cloak','Lining'],np.r_[coat[:,1:6].ravel(),rail[:,:,:10].ravel()])
for _ in range(8):
    for outer,inner in rail:
        for i in range(1,10):
            a,b,c=v[outer[i-1:i+2]]
            d=unit(c-b)-unit(b-a)
            if np.linalg.norm(d)>.416:
                v[outer[i]]+=.9*(np.linalg.norm(b-a)*np.linalg.norm(c-b)/np.linalg.norm(c-a))*(d-.416*unit(d))
# Keep the edge midpoints on the outside of the adjacent long triangles.
v[rail[0,0,9]]+=[-2.7,-.9,0]
v[rail[0,0,8]]+=[-1.6,-1.7,0]
v[rail[0,0,7]]+=[.9,.35,0]
fair(['Cloak'],np.r_[coat[0,1:6].ravel(),rail[:,0,:10].ravel()])
i=rail[0,0,5]
a,b,c=v[rail[0,0,4:7]]
v[i]+=.45*(unit(c-b)-unit(b-a))
fair(['Hair','Face','Skin'],free)
for side in s['arch']:
    centers=np.array(side)[:,1]
    length=np.linalg.norm(np.diff(v[centers][:,[0,2]],axis=0),axis=1)
    angle=np.deg2rad([7,21,35,49,60,65,68,76,89,103,117,131,144])
    shift=np.cumsum(np.c_[np.sign(v[centers[1],0])*np.cos(angle),-np.sin(angle)]*length[:,None],axis=0)
    for ids,q in zip(side[1:],shift):
        change=q+v[centers[0],[0,2]]-v[ids[1],[0,2]]
        v[ids]+=np.array([change[0],0,change[1]])
fair(['Hood','Hood lining'],hood[:,5:].ravel())
V[:]=[Vector(x) for x in v]
parts.extend(g.tolist())
me.clear_geometry()
me.from_pydata(v/1000,[],t)
me.update()
for f,tag in zip(me.polygons,parts):
    f.use_smooth=True
    f.material_index=me.materials.find(tag)
for e in me.edges:e.use_edge_sharp=e.key in creases
me.update()
polish(me)
from check import topology
stats=json.loads((base/'mesh.json').read_text())
sections.update(s)
stats.update(topology(me))
similar=g.copy()
similar[np.isin(g,['Skin','Neck','Face','Brow','Arm','Hand','Nail','Leg'])]='Skin'
smooth=np.isin(similar,['Skin','Hair','Cloak','Hood','Hood lining','Lining','Bodice','Panel','Panel back'])
stats['dihedral']=fairing.angles(v,t[smooth],fairing.pairs(v,t[smooth],similar[smooth],creases))
me['angles']=json.dumps(stats['dihedral'])
print('angles',{k:d['maximum_deg'] for k,d in stats['dihedral'].items() if k in ['Hair','Skin','Hood','Lining','Cloak']})
(w/'mesh.json').write_text(json.dumps(stats,indent=2))
data.update(tri=t,tag=g,v=v/1000,sharp=sorted(creases),e=[e.key for e in me.edges],normals=np.array([c.vector[:] for c in me.corner_normals]).reshape(-1,3,3))
np.savez(w/'surface.npz',**data)
bpy.ops.wm.save_as_mainfile(filepath=str(w/'dru1_astra.blend'))
