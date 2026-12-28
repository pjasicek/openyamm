"""Resample the shared paint and region mask onto reduced profiles, per original piece.
Atlas uses paired right triangles and a two-pixel gutter. Larger faces get larger tiles."""
from levels import *
from bake import raster
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
from PIL import Image
from io import BytesIO
def tile(p,size):
    area=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)
    order=(-area).argsort()
    # Quadtree in descending order of surface area. Morton numbering keeps each tile square.
    maxn=size//8
    for scale in np.linspace(1.38,.42,97):
        n=np.maximum(1,2.**np.floor(np.log2(np.sqrt(area[order[::2]]*2/area.sum())*maxn*scale+.0001))).astype(int)
        if (n@n)<=maxn**2:break
    at=np.cumsum(n*n)-n*n
    assert maxn&(maxn-1)==0 and (n@n)<=maxn**2
    x,y=[sum(((at>>(2*i+k))&1)<<i for i in range(10)) for k in (0,1)]
    s=n*8
    o=np.c_[x,y]*8
    pts=o[:,None,:]+np.array([np.full_like(o,1),np.c_[s-3,np.ones_like(s)],np.c_[np.ones_like(s),s-3]]).transpose(1,0,2)
    uv=np.empty((len(p),3,2))
    uv[order[::2]]=pts
    uv[order[1::2]]=(2*o[:,None,:]+s[:,None,None]-pts)[:len(order)//2]
    # Put the longest side on the diagonal.
    i=np.argmax(np.linalg.norm(np.roll(p,1,1)-np.roll(p,2,1),axis=2),axis=1)
    return uv[np.arange(len(p))[:,None],(np.arange(3)-i[:,None])%3]/size
def samples(prop):
    sets=('Bow',) if prop else ('Body','Head')
    x=bow if prop else V
    o=len(V) if prop else 0
    pts=[]
    for q in sets:
        uv=np.load(P/'work/uv'/f'{q}.npz')
        base={'Bow':'mm8_m632_crossbow_astra','Head':'mm8_m632_head','Body':'mm8_m632'}[q]
        b=np.load(P/'work/tmp'/f'{q}Bake.npz')
        def rgb(k):return np.asarray(Image.open(P/'textures'/f'{base}_{k}.png')).reshape(-1,3)
        color=rgb('basecolor')
        mask=rgb('region_mask') if q=='Body' else np.zeros_like(color)
        field=b['field'];loc=b['pixels']
        st=uv['uv'][:,::-1].reshape(-1,2)*int(b['size'])
        _,ix,bc=raster(np.c_[st,np.zeros(len(st))],np.arange(len(st)).reshape(-1,3),int(b['size']))
        t=uv['f'][:,::-1][ix[loc]]-o
        pos=np.einsum('ijk,ij->ik',x[t],bc[loc])
        pts.append(np.c_[field[:,0],pos,color[loc],mask[loc],rgb('orm')[loc]])
    src=np.vstack(pts)
    return {i:(cKDTree(s[:,1:4]),s[:,4:]) for i in np.unique(src[:,0]) for s in [src[src[:,0]==i]]}
def transfer(x,f,part,src,size,level):
    uv=tile(x[f],size)
    st=uv.reshape(-1,2)*size
    _,idx,bc=raster(np.c_[st,np.zeros(len(st))],np.arange(len(st)).reshape(-1,3),size)
    valid=np.flatnonzero(idx>=0);labels=part[idx[valid]]
    out=np.zeros((size*size,9),'u1')
    pp=np.einsum('ijk,ij->ik',x[f[idx[valid]]],bc[valid])
    sort=labels.argsort();u,starts=np.unique(labels[sort],return_index=True)
    for i,group in zip(u,np.split(sort,starts[1:])):
        tree,values=src[i]
        _,j=tree.query(pp[group],k=min(3,len(values)))
        val=values[j]
        col=val.mean(1) if val.ndim==3 else val.copy()
        name,_,parent,*_=pieces[i]
        xx,yy,zz=(pp[group]-(0 if parent=='Bow' else offset[parent])).T
        if name in ('Beard','Hair','Plait'):
            # Formerly internal surfaces show as the outer layer of locks thins.
            flow=xx+.15*yy+3*np.sin(.033*zz+xx*.035)
            hair=15*np.sin(.30*flow)+9*np.sin(.73*flow)
            if name=='Plait':hair+=21*np.cos((zz-1.6*abs(xx))*.173)
            col[:,:3]=np.clip(.84*col[:,:3]+[32,32,36]+.38*hair[:,None],68,238)
        if level>0:
            if name.startswith('Bracer'):
                band=(zz>-60)|(zz<-183)
                col[band,:6]=[209,195,173,0,255,0]
            if name=='Eye':
                pupil=(abs(xx)-45)**2+(.71*(zz-21))**2<121
                col[pupil,:3]=[38,23,19]
            if name=='Face' and level==2:
                # The last level has a four-pixel face. Retain the dark eyes and white brows in paint.
                eye=(abs(xx)-45)**2+3.0*(zz-19)**2<490
                col[eye&(yy>48),:3]=[44,30,31]
                col[(abs(zz-40)<7)&(abs(xx)<78)&(yy>48),:3]=[179,172,174]
                col[(abs(zz+29+.28*abs(xx))<11)&(abs(xx)<68)&(yy>48),:3]=[181,174,184]
            if name=='Belt' and level==2:
                ring=(xx/75)**2+((zz-609)/68)**2
                circle=(ring>.69)&(ring<1.33)&(yy>82)
                col[circle,:3]=[129,94,58]
                col[circle,6:]=[139,118,153]
        out[valid[group]]=col
    gi=distance_transform_edt((idx<0).reshape(size,size),return_indices=True,return_distances=False)
    col=out.reshape(size,size,9)[tuple(gi)]
    return uv,col[:,:,:3],col[:,:,3:6],col[:,:,6:]
def png(arr):
    b=BytesIO();Image.fromarray(arr).save(b,format='PNG',compress_level=4);return b.getvalue()
