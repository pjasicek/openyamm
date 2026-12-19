"""Keep the v2 surface texels, separating cloth from leather at the mip filter footprint."""
from fix4c import *
import copy

def sheet_uv(g,l):
    # Near charts are translated in whole pixels. Preserve the cloak parameterisation
    # on the coarse grids and unwrap the reduced hood over its single boundary.
    a,t,v=geometry(g,g.json['meshes'][l]['primitives'][0])
    q=classify(v[t])
    size=[2048,768,512,256][l]
    uv=a['TEXCOORD_0'][t].astype(float)*size
    if l:
        base,bt,bv=geometry(g,g.json['meshes'][0]['primitives'][0])
        bq=classify(bv[bt])
        ref=np.zeros((len(V),2))
        for group in (1,2):
            u=bt[bq==group]
            ref[bv[u]]=base['TEXCOORD_0'][u]*size
            uv[q==group]=ref[v[t[q==group]]]
        for group in (4,5):
            # Convex boundary and harmonic interior prevent foldovers at the hood crown.
            ids,idx=np.unique(v[t[q==group]],return_inverse=True)
            tri=idx.reshape(-1,3)
            adj=np.zeros((len(ids),len(ids)))
            adj[tri,np.roll(tri,-1,1)]=1
            prev,nxt=np.where((adj-adj.T)>0)
            edge=dict(zip(prev,nxt))
            ring=[prev[0]]
            for _ in range(len(prev)-1):ring.append(edge[ring[-1]])
            assert len(set(ring))==len(prev)
            length=norm(np.diff(fit['v'][ids[ring+ring[:1]]],axis=0),axis=1)
            alpha=np.r_[0,np.cumsum(length[:-1])]/length.sum()*2*np.pi
            adj=np.maximum(adj,adj.T)
            mat=np.diag(adj.sum(1))-adj
            mat[ring]=np.eye(len(ids))[ring]
            rhs=np.zeros((len(ids),2))
            rhs[ring]=np.c_[np.cos(alpha),-np.sin(alpha)]
            uv[q==group]=np.linalg.solve(mat,rhs)[tri]*max(24,size*.113)
    cuts=[]
    for group in (1,2,4,5):
        ids=np.where(q==group)[0]
        f=uv[ids]
        lo=np.floor(f.min((0,1))/2).astype(int)*2
        wh=np.ceil((f.max((0,1))-lo)/16).astype(int)
        cuts.append((wh+8,lo,ids,group))
    # A constant swatch for the narrow return eliminates derivatives across unrelated charts.
    cuts.append((np.array([10,10]),np.zeros(2,int),np.flatnonzero(np.isin(q,[3,6])),3))
    return uv,cuts

def pack(cuts):
    area=sum(np.prod(wh) for wh,*_ in cuts)
    best=None
    for width in range(max(wh[0] for wh,*_ in cuts),int(np.sqrt(area)*1.6)+2,2):
        height=np.zeros(width,int)
        packed=[]
        for wh,*rest in sorted(cuts,key=lambda f:-f[0][1]):
            W,H=wh
            skyline=np.lib.stride_tricks.sliding_window_view(height,W).max(1)
            x=skyline.argmin()
            y=skyline[x]
            height[x:x+W]=y+H
            packed.append((np.array([x,y])*16,wh*16,*rest))
        cost=width*height.max()
        if best is None or cost<best[0]:best=cost,(width*16,height.max()*16),packed
    return best[1:]

def links(mask):
    d,(y,x)=nd.distance_transform_edt(~mask,return_indices=True)
    take=(d>0)&(d<=4)
    dst=np.flatnonzero(take)
    src=y[take]*mask.shape[1]+x[take]
    return dst,src

