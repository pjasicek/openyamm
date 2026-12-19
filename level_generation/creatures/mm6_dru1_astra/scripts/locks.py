"""Finish the existing sweep and split each terminal ring into three closed tapered locks."""
from review import w,unit,normals
from scipy.ndimage import gaussian_filter1d
import json,numpy as np
base=w/'s3_body'
data=dict(np.load(base/'surface.npz'))
motion=dict(np.load(base/'motion.npz'))
s=json.loads((w/'sections.json').read_text())
v,t,g,n=data['v']*1000,data['tri'],data['tag'],data['normals']
weights=motion['weights']
grid=np.load(w/'loft.npz')['grids']
# The part climbs the inside of the peak, disappearing behind the lip of the hood.
for k in np.unique(grid[:,:5,7:]):
    x,y,z=v[k]
    lining=np.interp(y,[-105,-100,-89,-72,-53,-35],[1664,1662,1665,1670,1675,1678])-.286*abs(x)
    f=np.clip((y+114)/20,0,1)*np.clip((43-abs(x))/20,0,1)
    v[k,2]+=f*max(lining-2.8-z,0)
v[43,2]=1668
extra=[]
tips=[]
new_weights=[]
patches=[]
cap=np.zeros(len(t),bool)
for hand,side in enumerate([-1,1]):
    ring=np.roll(np.array(s['waves'][hand][9:]),1,axis=1)
    root=ring[-1]
    cap|=np.isin(t,root).all(1)
    # Gradually turn the same six ridges down the lock. Preserve the chest-side clearance.
    for i,ids in enumerate(ring[1:],1):
        a=v[ids].copy()
        phase=4*np.pi*i/11+(.32 if side>0 else -.54)
        center=np.array([76+6.6*np.sin(phase), -4.5-6*np.cos(phase)])
        blend=min(i/3,1)
        a[:,0]+=blend*(side*center[0]-a[:,0].mean())
        a[:,1]+=blend*center[1]-14*np.exp(-((i-7)/2.2)**2)
        a[:,2]+=np.interp(i,[0,3,7,9,10,11],[0,0,13,28,40,44 if side==1 else 40])
        if i>=8:
            a[:,1]+=np.interp(i,[8,9,10,11],[3,-2,-4,-1])
        if i>=9:
            # Regular cross-section at the division, with a valley between neighbouring tufts.
            phi=np.arange(18)*np.pi/9
            rad=34-(i-9)*2.5
            q=np.stack([side*(center[0]-rad*np.cos(phi)),a[:,1].mean()-17*np.sin(phi)-12*np.cos(phi),
                        np.full(18,a[:,2].mean()+3)],1)
            a+=((i-8)/3)*(q-a)
        if i>=2:
            slope=unit(np.cross(np.roll(a,-1,axis=0)-np.roll(a,1,axis=0),[0,0,1]))*side
            a[1:12:2]+=slope[1:12:2]*min(4.2,i*1.35)
        if i>=3:
            front=np.array([-80,-92,-117,-132,-148,-160,-163,-169,-171,-171,-168])[i-1]
            back=np.array([0,0,-52,-65,-81,-95,-104,-117,-128,-136,-143])[i-1]
            f=(a[:,1]-a[:,1].min())/np.ptp(a[:,1])
            a[:,1]=front+f*(back-front)
        v[ids]=a
    lengths=[30,45,29] if side==1 else [39,28,36]
    for j,arc in enumerate([[0,1,2,3,15,16,17],[3,4,5,6,12,13,14,15],[6,7,8,9,10,11,12]]):
        start=root[arc]
        c=v[start].mean(0)
        drift=np.array([side*[-9,1,11][j],[-1,-1,1][j],-lengths[j]])
        rows=[start.tolist()]
        wt=weights[start].mean(0)
        wt[np.argsort(-wt)[4:]]=0
        wt/=wt.sum()
        def add(p):
            k=len(v)+len(extra)
            extra.append(p)
            new_weights.append(wt)
            return k
        def tri(a,b,c):
            patches.append([a,b,c] if side==1 else [c,b,a])
        for frac,r in [(.22,.86),(.51,.56),(.83,.27)]:
            p=c+drift*frac+[side*4*np.sin(np.pi*frac)*(1 if j!=1 else -1),-4*np.sin(np.pi*frac),0]
            line=[add(p+(v[k]-c)*r) for k in start]
            for a,b,y,z in zip(rows[-1],np.roll(rows[-1],-1),line,np.roll(line,-1)):
                tri(a,y,z)
                tri(a,z,b)
            rows.append(line)
        point=add(c+drift)
        for a,b in zip(rows[-1],np.roll(rows[-1],-1)):tri(a,point,b)
        tips.append(dict(rows=rows,tip=point))
