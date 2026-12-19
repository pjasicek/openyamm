"""Shade the shortened locks in their original sweep coordinates. No movement or UV changes."""
from seams5d import *
from blocks5d import compression_fit
from scipy.sparse import csr_matrix,eye
from scipy.sparse.linalg import spsolve

def guides():
    # The return of a ring carries the same coordinate back from the outside ridge.
    field=np.zeros((offset+len(pv),2))
    for hand,grid in enumerate(np.load(w/'loft.npz')['grids']):
        ring=np.roll(np.array(section['waves'][1-hand][9:]),1,axis=1)
        assert np.array_equal(grid[-1],ring[0,:13])
        for rows,start in [(grid,0),(ring,15)]:
            v,u=np.indices(rows.shape)
            field[rows,0]=np.where(u<=12,u,36-2*u)
            field[rows,1]=v+start
    for tuft in json.loads((w/'tips.json').read_text()):
        root=field[tuft['rows'][0]].copy()
        for j,row in enumerate(tuft['rows'][1:],1):field[row]=root+[0,.6*j]
        field[tuft['tip']]=root.mean(0)+[0,2.4]
    return field

flow=guides()

def strand(u,v,sign,l):
    # A single curved centreline for each of the six broad ridges and its flyaways.
    bend=.11*np.sin(.64*v+.9*u)+.09*np.cos(.85*v-.27*u+sign)
    q=u+bend
    # Take the long sweep between part and nape from the peasant paint, in the druidess palette.
    hair=np.array(img(donor,3))[70:331,793:950,:3]@[.2126,.7152,.0722]
    filaments=nd.gaussian_filter(hair,[.29,1.1,1.65,2.4][l])-nd.gaussian_filter(hair,4)
    broad=nd.gaussian_filter(hair,4)-nd.gaussian_filter(hair,14)
    x=13+10.6*q+3*sign
    y=20+10*(v-7)+2.4*np.sin(q)+6*sign
    detail=nd.map_coordinates(filaments+.47*broad,[y,x],order=1,mode='reflect')
    contrast=[1.,.90,.82,.8][l]*(1-[0,.10,.26,.25][l]*smooth((v-12)/7))
    if l==1:contrast*=1-.15*smooth((v-14)/6)*smooth(-sign)
    if l==2:contrast*=1+.19*smooth((v-14)/6)*smooth(sign)
    if l==3:contrast*=1+.56*smooth((v-14)/5)
    value=96+contrast*(-10*np.cos(np.pi*q)+4.8*np.sin(q*1.35+.32*v)+1.21*detail)
    value-=8*smooth((v-25)/3)
    return value[:,None]*[1,.658,.444]

def texels(h,gutter=True):
    # Interpolate the actual 3D position and the strand coordinates in each UV triangle.
    n=h.side
    q=np.dstack([h.uv[h.it],np.ones(h.it.shape)])
    # The clay rasterizer culls clockwise UVs. Mirrored charts and the whole graft use that winding.
    flip=np.linalg.det(q[:,1:,:2]-q[:,:1,:2])>0
    q[flip]=q[flip,::-1]
    corners=h.t.copy()
    corners[flip]=corners[flip,::-1]
    ix=buffer(q,np.repeat(np.arange(1,len(q)+1)[:,None],3,1),n,n).astype(int)-1
    assert h.bridge[np.unique(ix[ix>=0])].any()
    dist,near=nd.distance_transform_edt(ix<0,return_indices=True)
    y,x=np.where(dist<=(min(6,n/96) if gutter else 0))
    idx=tuple(near[:,y,x])
    field=np.c_[h.v,flow]
    attrs=[buffer(q,u,n,n)[idx] for u in field[corners].transpose(2,0,1)]
    return (y,x),ix[idx],attrs

def colours(h):
    idx,i,(x,y,z,u,v)=texels(h)
    hair=h.hair[h.it[i]].all(1)&~h.bridge[i]
    skin=~hair
    old=h.rgb[idx].astype(float)
    colour=old.copy()
    # Follow the same ridges from temple to tip even when a new island starts mid-wave.
    a=smooth((v-7.7)/4.3)*hair
    use=a>0
    colour[use]+=a[use,None]*(strand(u[use],v[use],np.sign(x[use]),h.l)-colour[use])
    # Fade through the previous headband in model space. Keep the brow and its tapered ends.
    r=abs(x)
    top=smooth((z-(1561+.21*r))/11)*smooth((-y-32)/37)*skin
    top*=smooth((68-r)/14)
    # Let the skin curve into the hairline instead of preserving the two square corners.
    temple=smooth((r-30)/10)*smooth((1596-z-.8*(r-38))/5)*h.bridge[i]
    top*=np.maximum(smooth((old[:,0]-112)/68),temple)
    # Continue actual donor pore relief into the previously constant-colour extension.
    donor_patch=np.asarray(img(donor,3))[:,:,:3].astype(float)
    lum=donor_patch@[.2126,.7152,.0722]
    pore=lum-nd.gaussian_filter(lum,1)
    sy=473+2.55*(z-1575)
    sx=663+2.35*x
    grain=nd.map_coordinates(pore[439:533,635:737],[sy-439,sx-635],order=1,mode='reflect').clip(-5,5)
    forehead=np.array([232.,163.,121.])+grain[:,None]-3*(x[:,None]/55)**2
    colour+=top[:,None]*(forehead-colour)
    # Remove the dark margin where the old throat met the graft. Leave the torc untouched.
    neck=skin*smooth((1467-z)/15)*smooth((z-1381)/23)*smooth((-y-7)/24)
    neck*=smooth((old[:,0]-130)/56)
    colour+=neck[:,None]*([221,158,117]-colour)
    h.rgb[idx]=colour.clip(0,255).round().astype('B')
    material=np.maximum.reduce([top,a,neck])
    nm=h.nm[idx].astype(float)
    nm+=material[:,None]*([128,128,255]-nm)
    h.nm[idx]=nm.round().astype('B')
    mask=np.zeros(h.rgb.shape[:2],bool)
    mask[idx]=material>0
    return mask

