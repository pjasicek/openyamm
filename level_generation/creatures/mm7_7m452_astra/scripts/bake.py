"""An exact subdivision address per sample avoids cage misses and cross-part hits."""
from coverage import *
from math import pi
import fast
from PIL import Image
from scipy.ndimage import distance_transform_edt
W=P/'work'
O=P/'review/stop_b'
T=P/'textures'
def occlusion(v,f,n):
    # Cosine-weighted visibility integral of each sculpted part. Bias the
    # shadow maps by the slope over half a pixel to avoid self occlusion.
    span=np.linalg.norm(np.ptp(v,axis=0))*1.02
    h=int(np.clip(span*1850,256,1600))
    scale=h/span
    centred=v-(v.max(0)+v.min(0))/2
    total=np.zeros(len(v),'f4')
    seen=total.copy()
    for i in range(32):
        az=137.507764*i
        el=np.degrees(np.arcsin((i+.5)/16-1))
        m=np.array(fast.view_axes(az,el),'f4')
        projected=(centred@m.T)*[scale,scale,-1]+[h/2,h/2,0]
        depth=raster(projected[f],h,depth=True)
        weight=np.maximum(n@m[2],0)
        x,y,z=projected.T
        dist=z-depth[y.astype(int),x.astype(int)]
        shadow=(dist*weight>.86/scale)*np.clip(1-dist/.102,0,1)
        total+=weight
        seen+=weight*(1-shadow)
    return seen/np.maximum(total,.01)

def refine_address(k,a,n,nhi):
    while n<nhi:
        # See detail.refine for daughter order and barycentric axes.
        b=a.argmax(1)
        b[a.max(1)<.5]=3
        k=k+n*b
        a=a*2
        a[b==3]=1-a[b==3][:,[2,0,1]]
        for j in range(3):a[b==j,j]-=1
        n*=4
    assert n==nhi and np.max(np.abs(a.sum(1)-1))<.001
    return k,a
def normal_frame(p,uv):
    duv=uv[:,1:]-uv[:,:1]
    axes=np.linalg.solve(duv,p[:,1:]-p[:,:1])
    return unit(axes).astype('f4')
def tangent(n,ab):
    t=unit(ab[:,0]-n*(ab[:,0]*n).sum(1,keepdims=True))
    b=np.cross(n,t)
    b*=np.sign((ab[:,1]*b).sum(1,keepdims=True))
    return np.stack((t,b,n),axis=1)
def store(name,key,raw,valid):
    near=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    pixels=raw[tuple(near)]
    dest=T/f'{name}_{key}.png'
    Image.fromarray(pixels).save(dest)
    assert np.array_equal(np.asarray(Image.open(dest)),pixels)
def reduce(y,x,pixels,size,ss):
    ind=(y//ss)*size+x//ss
    count=np.bincount(ind,minlength=size*size)
    val=np.stack([np.bincount(ind,v,minlength=count.size) for v in pixels.T],1)
    return (val/np.maximum(count,1)[:,None]).reshape((size,size,-1)),count.reshape(size,size)>0
def bake(name):
    prop=name=='bill'
    g=np.load(W/('bill.npz' if prop else 'rig.npz'))
    detail=np.load(W/('bill_detail.npz' if prop else 'detail.npz'))
    d=np.load(W/f'{name}_uv.npz')
    uv=d['uv'].astype('f4')
    uv[:,:,1]=1-uv[:,:,1]
    fi=d['which']
    size=int(d['size'])
    v,f=g['v'],g['f']
    norm=fast.vnormals(v,f).astype('f4')
    frame=normal_frame(v[f[fi]],uv)
    ss=2
    y,x,face,w=samples(uv,size*ss)
    mat=g['mat']
    maps=np.zeros((len(face),4),'f4')
    for num,label in enumerate(g['mats']):
        ids=np.flatnonzero(mat[fi[face]]==num)
        if not len(ids):continue
        hi=detail[label+'v']
        hf=detail[label+'f']
        hn=fast.vnormals(hi,hf)
        ao=occlusion(hi,hf,hn)
        part=np.flatnonzero(mat==num)
        print(name,label,len(part),len(hf),len(ids),'AO',round(ao.mean(),3),flush=True)
        for ii in np.array_split(ids,len(ids)//200000+1):
            t=fi[face[ii]]
            k,a=refine_address(np.searchsorted(part,t),w[ii],len(part),len(hf))
            q=hf[k]
            m=unit(interp(norm[f[t]],w[ii]))
            axes=tangent(m,frame[face[ii]])
            high=unit(interp(hn[q],a))
            vec=np.einsum('ijk,ik->ij',axes,high)
            vec[:,2]=np.maximum(vec[:,2],.42)
            # Round-cut rims are bevelled but not polished flat.
            amount=.69 if label in ['Skin','Fleece','Hem','Lock','Boot'] else .87
            vec[:,:2]*=amount
            maps[ii,:3]=unit(vec)
            maps[ii,3]=(ao[q]*a).sum(1)
    out,valid=reduce(y,x,maps,size,ss)
    assert valid.mean()>.63 and np.isfinite(out).all()
    np.savez(W/f'{name}_bake.npz',maps=out.astype('f4'),valid=valid)
    store(name,'normal',np.round((1+unit(out[:,:,:3]))*127.5).astype('u1'),valid)
    Image.fromarray((out[:,:,3]*255).clip(0,255).astype('u1')).save(O/f'{name}_AO.png')
if __name__=='__main__':
    for name in ['head','body','bill']:bake(name)
