"""Join the high MPFB skin and the sculpted garment for grey comparison and the later bake."""
from contacts import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
work=P/'work'
_,p,q,T=motion('Standing')
game=p(0)
bind=points[:,:3]@C.T
W=np.stack([T[k][0] for k in names])@ib
M=np.einsum('nk,nkij->nij',weights,W[joints])
mat=np.zeros((len(points),3,4))
mat[:gear,:,:3]=C@M[:,:3,:3]@C.T
mat[:gear,:,3]=M[:,:3,3]@C.T
mat[gear:,:,:3]=C@T['Dagger'][0,:3,:3]@C.T
mat[gear:,:,3]=q['Dagger'][0]
assert np.max(abs(np.einsum('ijk,ik->ij',mat,np.c_[bind,np.ones(len(bind))])-game))<1e-6
def save(name,v,f,posed):
    assert np.isfinite(v).all() and np.isfinite(posed).all()
    np.savez(work/(name+'.npz'),v=v.astype('f4'),f=f.astype('i4'),x=posed.astype('f4'))
    print(name,len(v),'points',len(f),'triangles')
def surface(name,x,f,idx):
    # Pose the high points under the same GLB transforms as their low counterparts.
    dist,near=cKDTree(bind[idx]).query(x,k=4)
    blend=1/(.0001+dist**2)
    a=np.einsum('nk,nkij->nij',blend/blend.sum(1,keepdims=True),mat[idx[near]])
    save(name,x,f,np.einsum('ijk,ik->ij',a,np.c_[x,np.ones(len(x))]))
def cloth(idx):
    f=faces[idx];m=labels[idx]
    # Reconnect the cuff returns and lining to the outer cloth before smoothing.
    x,inv=np.unique(np.c_[bind,game][f.ravel()],axis=0,return_inverse=True)
    f=inv.reshape(-1,3)
    for it in range(3):
        a,b,c=f.T
        edges,rev=np.unique(np.sort(np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1),axis=0,return_inverse=True)
        i,j,k=np.split(rev.ravel()+len(x),3)
        f=np.vstack([np.c_[a,i,k],np.c_[b,j,i],np.c_[c,k,j],np.c_[i,j,k]])
        m=np.tile(m,4)
        x=np.vstack((x,x[edges].mean(1)))
        e=fast.edges(f)
        g=coo_matrix((np.ones(len(e)),e.T),shape=(len(x),len(x))).tocsr()
        g+=g.T
        x+=.47*(g@x/np.maximum(g.sum(1).A,1)-x)
    # Interpolate within each face in both spaces. Blending from nearby cloth
    # would let the forearm pull the skirt out sideways through the loose sleeve.
    posed=x[:,3:].copy();x=x[:,:3].copy()
    u,v,z=1000*x.T
    normal=fast.vnormals(x,f)
    tag=np.empty(len(x),'U16');tag[f]=m[:,None]
    a=np.arctan2(u,-v)
    def g(x,w):return np.exp(-(x/w)**2)
    def crease(phase):return np.sin(phase)-.48*np.cos(2*phase)
    # Subordinate folds lean into the cord. Wrap creases turn across the ribs.
    wave=29*a+.004*z+.83*np.sin(7*a+.008*z)+1.2*np.sin(a*4)
    lip=np.arctan2(u,np.maximum(1,-v))
    dh=2.3*crease(wave)+1.3*np.sin(45*a+.003*z+np.sin(.02*z+3*a))
    dh+=4.2*g(z-996,80)*crease(a*19+.007*z)
    dh+=1.3*g(z-102,87)*np.sin(.21*z+.03*u)
    across=z-.40*abs(u)-15*np.sin(u*.025+z*.01)+.0009*v*v
    dr=(1.65+.98*np.cos(a*4+.014*z))*crease(across*.052+lip)
    dr+=1.55*g(z-1225,142)*crease(across*.092+2*np.sin(.024*v+.017*z))
    dr+=3.8*g(z-1079,38)*np.sin(.132*u+.029*z+.7*np.sin(.1*v))
    du=abs(u)-171
    slack=z+.4*du+.005*v*v+12*np.cos(.02*z+.037*v)
    fold=(1.55+.93*np.sin(.033*du+.018*z))*crease(.068*slack)
    fold+=1.35*g(z-1170,135)*crease(.105*z-.026*v+.027*du+.8*np.sin(du*.05))
    cuff=1.6*crease(.082*v+.022*z+.043*du+1.23*np.sin(z*.022))+.95*np.sin(.097*du+.017*z+.014*v)
    cuff+=2.6*g(v+196,5)-1.9*g(v+189,6)
    hair=u+.038*z+2.6*np.sin(.021*z+.066*u)
    strand=.92*crease(.86*hair)+.50*np.cos(1.48*hair+.04*v)+.19*np.sin(3.21*hair)
    twist=.83*crease(195*a)+.3*np.sin(33*a+z*.7)
    d=np.select([tag=='Skirt',tag=='Wrap',np.char.endswith(tag,'Sleeve'),np.char.endswith(tag,'Cuff'),
                 tag=='Hair',tag=='Belt',tag=='Ends',np.char.endswith(tag,'Tails')],
                 [dh,dr,fold,cuff,strand,twist,.78*crease(.4*z+.27*u),.88*crease(.31*u+.029*z)],0.)
    d+=.22*np.sin(.41*u+.84*v+.27*z)*np.cos(.57*z-.27*v)
    x+=normal*d[:,None]*.001
    posed+=fast.vnormals(posed,f)*d[:,None]*.001
    save('Drapery',x,f,posed)
