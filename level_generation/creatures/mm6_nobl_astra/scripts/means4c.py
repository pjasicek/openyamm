"""Evaluate the embedded maps at equal-area samples on each retained triangle, in linear light."""
from charts4c import *
from functools import lru_cache

def radiance(pix,key):
    # Compare interior samples of a material, avoiding adjacent paint at antialiased mask boundaries.
    m=pix[...,3:]
    rgb=pix[...,:3]
    if key in tint:
        k=tint[key]
        use=m[...,k]>245
        rgb=np.concatenate([apply_ramp(rgb,r[k]) for r in ramps],axis=-1)
    else:
        use=m.max(-1)<10
    return np.concatenate([(linear(rgb)*use[...,None]).mean(-2),use.mean(-1)[...,None]],axis=-1)

def aggregate(im,key,q,n):
    if len(q)>256:
        return np.concatenate([aggregate(im,key,q[a:a+256],n) for a in range(0,len(q),256)])
    return radiance(sample(im,bary(n)@q),key)

def groups(idx):
    for k in np.unique(regions[idx]):
        if k!='Return':yield k,np.where(regions[idx]==k)[0]

@lru_cache(None)
def reference(i,k):
    sel=(head==i)&(regions==k)
    area=geometry(v[t[sel]])[2]
    allpix=aggregate(atlas(0,i),k,uv[sel],16)
    c=area@allpix
    return c[:-1]/c[-1]

def errors(means,ref):
    rgb=means[...,:-1]/np.maximum(means[...,-1:],1.e-10)
    ratio=srgb(rgb)/srgb(ref)-1
    y=rgb.reshape(rgb.shape[:-1]+(-1,3))@Y/(ref.reshape(-1,3)@Y)-1
    return np.concatenate([ratio,y],-1)

def evaluate(f,coords,level,n=16):
    details={}
    for i in [0,1]:
        idx=np.where((f[:,0]>=0)&(head==i))[0]
        area=geometry(v[f[idx]])[2]
        for k,r in groups(idx):
            near=reference(i,k)
            actual=area[r]@aggregate(atlas(level,i),k,coords[idx[r]],n)
            err=errors(actual,near)
            details[('Neck' if not i and k=='Face' else k)]=dict(region_samples=float(actual[-1]/area[r].sum()),
                 linear_Y_error=float(np.max(abs(err[len(near):]))),sRGB_error=float(np.max(abs(err[:len(near)]))),
                 near=srgb(near).round(2).tolist(),far=srgb(actual[:-1]/max(actual[-1],1.e-10)).round(2).tolist())
    return details

