"""Bake reduced UVs from closest points on their own LOD0 pieces, rotating the normal map."""
from paint import *
from pieces import g,T,V,groups_
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
D=P/'work/lod'
q=dict(v=V,f=T,n=g['n'][T],uv=np.empty((*T.shape,2)))
head=np.zeros(len(T),'i')
for i,name in enumerate(['Body','Head']):
    a=np.load(P/f'work/geo_{name}.npz')
    head[a['tri']]=i
    q['uv'][a['tri']]=a['uv']
basis=frames(q)
def sample(img,u):
    yx=((1-u[:,1])*len(img)-.5,u[:,0]*img.shape[1]-.5)
    return np.stack([map_coordinates(c,yx,order=1,mode='nearest',output='f') for c in img.transpose(2,0,1)],1)
def bakefar(level,h):
    z=dict(np.load(D/f'lod{level}.npz'))
    r=dict(np.load(D/f'pixels{level}_{h}.npz'))
    mask,tri,p,i,b=[r[k] for k in ('mask','tri','coord','i','b')]
    uv=np.einsum('ij,ijk->ik',p,q['uv'][tri])
    valid=fill(mask)
    dst=f'far{level}'+('_head' if h else '')
    old=unit(np.einsum('ij,ijkl->ikl',p,basis[tri]))
    new=unit(np.einsum('ij,ijkl->ikl',b,frames(dict(z,n=z['n'][z['f']]))[i]))
    x=np.einsum('ij,ijk->ik',p,V[T[tri]])
    edge=np.zeros(len(x),bool)
    pin=edge.copy()
    if not h:
        # Keep pale piping and studs in the map when their actual geometry gets too small.
        # Sample the centre lines. Sampling just the outside left dotted trim
        # along long edges and a dark centre inside the studs.
        if level>1:
            for part in [1,2,6,7,11]:
                row=V[np.unique(T[groups_==part])].reshape(-1,5,3).mean(1)
                if part in (2,7,11):row=np.vstack((row,row[0]))
                points=np.linspace(row[:-1],row[1:],65).reshape(-1,3)
                edge|=(z['piece'][i]==0)&(cKDTree(points).query(x,distance_upper_bound=.0075)[0]<.0075)
        for part in [5,10,22,24,27,29,*range(41,49)]:
            center=V[np.unique(T[groups_==part])].mean(0)
            pin|=np.linalg.norm(x-center,axis=1)<.009
    for name in ['basecolor','region_mask','normal','orm']:
        rgb=np.empty((len(x),3),'f')
        for k,stem in enumerate(['m214','m214_head']):
            valid_src=head[tri]==k
            if valid_src.any():rgb[valid_src]=sample(np.asarray(Image.open(M/f'{stem}_{name}.png')),uv[valid_src])
        if name=='normal':
            world=np.einsum('ij,ijk->ik',rgb/127.5-1,old)
            tan=np.einsum('ij,ikj->ik',world,new)
            tan[:,2]=np.maximum(tan[:,2],.55)
            rgb=127.5+127.5*unit(tan)
        if name=='basecolor':
            rgb[edge]=[208,201,187]
            rgb[pin]=[144,143,134]
        if name=='region_mask':rgb[edge|pin]=0
        out=np.zeros((*mask.shape,3),'u1')
        out[mask]=byte(rgb)
        Image.fromarray(out[valid]).save(M/f'{dst}_{name}.png')
    print(dst,len(out),len(tri),'piping',edge.sum(),'pins',pin.sum())
for level in (1,2,3):
    for h in (0,1):bakefar(level,h)
