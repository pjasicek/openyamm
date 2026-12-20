"""Filter in surface area within a material, and compare the results in every native palette."""
from texels import P,sample
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
sys.path[:0]=[str(P.parent/d) for d in ('lod_repair_claude/scripts','claude_shared')]
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE
from tier_textures import apply,srgb_to_linear,linear_to_srgb,LUMA
w=P/'work'
tex=P/'textures'
source=w/'bake'
dest=w/'balanced'
shutil.copytree(source,dest,dirs_exist_ok=True)
doc,buf=read_glb(w/'reduced.glb')
assert SUPERSAMPLE==4
cfg=json.loads((tex/'ramps.json').read_text())
report={}

def density(pos,uv):
    a,b=(pos[:,1:]-pos[:,:1]).transpose(1,0,2)
    return np.linalg.norm(np.cross(a,b),axis=1)/np.maximum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])),1e-14)

def mean(x,weights):
    return np.average(x,weights=weights,axis=0)

def palette_means(rgb,weights,dyed):
    if not dyed:return np.array([mean(rgb,weights)])
    # Compare each dye alone. Fractional coverage is confined to the material border.
    mask=np.zeros((len(rgb),4))
    mask[:,i]=1
    return np.stack([mean(255*apply(rgb/255.,mask,r),weights) for r in ramps.values()])

worst=0
for i,part in enumerate(('body','head')):
    ramps=cfg['materials'][i]['ramps']
    ref=np.array(Image.open(tex/f'{part}_basecolor.png'))
    mask=np.array(Image.open(tex/f'{part}_region_mask.png'))
    atlas=np.load(w/f'{part}_uv.npz')
    face,_,ok=sample(part,len(ref))
    area=density(atlas['positions'],atlas['uv'])[face]
    # Mark the painted leather and trim separately from the visible skin.
    dye='Hair' if i else 'Trousers'
    protected=np.isin(atlas['tags'],'Arm Hand Nail Neck Skin'.split())
    labels=np.where(protected[face] | bool(i),'Skin','Leather')
    labels=np.where(mask[:,:,i]>=128,dye,labels)
    targets={}
    for tag in np.unique(labels[ok]):
        m=ok&(labels==tag)
        targets[tag]=mean(ref[m],area[m])
        report[part+tag]={0:palette_means(ref[m],area[m],tag==dye).tolist()}
    # In bind coordinates use nearest LOD0 only to identify the filter group.
    # All colour, mask and tangent data come from the house 4x UV transfer.
    ix,iy=np.where(ok & (labels!=dye))
    uv=np.stack((iy+.5,len(ref)-ix-.5),1)/len(ref)
    ids=face[ix,iy]
    tri=atlas['uv'][ids]
    b=np.linalg.solve((tri[:,1:]-tri[:,:1]).transpose(0,2,1),(uv-tri[:,0])[:,:,None])[:,:,0]
    points=np.einsum('nk,nkj->nj',np.c_[1-b.sum(1),b],atlas['positions'][ids])
    tree=cKDTree(points[:,[0,2,1]]*[1,1,-1])
    near=labels[ix,iy]
    for level in (2,3):
        prefix=f'lod{level}_p{i}'
        def read(name):return np.array(Image.open(source/f'{prefix}_{name}.png'))
        rgb,orm,normal,mask=map(read,('basecolor','mr','normal','mask'))
        assert mask.shape[2]==4 and not mask[:,:,1-i].any()
        pr=doc['meshes'][level]['primitives'][i]
        faces,uv=unwrapped_uvs(doc,buf,pr,i,np.load(source/f'lod{level}.npz'))
        pos=floats(doc,buf,pr['attributes']['POSITION'])[faces]
        t,x,y,b=rasterize(uv,len(rgb))
        xyz=np.einsum('nk,nkj->nj',b,pos[t])
        groups=np.full(mask.shape[:2],'',dtype='U9')
        groups[y,x]=np.where(mask[y,x,i]>=128,dye,near[tree.query(xyz)[1]])
        weight=np.zeros_like(groups,float)
        weight[y,x]=density(pos,uv)[t]
        channels=np.dstack([srgb_to_linear(rgb/255.),orm,normal/127.5-1])
        for tag,target in targets.items():
            m=groups==tag
            weights=weight[m]
            w0=(weight*m)[...,None]
            sigma=.38 if i and tag=='Skin' else .82 if tag==dye else .6
            band=(sigma,sigma,0)
            a=gaussian_filter(w0*channels,band)[m]/gaussian_filter(w0,band)[m]
            col=255*linear_to_srgb(a[:,:3])
            col+=target-mean(col,weights)
            # Restore mean lightness after the nonlinear ramps, preserving local contrast.
            item=report[part+tag]
            for _ in range(5):
                rgb[m]=np.rint(col).clip(0,255)
                avg=palette_means(rgb[m],weights,tag==dye)
                diff=avg/item[0]-1
                error=abs(diff).max()*100
                if error<2.8 or tag!=dye:break
                col-=.65*np.median(diff)*target
            item[level]=dict(texels=int(m.sum()),mean=avg.tolist(),max_channel_pct=error)
            print(part,tag,level,'max channel %',round(error,3),flush=True)
            worst=max(worst,error)
            orm[m]=np.rint(a[:,3:6]).clip(0,255)
            vec=a[:,6:]
            normal[m]=np.rint(127.5*(1+vec/np.linalg.norm(vec,axis=1,keepdims=True)))
        pad=tuple(distance_transform_edt(groups=='',return_distances=False,return_indices=True))
        for kind,data in [('basecolor',rgb),('mr',orm),('normal',normal),('mask',mask)]:
            Image.fromarray(data[pad]).save(dest/f'{prefix}_{kind}.png')
review=P/('review/s5' if '--s5' in sys.argv else 'review/s4')
(review/'means.json').write_text(json.dumps(report,indent=2))
assert worst<=3,worst