def normals(h):
    x,y,z=h.v.T
    # Carry one normal per shared vertex over UV cuts, including the back of each ring.
    n=np.zeros_like(h.v)
    np.add.at(n,h.t.ravel(),h.n[h.it.ravel()])
    n=unit(n)
    # Keep the outline of the full jaw while softening its abrupt return to the neck.
    under=unit(np.c_[x/43,-np.ones(len(x)),np.interp(z,[1390,1410,1438,1443,1451,1459],[.35,0,-.48,-.64,-.91,-.6])])
    strength=smooth((1462-z)/10)*smooth((z-1383)/18)*smooth((-y-10)/20)
    strength*=smooth((55-abs(x))/20)
    strength[1518:1534]=0  # The body shares the bottom neck ring.
    n+=strength[:,None]*(under-n)
    # Model the shallow arc of the frontal bone instead of following the diagonal at the brow.
    arc=unit(np.c_[x/70,-np.ones(len(x)),np.interp(z,[1550,1557,1567,1582,1608],[-.18,-.087,-.014,.07,.18])])
    a=smooth((z-1550)/5)*smooth((65-abs(x))/26)*smooth((-y-42)/35)
    a*=np.isin(np.arange(len(n)),np.unique(h.t[h.bridge|(h.t>=offset).all(1)]))
    n+=a[:,None]*(arc-n)
    # The thin surfaces on the underside of the wave need a shared shading direction.
    for grid in np.load(w/'loft.npz')['grids']:
        side=int(grid[-1,0] in section['waves'][1][9])
        ring=np.roll(np.array(section['waves'][side][9:]),1,axis=1)
        rows=np.vstack([grid,ring[1:,:13]])
        ref=n[rows].copy()
        # Smooth down the guide, preserving the relief across it.
        present=np.isin(rows,h.t)
        average=nd.gaussian_filter1d(ref*present[:,:,None],1.35,axis=0)
        blend=.9*smooth((np.arange(len(rows))-8)/5)
        n[rows]+=blend[:,None,None]*(unit(average)-ref)
    n=unit(n)
    smooth_join=n[h.ids]
    changed=norm(smooth_join-h.n,axis=1)>1.e-6
    h.n[changed]=smooth_join[changed]
    assert np.abs(norm(h.n,axis=1)-1).max()<1.e-5
    h.a['NORMAL']=gltf(h.n)