skin=' '.join((head,'Throat Ribs Tendon',lh,rh,'LWrist RWrist'))
for high,name,l in [('Head and chest','Visage',head+' Throat Ribs Tendon'),('L hand','Claw',lh+' LWrist'),('R hand','Fist',rh+' RWrist')]:
    raw=np.load(work/(high+'.npz'))
    assert len(raw['v'])>40000
    x=raw['v'].astype(float)*.001
    if name=='Visage':
        from export import chest_fit
        x=chest_fit(x)
    else:
        side='L' if name=='Claw' else 'R'
        normals=fast.vnormals(x,raw['f'])
        from motion import rest
        # The folds run across the finger, just distal to the projecting knuckle.
        d=np.zeros(len(x))
        for digit in range(5):
            nodes=[names.index(f'B_{side}_Finger{digit}{j}') for j in range(3)]
            axis=rest[nodes]
            for i,c in enumerate(axis):
                a=axis[min(2,i+1)]-axis[max(0,i-1)]
                a/=np.linalg.norm(a)
                offset=1000*(x-c)
                depth=offset@a
                radius=np.linalg.norm(offset-depth[:,None]*a,axis=1)
                fade=np.clip((18-radius)/6,0,1)
                d+=fade*(1.15*np.exp(-(depth/5)**2)-.76*np.exp(-((depth-4)/.94)**2)-.53*np.exp(-((depth-6)/.98)**2))
        nail=np.flatnonzero(verts==side+'Nail')
        dist=cKDTree(bind[nail]).query(x)[0]*1000
        d+=.48*np.exp(-(dist/4)**2)-.41*np.exp(-((dist-4.4)/.82)**2)
        if side=='R':
            g=rest[names.index('Dagger')]
            d*=np.clip((np.linalg.norm(x[:,:2]-g[:2],axis=1)-.018)*200,0,1)
        x+=normals*d[:,None]*.001
    surface(name,x,raw['f'],np.flatnonzero(sel(l)))
cloth(~np.isin(labels,(skin+' '+weapon).split()))
save('Knife',bind[gear:],faces[faces.min(1)>=gear]-gear,game[gear:])
save('Reduced',bind[shared],weld[faces],game[shared])
np.savez(work/'views.npz',left=game[verts=='LDigit'].mean(0),right=q['Dagger'][0],head=q['B_Head'][0])
