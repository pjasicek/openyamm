"""Transfer the frozen paints to closed reductions. Match source surface, facing and part."""
import xatlas
from compose import save,maps,ss,eye_colour,anatomy
from shape import *
from PIL import Image
from scipy.spatial import cKDTree
import raster
ld=W/'lod'
sources=[]
for stem,N in [('Head',1024),('Body',2048)]:
    r=raster.load(stem,N)
    own=r['part']>=0
    fields=[np.asarray(Image.open(maps/f'{stem}_{suffix}.png').resize((N,N)))[own] for suffix in ('basecolor','orm')]
    if stem=='Head':
        fields.extend(np.asarray(Image.open(maps/f'{stem}_{suffix}.png'))[own] for suffix in ('mask','emission'))
    else: fields.append(np.zeros((int(own.sum()),7),'u1'))
    p=r['pos'][own][:,[0,2,1]]*[1,1,-1]
    n=r['nor'][own][:,[0,2,1]]*[1,1,-1]
    sources.append((np.c_[p,n*.005],np.hstack(fields),r['part'][own]))
data,values,fid=[np.concatenate(z) for z in zip(*sources)]
lab=A(labels)[tri[:,0]]
parts=np.full(len(tri),'Skin',dtype='<U10')
for key,suffix in [('Cuff','Cuff'),('Claws','Claws'),('Hair','Mane'),('Teeth','Teeth'),('Toes','Toenails'),('Bib','Bib')]:
    parts[np.char.endswith(lab,suffix)]=key
trees={}
for key in np.unique(parts):
    match=parts[fid]==key
    if key=='Skin':
        # The rings and lace have dedicated footprints. Sampling their nearest
        # vertices onto the suit would broaden them and darken the centres.
        match&=anatomy[fid]&(A(materials)[fid]!='Eye')
    if key=='Hair':
        # The outer clumps, rather than the shaded volume beneath the mane.
        match&=np.linalg.norm(data[:,3:],axis=1)>.004
        match&=(data[:,5]<-.001)|(data[:,4]>.001)|(abs(data[:,3])>.003)
    ii=np.flatnonzero(match)
    trees[key]=(cKDTree(data[ii]),ii)
def unwrap(v,f,N):
    a=xatlas.Atlas()
    # Give the eyes and teeth more texels on the single far atlas.
    chart=v.copy()
    face=ss(1.425,1.486,v[:,1])*ss(-.06,.08,v[:,2])
    chart+=(v-[0,1.49,.075])*face[:,None]*(1.1 if N==512 else .62)
    a.add_mesh(chart.astype('f4'),f.astype('u4'))
    o=xatlas.PackOptions()
    o.resolution=N
    o.padding=3
    o.bilinear=True
    co=xatlas.ChartOptions()
    co.max_iterations=4
    a.generate(co,o)
    vm,ix,uv=a[0]
    assert np.array_equal(vm[ix],f)
    return uv[ix]