assert cap.sum()==32
t[cap]=patches[:32]
t=np.vstack([t,patches[32:]])
v=np.vstack([v,extra])/1000
added=len(t)-len(g)
assert added<=300
pairs=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
assert len(np.unique(pairs,axis=0))==len(pairs)
edges,cnt=np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
assert np.all(cnt==2)
g=np.r_[g,np.full(added,'Hair')]
n=np.concatenate([n,np.zeros((added,3,3))])
hair=g=='Hair'
vn=np.zeros_like(v)
vn[t[hair]]=normals(v,t,g)[hair]
for ix in grid:
    new=vn[ix]
    old=np.zeros_like(v)
    old[t[:12000][hair[:12000]]]=n[:12000][hair[:12000]]
    upper=unit(gaussian_filter1d(new,1.96,axis=0,mode='nearest'))
    f=np.clip((6-np.arange(16))/3,0,1)[:,None]*np.clip((np.arange(13)-6)/3,0,1)[None,:]
    upper[0,:,0]=0
    vn[ix]=unit(old[ix]+.68*f[:,:,None]*(upper-old[ix]))
for hand in range(2):
    ix=np.roll(np.array(s['waves'][hand][9:]),1,axis=1)
    grad=unit(np.gradient(v[ix],axis=1))
    result=unit(gaussian_filter1d(vn[ix],.66,axis=0))
    result[:,1:12]+=.21*grad[:,1:12]*np.cos(np.arange(1,12)*np.pi)[None,:,None]
    vn[ix[1:]]=unit(result[1:])
n[hair]=vn[t[hair]]
data.update(v=v,tri=t,tag=g,e=edges,normals=n,tone=np.r_[data['tone'],np.full(added,.076)])
motion['weights']=np.vstack([weights,new_weights])
# Compress the underside against the chest between the existing spine and hair bones.
# The landed pose leaves only a few mm between the leather and the ground.
weights=motion['weights']
x,r=motion['DeadX'][0],motion['DeadR'][0]
for hand,l in enumerate(['R','L']):
    ring=np.roll(np.array(s['waves'][hand][9:]),1,axis=1)
    ends=np.arange(6040+69*hand,6040+69*(hand+1))
    ids=np.r_[ring[3:].ravel(),ends]
    hairbone=motion['names'].tolist().index(f'B_{l}_Hair2')
    def ground(k):return (x[k,2]+(v[ids]-motion['H'][k])@r[k,2])*1000
    z=v[ids,2]*1000
    # Lower the back of the sheet as the space between ground and torso closes.
    y=v[ids,1]*1000
    ymax=np.interp(z,[1220,1260,1280,1300,1320,1340,1360,1380,1410],[-137,-134,-131,-124,-110,-101,-91,-80,-54])
    factor=np.clip((1410-z)/42,0,1)
    
    a,b=ground(3),ground(hairbone)
    desired=np.interp(z,[1220,1260,1280,1300,1320,1340,1360,1380,1410],[2,3,7,11,18,23,30,39,62])
    depth=np.clip((y-ymax+38)/38,0,1)
    beta=np.clip((1+depth*desired-a)/(b-a),0,1)
    lower=np.zeros_like(weights[ids])
    lower[:,3]=1-beta
    lower[:,hairbone]=beta
    weights[ids]+=factor[:,None]*(lower-weights[ids])
    small=np.argsort(weights[ids],axis=1)[:,:-4]
    weights[ids[:,None],small]=0
    weights[ids]/=weights[ids].sum(1)[:,None]
data['v']=v
assert np.allclose(motion['weights'].sum(1),1)
np.savez(w/'motion.npz',**motion)
np.savez(w/'surface.npz',**data)
(w/'tips.json').write_text(json.dumps(tips))
print(len(t),len(v),added)
