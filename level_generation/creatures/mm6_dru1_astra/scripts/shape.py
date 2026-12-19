"""Apply the continuous hair sweep and roll the existing shoulder columns. Preserve the approved bind."""
from review import w,unit,normals
from scipy.ndimage import gaussian_filter1d
import json,numpy as np
base=w/'s3a'
d=dict(np.load(base/'surface.npz'))
m=dict(np.load(base/'motion.npz'))
s=json.loads((base/'sections.json').read_text())
loft=np.load(w/'loft.npz')
v,t,grid=loft['v'],loft['tri'],loft['grids']
g=d['tag']
# Front welt is rolled down and slightly under. Ease into the existing back.
rails=np.array(s['rails'])
for (a,b),side in zip(rails,[-1,1]):
    v[a[:4]]=np.array([[79,-16,1378],[98,-18,1374.5],[118,-16.5,1373.5],[139,-10,1372.8]])*[side,1,1]
    v[b[:4]]=np.array([[79,-14.5,1375],[98,-14.5,1372.9],[118,-13,1369.4],[140,-7.3,1369.7]])*[side,1,1]
    v[b[2]-side,2]+=1.25
    if side==-1:
        v[b[3],0]=-143
        v[b[3],2]=1370.7
        v[a[3],0]=-140
        v[a[5]]=[-164,18.3,1376.5]
        v[b[5]]=[-164.7,15.2,1374.6]
        v[b[4],2]-=1.0
    v[a[4],2]-=2.2
    v[a[4],1]-=1.6
W=m['weights']
W[loft['free']]=0
W[loft['free'],m['names'].tolist().index('B_Head')]=1
# Compact only the four abandoned ids. Face order is the key for all region and atlas data.
keep=np.arange(len(v)-4)
spare=loft['spare']
keep[spare]=np.arange(len(v)-4,len(v))
remap=np.arange(len(v))
remap[keep]=np.arange(len(keep))
V,T=v[keep]/1000,remap[t]
assert np.array_equal(np.unique(T),np.arange(len(V)))
m['weights']=W[keep]
new=normals(V,T,g)
sel=np.isin(T,rails).any(1)|(g=='Hair')
n=d['normals']
n[sel]=new[sel]
# Treat the narrow welt and the folded face as a continuous roll in shading.
roll=np.isin(T,rails[:,:,:6])
coat=normals(V,T,np.where(np.isin(g,['Cloak','Rim','Lining']),'cape',g))
n[roll]=unit(coat[roll]*.77+n[roll]*.23)
# Filter along strands only. Carry the tangent past the welded ring to avoid a band.
hair=g=='Hair'
vn=np.zeros_like(V)
vn[T[hair]]=n[hair]
for side,ix in enumerate(grid):
    extra=np.roll(s['waves'][1-side][10:15],1,axis=1)[:,:13]
    flow=np.vstack([ix,extra])
    f=vn[flow].copy()
    tangent=unit(np.gradient(V[flow],axis=1))
    # Offset the highlight toward the part-facing flank of each raised ridge.
    f[1:15]+=tangent[1:15]*np.cos(np.arange(13)*np.pi)[None,:,None]*.21
    f=unit(gaussian_filter1d(f,1.96,axis=0,mode='nearest'))
    f[0,:,0]=0
    f=unit(f)
    vn[ix]=f[:len(ix)]
    vn[extra[:2]]=f[len(ix):len(ix)+2]
    dots=(f[:15]*f[1:16]).sum(-1)
    assert dots.min()>np.cos(np.radians(24.95))
    print('turns',np.degrees(np.arccos(np.clip(dots.min(0),-1,1))).round(1))
n[hair]=vn[T[hair]]
d.update(v=V,tri=T,sharp=remap[loft['sharp']])
np.savez(w/'surface.npz',**d)
np.savez(w/'motion.npz',**m)
a=dict(np.load(base/'body_uv.npz'))
which=a['which']
assert np.array_equal(keep[T[which]],np.load(base/'surface.npz')['tri'][which])
assert not np.isin(keep[T[which]],loft['free']).any()
a.update(positions=V[T[which]],weights=m['weights'][np.unique(T[which])])
np.savez(w/'body_uv.npz',**a)

a=dict(np.load(w/'head_uv.npz'))
which=a['which']
bound=np.load(w/'body_submitted.npz')
assert np.array_equal(bound['tri'],T)
assert np.array_equal(bound['normals'][~hair],n[~hair])
assert np.array_equal(bound['v'][T[~hair]],V[T[~hair]])
a.update(positions=V[T[which]])
np.savez(w/'head_uv.npz',**a)
for ix in grid:
    front=V[ix[:,0]]
    brow=V[T[g=='Brow']].reshape(-1,3)
    outer=brow[np.argmax(brow[:,0]*np.sign(front[-1,0]))]
    a,b=front[:-1],front[1:]
    u=np.clip(((outer-a)*(b-a)).sum(1)/((b-a)**2).sum(1),0,1)
    gap=np.linalg.norm(a+(b-a)*u[:,None]-outer,axis=1).min()*1000
    print('outer brow to guide',gap)
    assert 15<=gap<=20