def footprints(uv,side):
    p=uv-.5
    ij=np.floor(p).astype(int)
    u,v=(p-ij).T
    weights=np.stack([(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],1)
    i,j=ij.T
    k=i+j*side
    assert (ij>=0).all() and (ij<side-1).all()
    return k[:,None]+[0,1,side,side+1],weights

def stations(h,count=3,mask=None):
    e=h.e[h.cut() if mask is None else mask]
    uv=h.uv[e]
    width=norm(uv[:,:,1]-uv[:,:,0],axis=2).max(1)
    n=np.maximum(3,np.ceil(width*count).astype(int))
    seg=np.repeat(np.arange(len(n)),n+1)
    a=(np.arange(len(seg))-np.repeat(np.cumsum(n+1)-n-1,n+1))/n[seg]
    return e,seg,a

def brow(h,g,edits):
    # The shallow crease casts a real shadow across the inner brow even with continuous normals.
    # Relax both sides of the same fold. Reverse lighting exposes the other side.
    if h.l:return
    where=offset+np.array([17,18,30,31,32,45,46,47])
    assert not np.isin(where-offset,pt[pg!='Face']).any()
    shift=np.zeros_like(h.v)
    shift[where]=[[-.08,.11,.03],[-.31,.53,.2],[0,.59,.27],[-.44,.78,.38],
                  [-.38,.76,.47],[0,.62,.29],[-.88,-.29,.25],[.45,-.75,-.42]]
    mirror=cKDTree(pv).query(pv[where-offset]*[-1,1,1])[1]+offset
    assert not np.isin(mirror-offset,pt[pg!='Face']).any()
    shift[mirror]=shift[where]*[-1,1,1]
    delta=gltf(shift[h.ids])*.001
    h.a['POSITION']+=delta
    pr,a,t=raw(g,4,0)
    idx=t[-len(h.it):]
    assert np.array_equal(a['TEXCOORD_0'][idx],h.a['TEXCOORD_0'][h.it])
    a['POSITION'][idx]+=delta[h.it]
    mesh_edit(g,pr,a,t,edits)

def resize_fit(rgb,fit):
    # The desktop cooker integrates each 3×3 LOD2 tile to 2×2 in linear light.
    kernel=np.array([[2,1,0],[0,1,2]])/3
    reduce=np.kron(kernel,kernel)
    expand=np.linalg.pinv(reduce)
    def tiles(a,n):
        return a.reshape(128,n,128,n,3).transpose(0,2,1,3,4).reshape(-1,n*n,3)
    def raster(a,n):
        return a.reshape(128,128,n,n,3).transpose(0,2,1,3,4).reshape(128*n,128*n,3)
    src=tiles(linear(rgb.astype(float)/255),3)
    mapped=srgb(raster(reduce@src,2))*255
    target=tiles(linear(fit(mapped)/255),2)
    for _ in range(8):
        src=(src+expand@(target-reduce@src)).clip(0,1)
    return srgb(raster(src,3))*255

def joins(h):
    lock=h.hair[h.e[:,0]].all(1)&(flow[h.ids[h.e[:,0]],1]>=8).any(1)
    split=(h.e[:,0]!=h.e[:,1]).any(1)
    return h.cut()|h.bridge[h.f].any(1)|lock|split

def normal_border(h,border):
    if not h.l:return border
    # Lower levels also split the cheek and return of the wave inside continuous charts.
    # Tangent frames change there even when the colour coordinates coincide.
    side=len(border)
    e,i,t=stations(h,5,joins(h)&~h.cut())
    uv=h.uv[e[i,0]]
    q=uv[:,0]+t[:,None]*(uv[:,1]-uv[:,0])
    ids,_=footprints(q*(side/h.side),side)
    border.ravel()[ids]=True
    block=border.reshape(side//4,4,side//4,4).any((1,3))
    span=4*h.side//side
    return block.repeat(span,0).repeat(span,1)

def boundary_fit(h):
    # Match the two bilinear traces in least squares. Only the texels touched by a cut may change.
    e,seg,t=stations(h,5)
    points=h.uv[e[seg]]
    q=points[:,:,0]+t[:,None,None]*(points[:,:,1]-points[:,:,0])
    side=256 if h.l==2 else h.side
    ids,wt=footprints(q.reshape(-1,2)*(side/h.side),side)
    pixels,idx=np.unique(ids,return_inverse=True)
    wt[1::2]*=-1
    matrix=csr_matrix((wt.ravel(),(np.repeat(np.arange(len(t)),8),idx.ravel())),shape=(len(t),len(pixels)))
    weight=.0004 if h.l<2 else .001
    system=matrix.T@matrix+weight*eye(len(pixels))
    def fit(rgb):
        values=rgb.reshape(-1,3)
        # First match the pigment, then fit the actual linear-light filter without near-black overshoots.
        trace=values[pixels]
        if h.l>=2:
            trace=spsolve(system,weight*trace)
        values[pixels]=255*srgb(spsolve(system,weight*linear(trace/255)))
        return rgb.clip(0,255)
    rgb=resize_fit(h.rgb,fit) if side!=h.side else fit(h.rgb.astype(float))
    h.rgb[:]=rgb.round().clip(0,255)
    compression_fit(h.rgb,side,ids,abs(wt))
    border=np.zeros((side,side),bool)
    border.ravel()[pixels]=True
    # The shader differentiates UVs to form the tangent frame independently on either side.
    # Fade the tangent perturbation to zero where those frames meet.
    border=normal_border(h,border)
    fade=smooth((nd.distance_transform_edt(~border)-1.5)/2.5)
    h.nm[:]=np.round([128,128,255]+fade[:,:,None]*(h.nm.astype(float)-[128,128,255]))
    return border

def build():
    assert sha(v5)==original==sha(target)
    g=Glb(v5)
    edits={}
    for l in range(4):
        h=Head(g,v5,l)
        normals(h)
        brow(h,g,edits)
        colours(h)
        border=boundary_fit(h)
        print(l,border.sum(),flush=True)
        for im,k in zip([h.rgb,h.nm],[0,2]):
            image_edit(g,material_maps(g,h.pr)[k],Image.fromarray(im),edits)
        mesh_edit(g,h.pr,h.a,h.it,edits)
    replace_views(g,edits)
    g.write(result)
    print(sha(result),flush=True)

if __name__=='__main__':build()
