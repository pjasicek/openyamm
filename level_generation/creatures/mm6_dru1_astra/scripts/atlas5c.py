"""Translate the peasant's face islands by whole pixels and pack the druidess hair around them."""
from graft5c import *
from scipy.signal import fftconvolve
from scipy import ndimage as nd

def charts(item,size):
    _,a,idx,t,r=item
    q=a['TEXCOORD_0'].astype(float)*size
    _,i=np.unique(q,axis=0,return_inverse=True)
    u=i.ravel()[t]
    m=coo_matrix((np.ones(u.size),(u.ravel(),np.roll(u,1,1).ravel())),shape=(len(i),)*2)
    _,c=connected_components(m,directed=False)
    groups=c[u[:,0]]
    return [(indices,q[indices]) for k in np.unique(groups) for indices in [t[groups==k]]]

def pack(l,g,h,f):
    slots=[material_maps(g,h[0]),material_maps(donor,f[0])]
    widths=[img(gl,s[0]).width for gl,s in zip([g,donor],slots)]
    side=[1024,1024,384,256][l]
    reserved=[48,48,20,12][l]
    stride=[4,4,2,2][l]
    items=[charts(it,z) for it,z in zip([h,f],widths)]
    # Rasterise a conservative mask on the packing grid. No chart rotations, so
    # tangent space is unchanged and face texels can be copied without filtering.
    def place(scale):
        taken=np.zeros((side//stride,)*2,bool)
        taken[:reserved//stride]=True
        placed=[]
        for source in [1,0]:
            factor=1 if source else scale
            for ids,p in sorted(items[source],key=lambda it:np.prod(np.ptp(it[1].reshape(-1,2),0)),reverse=True):
                x=p*factor
                corner=np.floor(x.min((0,1))).astype(int)
                local=x-corner+stride
                width,height=np.ceil(local.max((0,1))/stride).astype(int)+1
                if max(width,height)>len(taken):return
                poly=Image.new('L',(width,height))
                pen=ImageDraw.Draw(poly)
                for triangle in (local/stride).astype(int):pen.polygon(triangle.ravel().tolist(),1)
                mask=nd.binary_dilation(np.array(poly),structure=np.ones((3,3)))
                score=fftconvolve(taken.astype('f'),mask[::-1,::-1].astype('f'),mode='valid')
                y,x=np.where(score<.5)
                if not len(x):return
                k=(y+.32*x).argmin()
                u,v=x[k],y[k]
                taken[v:v+height,u:u+width]|=mask
                shift=(np.array([u,v])+1)*stride-corner
                placed.append((source,ids,shift,factor))
        return placed
    for scale in [1,.94,.88,.82,.76,.70,.64,.6,.54]:
        result=place(scale)
        if result:break
    assert result
    print('atlas',l,side,scale,flush=True)
    uv=[np.zeros_like(it[1]['TEXCOORD_0'],float) for it in (h,f)]
    source_xy=np.full((side,side,2),np.nan)
    source_id=np.full((side,side),-1)
    for k,t,shift,factor in result:
        q=(h,f)[k][1]['TEXCOORD_0'][t].astype(float)*widths[k]*factor+shift
        uv[k][t]=q/side
        x0,y0=np.floor(q.min((0,1))).astype(int)-stride
        x1,y1=np.ceil(q.max((0,1))).astype(int)+stride
        area=Image.new('L',(x1-x0,y1-y0))
        pen=ImageDraw.Draw(area)
        for tri in (q-[x0,y0]).astype(int):pen.polygon(tri.ravel().tolist(),1)
        y,x=np.where(nd.maximum_filter(np.asarray(area),size=3))
        y+=y0
        x+=x0
        source_xy[y,x]=(np.c_[x,y]+.5-shift)/factor-.5
        source_id[y,x]=k
    pad=nd.distance_transform_edt(source_id<0,return_indices=True,return_distances=False)
    return dict(uvh=uv[0],uvf=uv[1],xy=source_xy[tuple(pad)],use=source_id[tuple(pad)].astype('B'),
                reserved=reserved,side=side,scale=scale)

def layout(l,g,h,f):
    path=bs/f'packing{l}.npz'
    if not path.exists():np.savez(path,**pack(l,g,h,f))
    return dict(np.load(path))
