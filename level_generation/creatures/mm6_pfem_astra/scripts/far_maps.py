"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,sample
from light import bound
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
ramps=json.loads((tex/'pfem_ramps.json').read_text())['materials'][0]['ramps']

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

def balance(folder,geometry,report):
    assert SUPERSAMPLE==4
    src=folder/'bake'
    dest=folder/'balanced'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(geometry)
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record={}
    worst=0
    for i,part in enumerate(['body','head']):
        atlas=np.load(P/f'work/{part}_uv.npz')
        groups=atlas['tags'].copy()
        positions=bound['v'][bound['tri'][atlas['which']]]
        if i:
            groups[np.isin(groups,['Braid','Tie'])]='Hair'
            groups[~np.isin(groups,['Hair','Band'])]='Face'
        else:
            groups[np.isin(groups,['Arm','Neck','Skin'])]='Skin'
            groups[np.isin(groups,['Hem upper','Hem lower'])]='Bands'
            groups[np.isin(groups,['Foot','Calf'])]='Leg'
            groups[np.isin(groups,['Shoe','Strap'])]='Shoe'
            groups[np.isin(groups,['Chemise','Cuff','Sleeve'])]='Sleeve'
            groups[groups=='Nail']='Hand'
        f,_, ok=sample(part,1024)
        use=ok
        # The tailored bind differs from the original upload at the collar and skirt.
        t=atlas['uv'][f[use]].copy()
        t[:,:,1]=1-t[:,:,1]
        xy=(np.column_stack(np.where(use))[:,::-1]+.5)/1024
        b=np.einsum('bi,bij->bj',xy-t[:,0],np.linalg.inv(t[:,1:]-t[:,:1]))
        pt=np.einsum('bi,bij->bj',np.column_stack([1-b.sum(1),b]),positions[f[use]])
        near=groups[f[use]]
        plain=~np.isin(near,['Bodice','Bands'])
        tree=cKDTree(pt[plain]*1000)
        if not i:
            # Follow the original sewn arcs across the broad panels rather than extrapolating
            # the UV of a fold all the way to the next surviving corner.
            skirt=np.isin(near,['Skirt','Bands'])&(pt[:,2]<.47)
            cloth=pt[skirt]*1000
            uv=np.where(use)
            colours=np.asarray(Image.open(tex/'pfem_basecolor.png').resize((1024,1024),Image.Resampling.BOX))[uv][skirt]
            swatches={}
            for tag in ('Skirt','Bands'):
                select=near[skirt]==tag
                swatches[tag]=(cKDTree(cloth[select]),colours[select])
        near=near[plain]
        base=Image.open(tex/('pfem_head_basecolor.png' if i else 'pfem_basecolor.png'))
        f,_,ok=sample(part,base.width)
        areas=density(positions,atlas['uv'])[f]
        rgb=np.asarray(base)
        if not i:
            mask=np.asarray(Image.open(tex/'pfem_region_mask.png').resize(base.size,Image.Resampling.NEAREST))
        targets={}
        labels=groups[f]
        for tag in np.unique(groups):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],mask[m] if tag in ('Bodice','Bands') else None)
            record[tag]={'0':{k:v.tolist() for k,v in ref.items()}}
            # The installed transfer averages sRGB before the ramps. Box filtering conserves
            # the weighted mean on unramped surfaces. Resolve both nonlinear regions explicitly.
            for level in (2,3):
                filtered=ref
                if tag in ('Bodice','Bands'):
                    y,x=np.where(m)
                    width=2**level
                    bins=(y//width)*(base.width//width)+x//width
                    w=np.bincount(bins,areas[m])
                    nz=w>0
                    colour=np.column_stack([np.bincount(bins,c*areas[m])[nz]/w[nz] for c in rgb[m].T])
                    centre=np.zeros((len(colour),4))
                    centre[:,int(tag=='Bands')]=255
                    filtered=measures(colour,w[nz],centre)
                record[tag][f'filtered_{level}']={k:v.tolist() for k,v in filtered.items()}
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
            labels_far[y,x]=near[tree.query(xyz)[1]]
            if not i:
                far_mask=read('mask')
                # Unroll the gentle rise of each 56-point band at the side seams.
                u,v,h=xyz.T
                arc=4*np.sin(np.arctan2(u*.78,v))**2
                z=h-arc
                panel=((far_mask[y,x,1]>=128)|(labels_far[y,x]=='Skirt'))&(h>217)&(h<411)
                green=(z<248)|((z>=302)&(z<355))
                for tag,(tree0,swatch) in swatches.items():
                    use=panel&(green==(tag=='Bands'))
                    dist,indices=tree0.query(xyz[use],k=16 if level==2 else 48)
                    albedo[y[use],x[use]]=np.rint(swatch[indices].mean(1))
                    far_mask[y[use],x[use],1]=255 if tag=='Bands' else 0
                for c,tag in enumerate(['Bodice','Bands']):
                    labels_far[y,x]=np.where(far_mask[y,x,c]>=128,tag,labels_far[y,x])
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma={'Hair':.62,'Face':.28,'Skirt':.48}.get(tag,.38)
                weighted=(weight*m)[...,None]
                blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[m]
                values=blur/gaussian_filter(weighted,(sigma,sigma,0))[m]
                color=255*linear_to_srgb(values[:,:3])
                color+=targets[tag]-mean(color,w)
                if tag in ('Bodice','Bands'):
                    # One shared luminance adjustment before all three nonlinear ramps.
                    def error(offset):
                        test=measures(np.rint(color+offset).clip(0,255),w,far_mask[m])
                        return max(np.max(abs(v/record[tag][ref][k]-1))
                                   for k,v in test.items() for ref in ('0',f'filtered_{level}'))
                    color+=min(np.arange(-2,2.1,.25),key=error)
                albedo[m]=np.rint(color).clip(0,255)
                orm[m]=np.rint(values[:,3:6]).clip(0,255)
                vec=values[:,6:9]
                vec/=np.linalg.norm(vec,axis=1,keepdims=True)
                normal[m]=np.rint(127.5*(vec+1))
                avg=measures(albedo[m],w,far_mask[m] if tag in ('Bodice','Bands') else None)
                delta=max(np.max(abs(v/record[tag]['0'][k]-1))*100 for k,v in avg.items())
                raw=delta
                delta=max(np.max(abs(v/record[tag][f'filtered_{level}'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta,raw)
                info=record[tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta,raw_channel_pct=raw)
                if tag in ('Bodice','Hair'):
                    # Residual luma against a local average before and after the extra filter.
                    def detail(a):
                        luma=a@LUMA
                        low=gaussian_filter(luma*weighted[:,:,0],1)[m]/gaussian_filter(weighted[:,:,0],1)[m]
                        return np.sqrt(mean((luma[m]-low)**2,w))
                    info['highpass_rms']=[detail(read('basecolor')),detail(albedo)]
                    assert np.isfinite(info['highpass_rms']).all()
                print(tag,level,round(delta,3),'%',flush=True)
            pad=tuple(distance_transform_edt(labels_far=='',return_distances=False,return_indices=True))
            if not i:
                Image.fromarray(far_mask[pad]).save(dest/f'{prefix}_mask.png')
            for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal)]:
                Image.fromarray(image[pad]).save(dest/f'{prefix}_{kind}.png')
    report.write_text(json.dumps(record,indent=2))
    assert worst<3,worst
    return dest