def balance_uv(i,level,idx,area,im,expected,choices,cost,pick):
    # Choose between nearby footprints. Tiny triangles can also use pure interiors of the same paint.
    rng=np.random.default_rng(440)
    chosen=choices[np.arange(len(idx)),pick]
    for k,r in groups(idx):
        near=reference(i,k)
        w=area[r]/area[r].sum()
        initial=aggregate(im,k,chosen[r],16)
        if abs(errors(w@initial,near)).max()<.017 and (w@initial)[-1]>.6:
            continue
        options=choices[r[:,None],np.argsort(cost[r],axis=1)[:,:12]]
        losses=np.sort(cost[r],axis=1)[:,:12]
        # Include the target mean and the range of brightness already present in this material.
        mid=expected[r,:,:3].mean(1)
        if k in tint:
            sample_mask=im[:,:,3+tint[k]]>=250
            desired=np.mean(sample(atlas(0,i),bary(4)@uv[idx[r]])[:,:,:3],axis=(0,1))
        else:
            sample_mask=(im[:,:,3:].max(2)==0)
            desired=srgb(near)
            sample_mask &= (abs(im[:,:,:3].astype('f')-desired)<[60,60,55]).all(-1)
        y,x=np.nonzero(sample_mask)
        if len(y):
            if len(y)>60000:
                sel=rng.choice(len(y),60000,replace=False)
                x,y=x[sel],y[sel]
            tree=cKDTree(im[y,x,:3])
            # Select by the local reference colour as well as by region.
            target=np.concatenate([np.broadcast_to(desired,(len(r),1,3)),mid[:,None,:]],1)
            target=target[:,:,None,:]*np.linspace(.79,1.21,9)[None,None,:,None]
            a=tree.query(target.reshape(len(r),-1,3),k=min(2,len(x)))[1].reshape(len(r),-1)
            anchor=np.stack([x[a],y[a]],axis=-1)+.5
            delta=options[:,:1]-options[:,:1].mean(2,keepdims=True)
            small=delta/np.maximum(np.max(abs(delta),(2,3),keepdims=True),1.e-6)
            # Fit within a texel for subpixel metalwork and the few remaining gem samples.
            patch=(anchor[:,:,None]+small*np.where(np.arange(a.shape[1])%2,.24,.85)[None,:,None,None])/len(im)
            pix=sample(im,bary(4)@patch)
            extra=((pix-expected[r,None])**2).sum((2,3))/16+2300
            extra+=1e9*(abs(np.linalg.det(patch[:,:,1:]-patch[:,:,:1]))*len(im)**2<.0004)
            extra+=1e9*(~((patch>=0)&(patch<=1)).all((2,3)))
            options=np.concatenate([options,patch],axis=1)
            losses=np.column_stack([losses,extra])
        # Each substitution is scored on the whole area integral, including the three tier ramps.
        stats=np.vstack([aggregate(im,k,options[j:j+16],16) for j in range(0,len(r),16)])
        stats*=w[:,None,None]
        rows=np.arange(len(r))
        best=np.zeros(len(r),int)
        for _ in range(80):
            prev=stats[rows,best]
            total=prev.sum(0)
            if np.max(abs(errors(total,near)))<.014 and total[-1]>.45:break
            trial=total+stats-prev[:,None]
            e=abs(errors(trial,near))
            loss=e.max(-1)+.4*e.mean(-1)+.6*np.maximum(.48-trial[:,:,-1],0)
            loss+=w[:,None]*(losses-losses[rows,best,None])/180000.
            j,a=np.unravel_index(loss.argmin(),loss.shape)
            if a==best[j]:break
            best[j]=a
        chosen[r]=options[rows,best]
    return chosen

def fit(level,i,faces):
    idx,tri,centre,n,area,expected,normals=select(level,i,faces)
    choices,matches=candidates(level,i,tri,centre,n,idx)
    im=atlas(level,i)
    # Search by correspondence at 16 points, rejecting invalid or nearly singular UVs.
    costs=[]
    for a in range(0,len(idx),128):
        b=a+128
        q=choices[a:b]
        pix=sample(im,bary(4)@q)
        diff=(pix-expected[a:b,None])
        cost=(diff**2).sum((2,3))/16
        det=np.linalg.det(q[:,:,1:]-q[:,:,:1])
        cost+=(~((q>=0)&(q<=1)).all((2,3))|(abs(det)*len(im)**2<.002))*1e9
        cost+=np.arange(q.shape[1])[None,:]*3
        # Prefer reusing complete corners over inserting additional UV splits.
        penalty=np.where(tags[idx[a:b]]=='Cord',7800,520) if level==1 else np.full(len(q),300)
        cost[:,:matches.shape[1]]-=penalty[:,None]*matches[a:b]
        costs.append(cost)
    cost=np.vstack(costs)
    pick=np.argmin(cost,1)
    chosen=balance_uv(i,level,idx,area,im,expected,choices,cost,pick)
    if level>1:
        # Keep the cord's outer roll lit as the bottom turns away from the viewer.
        rows=tags[idx]=='Cord'
        normals[rows]=unit(normals[rows]+[0,.38,0])
    return idx,chosen,normals

def build(level,count):
    f=np.load(work/f'faces{count}.npy')
    coord=np.zeros_like(uv)
    normals=np.zeros_like(norm)
    for i in [0,1]:
        idx,q,r=fit(level,i,f)
        coord[idx],normals[idx]=q,r
    np.savez(work/f'mesh{count}.npz',faces=f,uv=coord,norm=normals)
    print(count,flush=True)


if __name__=='__main__' and sys.argv[1]=='build':
    for level,counts in targets.items():
        for count in counts:
            if len(sys.argv)==2 or str(count) in sys.argv:build(level,count)
elif __name__=='__main__':
    for count in map(int,sys.argv[1:]):
        a=np.load(work/f'mesh{count}.npz')
        level=next(i for i,c in targets.items() if count in c)
        info=evaluate(a['faces'],a['uv'],level)
        print(count,' '.join(f"{k} {max(d['linear_Y_error'],d['sRGB_error'])*100:.1f}" for k,d in info.items()),flush=True)