gamma_lut=linear(np.arange(256)/255.)
def mip(a):
    x=gamma_lut[a.astype('uint8')]
    avg=x.reshape(len(x)//2,2,x.shape[1]//2,2,3).mean((1,3))
    return np.rint(srgb(avg)*255).astype('uint8')

def check(a,relations):
    results=[]
    for k,(dst,src) in enumerate(relations):
        if k:a=mip(a)
        px=a.reshape(-1,3).astype(float)
        e=norm(px[dst]-px[src],axis=1)/norm(px[src],axis=1)
        results.append((round(e.max()*100,3),int((e>.05).sum()),len(src)))
    return results

def match(a,relations,valid):
    # Work only on 16x16 blocks touched by a padding constraint. Alternating
    # projections keep the interior paint while matching all five scales.
    h,w=a.shape[:2]
    touch=np.zeros((h//16,w//16),bool)
    for k,(dst,src) in enumerate(relations):
        y,x=np.divmod(np.r_[dst,src],w>>k)
        touch[y>>(4-k),x>>(4-k)]=True
    blocks=a.reshape(h//16,16,w//16,16,3).swapaxes(1,2)
    y,x=np.nonzero(touch)
    coarse=np.zeros_like(touch,dtype=int)
    coarse[y,x]=np.arange(len(y))
    pairs=[]
    for k,(dst,src) in enumerate(relations):
        b=16>>k
        def remap(i):
            yy,xx=np.divmod(i,w>>k)
            return (coarse[yy//b,xx//b]*b+yy%b)*b+xx%b
        r,inv,counts=np.unique(remap(src),return_counts=True,return_inverse=True)
        pairs.append((remap(dst),r,inv.ravel(),counts))
    rgb=blocks[touch].astype(float)
    # Let empty texels absorb most of the correction so deep pleats retain their shape.
    interior=valid.reshape(h//16,16,w//16,16).swapaxes(1,2)[touch]
    mobility=np.where(interior,.16,1.)[...,None]
    # Corrections operate on block averages. The last passes include the
    # engine's nearest-integer conversion after each linear-light reduction.
    for step in range(320):
        mips=[np.rint(rgb).clip(0,255)]
        for k in range(4):
            prev=mips[-1].reshape(-1,16>>k,3)
            mips.append(mip(prev))
        worst=0
        for k,(dst,src,inv,counts) in enumerate(pairs):
            val=mips[k].reshape(-1,3).astype(float)
            diff=val[dst]-val[src[inv]]
            relative=norm(diff,axis=1)/norm(val[src[inv]],axis=1)
            worst=max(worst,relative.max())
            bad=(relative>.032)[:,None]

            if not bad.any():continue
            diff=np.where(bad,diff,0.)
            if step%48==47 and (relative>.047).sum()<32:
                where=np.unique(src[inv[relative>.047]])
                b=16>>k
                z,idx=np.divmod(where,b*b)
                cy,cx=np.divmod(idx,b)
                for j,u,v in zip(z,cy,cx):
                    # Feather any residual step where a deep fold meets the hem.
                    Y,X=y[j]*16+u*(1<<k),x[j]*16+v*(1<<k)
                    hit=(abs(y*16-Y)<36)&(abs(x*16-X)<36)
                    dist=(y[hit,None,None]*16+np.arange(16)[:,None]-Y)**2+(x[hit,None,None]*16+np.arange(16)-X)**2
                    fade=np.exp(-dist/(128+step))[...,None]
                    rgb[hit]+=fade*(rgb[j,u<<k,v<<k]-rgb[hit])
            avg=np.column_stack([np.bincount(inv,c,minlength=len(src)) for c in diff.T])/(1+counts[:,None])
            val[:]=0
            val[src]=avg
            val[dst]=avg[inv]-diff
            b=16>>k
            rgb.reshape(-1,b,1<<k,b,1<<k,3)[:]+=.25*val.reshape(-1,b,1,b,1,3)*mobility.reshape(-1,b,1<<k,b,1<<k,1)
        if worst<=.047:break
    blocks[touch]=mips[0]
    return a


def atlas(g,l,report):
    uv,cuts=sheet_uv(g,l)
    size,layout=pack(cuts)
    pr=g.json['meshes'][l]['primitives'][0]
    a,t,v=geometry(g,pr)
    material=g.json['materials'][pr['material']]
    pbr=material['pbrMetallicRoughness']
    images=[np.array(img(g,ref['index'])) for ref in
            (pbr['baseColorTexture'],pbr['metallicRoughnessTexture'],material['normalTexture'])]
    defaults=[[17,90,49],[31,218,0],[128,128,255]]
    scales=[len(images[0])//len(i) for i in images]
    layers=[np.full((size[1]//s,size[0]//s,3),rgb,'uint8') for s,rgb in zip(scales,defaults)]
    coords=a['TEXCOORD_0'][t].copy()
    for start,wh,lo,faces,group in layout:
        if group==3:
            # Preserve the individual UV triangles in a uniformly dyed 32px patch.
            coords[faces]=(start+64+32*coords[faces])/size
        else:
            coords[faces]=(start+64+uv[faces]-lo)/size
        pos=coords[faces].astype(float)*size-start
        assert np.all(pos>=63.999) and np.all(pos<=wh-63.999)
        for scale in set(scales):
            shape=tuple(wh[::-1]//scale)
            if group!=3:
                owner,b=chart(pos/scale,shape)
                valid=owner>=0
                src=np.einsum('ij,ijk->ik',b[valid],a['TEXCOORD_0'][t[faces[owner[valid]]]])
                pad=tuple(nd.distance_transform_edt(~valid,return_distances=False,return_indices=True))
            for j,(layer,old) in enumerate(zip(layers,images)):
                if scales[j]!=scale:continue
                x,y=start//scale
                tile=layer[y:y+shape[0],x:x+shape[1]]
                if group!=3:
                    tile[valid]=np.rint(sample([old],src,np.zeros(len(src))))
                    tile[:]=tile[pad]
                if j:continue
                if group==3:
                    # Include the entire patch even where thin faces fall between centres.
                    rel=[]
                    for k in [1,2,4,8,16]:
                        m=np.zeros((160//k,)*2,bool)
                        m[64//k:96//k,64//k:96//k]=True
                        rel.append(links(m))
                else:
                    rel=[links(valid)]+[links(chart(pos/k,tuple(wh[::-1]//k))[0]>=0) for k in (2,4,8,16)]
                    assert (tile[:,:,1]>2.7*tile[:,:,0]).all()
                    match(tile,rel,valid)
                metrics=check(tile,rel)
                print('border',l,group,max(r[0] for r in metrics),flush=True)
                report[str(group)]=dict(rect=[*map(int,start),*map(int,wh)],mips=metrics)
    layers.append(np.full((16,16,4),[255,0,0,0],'uint8'))
    return coords,layers