for i,N in [(3,512),(2,512),(1,1024)]:
    q=dict(np.load(ld/f'lod{i}.npz'))
    v,f,n=q['v'],q['f'],q['n']
    uv=unwrap(v,f,N)
    np.save(ld/f'uv{i}.npy',uv)
    own=np.zeros((N,N),bool)
    ids=np.zeros_like(own,dtype='i4')
    bc=np.zeros((N,N,3),'f4')
    for j,y,x,b in raster.tri_raster(uv*N,N,N,0):
        ids[y,x]=j
        bc[y,x]=b
        own[y,x]=True
    k=ids[own]
    points=lambda v: np.einsum('ij,ijk->ik',bc[own],v[f[k]])
    p=points(v)
    normals=unit(points(n))
    where=np.c_[p,normals*.005]
    mapped=np.zeros((len(p),13),'f4')
    for name in np.unique(q['ids']):
        tree,ii=trees[name]
        use=np.flatnonzero(q['ids'][k]==name)
        dist,j=tree.query(where[use],k=5,workers=4)
        mapped[use]=values[ii[j]].mean(1)
    x,y,z=p.T*1000
    nx,ny,nz=normals.T
    a=abs(x)
    body=q['ids'][k]=='Skin'
    # Keep the worn leather visible through the ring. A band has a bright outer edge only.
    def ring(region,radius,r,vertical):
        edge=ss(5.5,2.4,abs(radius-r))*region
        light=ss(-.73,.8,vertical/r)
        metal=59+77*light+16*ss(-2,3,radius-r)
        mapped[:,:3]+=edge[:,None]*(metal[:,None]*[1,.99,.97]-mapped[:,:3])
        mapped[:,3]+=edge*(95-mapped[:,3])
    for h in [786,683,580,481,375,271,165]:
        depth=np.interp(h,[140,360,540,790],[4,2,18,21])
        radial=np.hypot(y-h,z-depth)
        ring(body&(a>136)&(nx*x>0)&(abs(nx)>.38),radial,21.6,y-h)
    for t,r in [(.22,56),(.51,50),(.818,39)]:
        h=1166-225*t
        depth=-94+98*t
        ring((q['ids'][k]=='Cuff')&(nx*x>0),np.hypot(y-h-28*r/225,z-depth),18,y-h)
    for j in range(4):
        t=(y-1100-43*j)/43
        cord=(t>=0)&(t<=1)&(abs(a-abs((20+11*j)*(1-2*t)-11*t))<4)&body
        mapped[cord,:3]=[57,32,21]
    # The full length thread is already in the transferred leather paint.
    if i>=2:
        tips=body&(y<43)&(z>192-.84*np.maximum(0,a-175)+.32*abs(a-165))
        mapped[tips,:3]=[32,28,26]
        # Wrap both rows around the dental arch. Include exposed gum triangles
        # of the parent mesh to prevent a pale stripe crossing a recessed tooth.
        angle=np.arctan2(x,z-90)
        vertical=y-1507-8*angle**2
        mouth=(q['ids'][k]=='Teeth')|(body&(z>104)&(a<57)&(abs(vertical)<18))
        tooth=angle/.213-np.sign(vertical)*.10
        frac=abs(tooth-np.rint(tooth))
        separate=ss(.471,.285,frac)
        row=ss(2.1,4.2,abs(vertical))*ss(17,12,abs(vertical))
        enamel=separate*row*ss(1.085,.915,abs(angle))
        mapped[mouth,:3]=[37,23,20]+enamel[mouth,None]*[181,174,137]
    hair=q['ids'][k]=='Hair'
    tone=mapped[hair,0]
    mapped[hair,:3]=np.clip(115+.45*(tone-np.median(tone))-.085*(y[hair]-1500).clip(0,125)+6*np.sin(x[hair]*.65+.045*y[hair]),67,154)[:,None]
    # Preserve the sockets and the nose on the reduced face.
    radius,colour,glow=eye_colour(a,y)
    socket=body&(z>64)&(radius<2.1)
    mix=ss(2.08,1.03,radius[socket])[:,None]
    mapped[socket,:3]+=mix*([26,23,24]-mapped[socket,:3])
    nose=np.hypot(a/(13-.38*(y-1552).clip(-12,12)),(y-1552)/13.2)
    nasal=body&(z>96)&(nose<1.10)
    mapped[nasal,:3]=[24,17,14]
    eye=body&(z>89)&(radius<1.0)
    mapped[:,10:]=0
    mapped[eye,10:]=glow[eye]
    mapped[eye,:3]=colour[eye]
    mapped[:,6]=255*hair
    save('Far'+str(i),own,dict(basecolor=mapped[:,:3],orm=mapped[:,3:6],mask=mapped[:,6:10],emission=mapped[:,10:],
                               normal=np.tile([128,128,255],(len(k),1))))
    print('level',i,len(f),'use',round(100*own.mean(),1),'eye',eye.sum(),'hair',sum(mapped[:,6]>1),flush=True)
