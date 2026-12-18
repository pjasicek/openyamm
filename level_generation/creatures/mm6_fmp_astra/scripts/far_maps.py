"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,regions,tier,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
sets=json.loads((tex/'fmp_ramps.json').read_text())['materials']
assert sets[0]['ramps']==sets[1]['ramps']
ramps=sets[0]['ramps']
dyes=['Cap','Apron','Sash']

def density(tris,uv):
    edges=tris[:,1:]-tris[:,:1]
    area=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    return area/np.maximum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])),1e-14)

def mean(pixels,weight):
    return np.average(pixels,axis=0,weights=weight)

def measures(rgb,weight,mask=None):
    if mask is None:
        return {'rgb':mean(rgb,weight)}
    return {tier:mean(255*apply(rgb/255.,mask/255.,stops),weight) for tier,stops in ramps.items()}

def balance(folder):
    assert SUPERSAMPLE==4
    src=folder/'bake'
    dest=folder/'balanced'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(P/'work/reduced.glb')
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record={}
    worst=0
    for i,part in enumerate(['body','head']):
        atlas=np.load(P/f'work/{part}_uv.npz')
        groups=regions(atlas).astype('U16')
        if i:
            groups[np.isin(groups,tier)]='Cap'
            groups[groups=='Tail end']='Ponytail'
            groups[~np.isin(groups,['Cap','Hair','Ponytail','Tie','Ear','Neck'])]='Face'
        else:
            groups[np.isin(groups,['Apron back','Apron edge'])]='Apron'
            groups[np.isin(groups,tier)&(groups!='Apron')]='Sash'
            groups[groups=='Nail']='Hand'
            groups[groups=='Neck']='Neck base'
            groups[np.isin(groups,['Cuff','Cuff edge','Button','Collar','Collar edge','Blouse'])]='Sleeve'
            groups[np.isin(groups,['Lining','Hem'])]='Skirt'
            groups[np.isin(groups,['Foot','Calf','Sole'])]='Shoe'
        assert (np.isin(groups,dyes)==np.isin(regions(atlas),tier)).all()
        f,pt,ok=sample(part,1024)
        trees=[]
        for dyed in (False,True):
            use=ok&(np.isin(groups[f],dyes)==dyed)
            trees.append((cKDTree(pt[use]),groups[f[use]]))
        base=Image.open(tex/(sets[i]['prefix']+'_basecolor.png')).convert('RGB')
        f,_,ok=sample(part,base.width)
        areas=density(atlas['positions'],atlas['uv'])[f]
        rgb=np.asarray(base)
        mask=np.asarray(Image.open(tex/sets[i]['mask']).convert('RGBA').resize(base.size,Image.Resampling.BILINEAR))
        targets={}
        labels=groups[f]
        for tag in np.unique(groups):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],mask[m] if tag in dyes else None)
            record[tag]={'0':{k:v.tolist() for k,v in ref.items()}}
        for level in (2,3):
            prefix=f'lod{level}_p{i}'
            def read(kind):
                return np.array(Image.open(src/f'{prefix}_{kind}.png'))
            albedo=read('basecolor')
            orm=read('mr')
            normal=read('normal')
            size=len(albedo)
            data=np.load(src/f'lod{level}.npz')
            pr=doc['meshes'][lods[level-1]]['primitives'][i]
            tri,uv=unwrapped_uvs(doc,buf,pr,i,data)
            pos=floats(doc,buf,pr['attributes']['POSITION'])[tri]
            t,x,y,b=rasterize(uv,size)
            xyz=np.einsum('ik,ikj->ij',b,pos[t])[:,[0,2,1]]*[1000,-1000,1000]
            labels_far=np.full((size,size),'',dtype='U12')
            far_mask=read('mask')
            dyed=far_mask[y,x,0]>=128
            # Measure mask errors against the nearest original surface in each class.
            # At a fold the reduced surface itself can be several mm away from both.
            for value,(tree,near) in enumerate(trees):
                sel=dyed==value
                distance,nn=tree.query(xyz[sel])
                labels_far[y[sel],x[sel]]=near[nn]
                far=distance>3
                if far.any():
                    other=trees[1-value][0].query(xyz[sel][far],distance_upper_bound=distance.max())[0]
                    miss=max(0.,np.max(distance[far]-other))
                    print(part,level,'dye' if value else 'ground','excess distance mm',round(miss,3),flush=True)
                    # LOD3 takes over at 72 px, where a pixel covers 23 mm.
                    assert miss<(3 if level==2 else 4)
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma={'Skirt':1.32,'Bodice':1.32,'Cap':1.32,'Hair':1.58,'Ponytail':1.58,'Face':.43}.get(tag,.78)
                weighted=(weight*m)[...,None]
                blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[m]
                values=blur/gaussian_filter(weighted,(sigma,sigma,0))[m]
                color=255*linear_to_srgb(values[:,:3])
                color+=targets[tag]-mean(color,w)
                albedo[m]=np.rint(color).clip(0,255)
                orm[m]=np.rint(values[:,3:6]).clip(0,255)
                vec=values[:,6:9]
                vec/=np.linalg.norm(vec,axis=1,keepdims=True)
                normal[m]=np.rint(127.5*(vec+1))
                avg=measures(albedo[m],w,far_mask[m] if tag in dyes else None)
                delta=max(np.max(abs(v/record[tag]['0'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta)
                info=record[tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                if tag in ('Skirt','Bodice','Hair','Cap','Apron'):
                    # Residual luma against a local average before and after the extra filter.
                    def detail(a):
                        luma=a@LUMA
                        low=gaussian_filter(luma*weighted[:,:,0],1)[m]/gaussian_filter(weighted[:,:,0],1)[m]
                        return np.sqrt(mean((luma[m]-low)**2,w))
                    info['highpass_rms']=[detail(read('basecolor')),detail(albedo)]
                    assert info['highpass_rms'][1]<info['highpass_rms'][0]
                print(tag,level,round(delta,3),'%',flush=True)
            pad=tuple(distance_transform_edt(labels_far=='',return_distances=False,return_indices=True))
            for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal)]:
                Image.fromarray(image[pad]).save(dest/f'{prefix}_{kind}.png')
    (P/'review/lods/means.json').write_text(json.dumps(record,indent=2))
    assert worst<3,worst
    return dest
