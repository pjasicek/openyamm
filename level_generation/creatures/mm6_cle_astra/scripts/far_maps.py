"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,regions,channels as regions4,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
dye=np.array(['Tunic','Cloak','Trim','Legs'])
def groups4(labels,mask):
    return np.where(mask.max(-1)>=128,dye[mask.argmax(-1)],labels)
ramps=json.loads((tex/'cle_ramps.json').read_text())['materials'][0]['ramps']

def density(tris,uv):
    edges=tris[:,1:]-tris[:,:1]
    area=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    return area/np.maximum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])),1e-14)

def mean(pixels,weight):
    return np.average(pixels,axis=0,weights=weight)

def measures(rgb,weight,tag):
    if tag not in dye:
        return {'rgb':mean(rgb,weight)}
    # Isolate each dye. Antialiasing at colour boundaries varies with atlas size.
    mask=np.broadcast_to((dye==tag).astype(float),(len(rgb),4))
    return {tier:mean(255*apply(rgb/255.,mask,stops),weight) for tier,stops in ramps.items()}

def balance(folder,report=P/'review/lods/means.json',separate_buckle=False):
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
        groups=regions(atlas)
        if i:
            groups[groups!='Hair']='Face'
        else:
            groups[np.isin(groups,['Arm','Nail','Neck'])]='Hand'
            groups[groups=='Tongue']='Belt'
            if not separate_buckle:groups[groups=='Brass']='Cuff'
        f,pt,ok=sample(part,1024)
        use=ok if i else ok&~np.isin(groups[f],(' '.join(regions4)).split())
        tree=cKDTree(pt[use])
        near=groups[f[use]]
        base=Image.open(tex/('cle_head_basecolor.png' if i else 'cle_basecolor.png'))
        f,_,ok=sample(part,base.width)
        areas=density(atlas['positions'],atlas['uv'])[f]
        rgb=np.asarray(base)
        if not i:
            mask=np.stack([np.asarray(c.resize(base.size,Image.Resampling.BILINEAR))
                           for c in Image.open(tex/'cle_region_mask.png').split()],-1)
        targets={}
        labels=groups[f]
        if not i:
            labels=groups4(labels,mask)
            # Filter boundary pixels with their closest painted non-dyed surface.
            blank=(mask.max(-1)<128)&np.isin(labels,(' '.join(regions4)).split())
            labels[blank]=near[tree.query(sample(part,base.width)[1][blank])[1]]
        for tag in np.unique(labels[ok]):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],tag)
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
            labels_far[y,x]=near[tree.query(xyz)[1]]
            if not i:
                far_mask=read('mask')
                labels_far[y,x]=groups4(labels_far[y,x],far_mask[y,x])
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma={'Tunic':1.12,'Cloak':1.12,'Hair':1.08,'Face':.45}.get(tag,.78)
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
                avg=measures(albedo[m],w,tag)
                delta=max(np.max(abs(v/record[tag]['0'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta)
                info=record[tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                if tag in ('Tunic','Hair'):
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
    report.write_text(json.dumps(record,indent=2))
    assert worst<5,worst
    return dest
