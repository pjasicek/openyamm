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
    old=P/'textures/graded'
    new=P/'textures/s5'
    mask=read(old,part+'_mask')
    f,pts,ok=ref.sample(part,len(mask))
    coords=pts[ok]
    uv=np.load(P/f'work/{part}_uv.npz')
    weight=ref.density(uv['positions'],uv['uv'])[f[ok]]
    mask=mask[ok]
    t=f[ok]
    if i:
        base=np.zeros(len(t),int)
    else:
        # Source part at the nearest painted surface. The actual dye coverage
        # takes precedence over triangle names on the rolls and at the hem.
        tags=uv['tags']
        def part_is(s):return np.isin(tags,s.split())
        parts=np.select([part_is('Boot Shoe Sole Turn'),part_is('Trousers'),
             part_is('Belt Leather Hanger Steel'),part_is('Brass'),part_is('Hand Nail'),
             part_is('Roll Stripe Facing')],[4,5,7,8,9,10],6)
        base=parts[t]
        base[(pts[ok,2]<535)&(base==6)]=4
        surface=cKDTree(coords)
    labels=ref.group(mask,base)
    paint=read(new,part+'_basecolor')[ok]
    if i:
        x,y,z=coords.T
        front=(y<-70)&(abs(x)<56)&(z>1500)&(z<1620)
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
        origin=0 if i else base[surface.query(pt)[1]]
        labels=ref.group(mask[y,x],origin)
        def delta(kind):
            return layer(src,kind)[y,x].astype(float)-layer(ref.src,kind)[y,x]
        # Where S4 repaired a projection across a fold (skin onto leather in
        # particular), taper the new contribution to the corrected side of the seam.
        discrepancy=abs(original[y,x].astype(float)-layer(ref.src,'basecolor')[y,x]).max(axis=1)
        trust=np.clip((64-discrepancy)/40,0,1)[:,None]
        color=original[y,x]+trust*delta('basecolor')
        normal=layer(ref.dest,'normal')[y,x]+trust*delta('normal')-127.5
        # At a collapsed eyelid or finger the transferred tangent frame can
        # turn a steep normal sideways. Retain the pore slopes, limit the spikes.
        if i:
            relief=np.clip((-pt[:,1]-44)/34,0,1)*np.clip((pt[:,2]-1460)/27,0,1)
            relief*=np.clip((1650-pt[:,2])/30,0,1)
        else:
            relief=(labels==9).astype(float)
        xy=normal[:,:2]
        limit=6. if i else 13.
        scale=1/np.sqrt(1+(xy**2).sum(1)/limit**2)
        xy*=1+(relief*(scale-1))[:,None]
        z=np.sqrt(np.maximum(0,127.5**2-(xy**2).sum(1)))
        normal[:,2]+=relief*(z-normal[:,2])
        normal=127.5*(1+normal/np.linalg.norm(normal,axis=1,keepdims=True))
        mr=layer(src,'mr')[y,x]
        for tag in targets:
            k=labels==tag
            local_mean=np.median(mr[k&(discrepancy<=24)],axis=0)
            assert np.isfinite(local_mean).all()
            mr[k]=np.rint(local_mean+trust[k]*(mr[k]-local_mean))
        mr[:,2]=0
        if i:
            # Follow the same lid and mouth positions as S4 on the simplified head.
            px,py,pz=pt.T
            eyes=(abs(px)<46)&(pz>1576)&(pz<1608)
            lips=(abs(px)<27)&(pz>1516)&(pz<1537)
            patch=(eyes|lips)&(py<-90)
            dist,near=face.query(pt[patch][:,[0,2]],k=[5,12,23][level-1])
            assert dist[:,0].max()<2
            color[patch]=pigment[near].mean(1)
            mr[patch]=np.rint(highlights[near].mean(1))
        else:
            matte=np.isin(labels,[1,5,6,10])
            mr[matte,0]=0
        for tag,(avg,target) in targets.items():
            k=labels==tag
            w=weight[k]
            rgb=color[k]
            rgb+=avg-ref.mean(rgb,w)
            if tag in (1,2):
                v,order,q=distribution(rgb.clip(1,255),w)
                rgb[order]+=np.clip(np.interp(q,cdf,carrier)-v[order],-30,30)[:,None]
            if tag==3:
                # The fixed brow opacity blends skin into the thinnest strokes.
                # Fit one brightness adjustment jointly to the nine dyed results.
                def worst(shift):
                    test=(rgb+shift).round().clip(0,255).astype('u1')
                    return np.max(abs(ref.measures(test,w,mask[y[k],x[k]])/target-1))
                rgb+=min(range(-5,6),key=worst)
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
