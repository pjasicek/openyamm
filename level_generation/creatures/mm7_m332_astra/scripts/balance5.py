"""Transfer the paint difference through the same charts, preserving S4's repaired seams and lacing."""
import json
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
import balance4 as ref

P=ref.P
stage=P/'work/s5'
out=stage/'balanced'
out.mkdir(exist_ok=True)
report={}

def read(folder,name):
    return np.array(Image.open(folder/(name+'.png')))

def distribution(color,weight):
    light=ref.linear_to_srgb(ref.srgb_to_linear(color/255.)@ref.LUMA)*255
    order=np.argsort(light)
    return light,order,(np.cumsum(weight[order])-.5*weight[order])/weight.sum()

def transfer(i,part):
    ref.ramps=ref.cfg['materials'][i]['ramps']
    old=P/'textures/final'
    new=P/'textures/s5'
    mask=read(old,part+'_mask')
    f,pts,ok=ref.sample(part,len(mask))
    coords=pts[ok]
    uv=np.load(P/f'work/{part}_uv.npz')
    weight=ref.density(uv['positions'],uv['uv'])[f[ok]]
    mask=mask[ok]
    approved=read(old,part+'_basecolor')[ok]
    labels=ref.group(approved,mask,coords,i)
    paint=read(new,part+'_basecolor')[ok]
    if i:
        x,y,z=coords.T
        front=(y<-74)&(abs(x)<57)&(z>1537)&(z<1662)
        face=cKDTree(coords[front][:,[0,2]])
        pigment=paint[front]
        highlights=read(new,part+'_orm')[ok][front]
    targets={}
    for tag in np.unique(labels):
        k=labels==tag
        if tag in (1,2):
            v,order,cdf=distribution(paint[k],weight[k])
            carrier=v[order]
        target=ref.measures(paint[k],weight[k],mask[k])
        targets[tag]=(ref.mean(paint[k],weight[k]),target)
        report[ref.names[tag]]={'0':target.round(4).tolist()}
    for level in (1,2,3):
        prefix=f'lod{level}_p{i}_'
        def layer(d,kind):return read(d,prefix+kind)
        src=stage/'bake'
        assert np.array_equal(layer(ref.src,'mask'),layer(src,'mask'))
        mask=layer(ref.dest,'mask')
        original=layer(ref.dest,'basecolor')
        n=len(mask)
        pr=ref.doc['meshes'][level]['primitives'][i]
        tri,uv=ref.unwrapped_uvs(ref.doc,ref.buf,pr,i,np.load(src/f'lod{level}.npz'))
        pos=ref.floats(ref.doc,ref.buf,pr['attributes']['POSITION'])[tri]
        t,x,y,b=ref.rasterize(uv,n)
        pt=np.einsum('ik,ikj->ij',b,pos[t])[:,[0,2,1]]*[1000,-1000,1000]
        weight=ref.density(pos,uv)[t]
        labels=ref.group(original[y,x],mask[y,x],pt,i)
        def delta(kind):
            return layer(src,kind)[y,x].astype(float)-layer(ref.src,kind)[y,x]
        # Where S4 repaired a projection across a fold (skin onto leather in
        # particular), taper the new contribution to the corrected side of the seam.
        discrepancy=abs(original[y,x].astype(float)-layer(ref.src,'basecolor')[y,x]).max(axis=1)
        trust=np.clip((64-discrepancy)/40,0,1)[:,None]
        color=original[y,x]+trust*delta('basecolor')
        normal=layer(ref.dest,'normal')[y,x]+trust*delta('normal')-127.5
        normal=127.5*(1+normal/np.linalg.norm(normal,axis=1,keepdims=True))
        mr=layer(src,'mr')[y,x]
        for tag in targets:
            k=labels==tag
            surface=np.median(mr[k&(discrepancy<=24)],axis=0)
            assert np.isfinite(surface).all()
            mr[k]=np.rint(surface+trust[k]*(mr[k]-surface))
        mr[:,2]=0
        if i:
            # Follow the same lid and mouth positions as S4 on the simplified head.
            px,py,pz=pt.T
            eyes=(abs(px)<49)&(pz>1611)&(pz<1654)
            lips=(abs(px)<27)&(pz>1546)&(pz<1574)
            patch=(eyes|lips)&(py<-80)
            dist,near=face.query(pt[patch][:,[0,2]],k=[5,12,23][level-1])
            assert dist[:,0].max()<2
            color[patch]=pigment[near].mean(1)
            mr[patch]=np.rint(highlights[near].mean(1))
        else:
            mr[labels==1,0]=0
            matte=np.isin(labels,[3,6,7])
            mr[matte,0]=np.minimum(mr[matte,0],25)
        for tag,(avg,target) in targets.items():
            k=labels==tag
            w=weight[k]
            rgb=color[k]
            rgb+=avg-ref.mean(rgb,w)
            if tag in (1,2):
                v,order,q=distribution(rgb.clip(1,255),w)
                rgb[order]+=np.clip(np.interp(q,cdf,carrier)-v[order],-30,30)[:,None]
            color[k]=rgb.round().clip(0,255)
            result=ref.measures(color[k].astype(np.uint8),w,mask[y[k],x[k]])
            info=report[ref.names[tag]]
            info[str(level)]=result.round(4).tolist()
            info[f'worst_{level}']=round(float((abs(result/target-1)*100).max()),4)
            print(ref.names[tag],level,info[f'worst_{level}'],flush=True)
        valid=np.zeros((n,n),bool)
        valid[y,x]=True
        for kind,values in [('basecolor',color),('mr',mr),('normal',normal)]:
            pixels=np.zeros_like(original)
            pixels[y,x]=np.rint(values).clip(0,255)
            Image.fromarray(ref.pad(pixels,valid)).save(out/(prefix+kind+'.png'))

if __name__=='__main__':
    assert ref.SUPERSAMPLE==4
    for i,part in enumerate(('body','head')):transfer(i,part)
    (P/'review/s5/means.json').write_text(json.dumps(report,indent=2))
    assert max(v[k] for v in report.values() for k in v if k.startswith('worst_'))<3
