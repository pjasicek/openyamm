"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import sample
from regions import P,work,parts
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import image as embedded,read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

stage7='--s7' in sys.argv
base=P/'work'/('s7' if stage7 else 's4')
ramps=json.loads((P/'work/s4'/'dyes.json').read_text())['materials'][0]['ramps']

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

def balance(node):
    folder=base/node
    src=folder/'bake'
    dest=folder/'balanced'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(base/f'{node}_lods.glb')
    if node=='Mage' and not stage7:
        prior,prior_bin=read_glb(P/'work/s5/base/worlds/mm6/models/mm6_pmn2.glb')
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record={}
    worst=0
    wool=['Mantle','Pouch','Trousers']
    for i,part in enumerate(['body','head'] if node=='Mage' else ['staff']):
        atlas=np.load(work/f'{part}_uv.npz')
        groups=parts[atlas['which']].copy() if part!='staff' else np.full(len(atlas['uv']),'Staff')
        if part=='head':
            groups[~np.isin(groups,['Hair','Beard','Neck'])]='Face'
        if part=='body':
            groups[np.isin(groups,['Lining','Collar','Hem'])]='Mantle'
            groups[groups=='Nail']='Hand'
            groups[groups=='Sole']='Boot'
            groups[np.isin(groups,['Skirt','Welt'])]='Jerkin'
        f,pt,ok=sample(part,1024)
        labels=groups[f]
        # Classify both sides of the cloth mask independently, including mixed edge texels.
        trees=[]
        for dyed in ([False,True] if part=='body' else [False]):
            valid=ok&(np.isin(labels,wool)==dyed)
            trees.append((cKDTree(pt[valid]),labels[valid]))
        mat=doc['materials'][doc['meshes'][0]['primitives'][i]['material']]
        rgb=embedded(doc,buf,mat['pbrMetallicRoughness']['baseColorTexture']['index'])
        f,_,ok=sample(part,len(rgb))
        areas=density(atlas['positions'],atlas['uv'])[f]
        if part=='body':
            # The fourth dye channel is empty. Exclude it from Pillow's premultiplied-alpha resampling.
            mask=np.asarray(Image.open(P/'work/s4/pmn2_region_mask.png').convert('RGB').resize((len(rgb),)*2,Image.Resampling.BILINEAR))
        targets={}
        labels=groups[f]
        for tag in np.unique(groups):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],mask[m] if tag in wool else None)
            assert tag not in record,tag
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
            dyed=np.zeros(len(y),bool)
            if part=='body':
                far_mask=read('mask')
                dyed=far_mask[y,x,:2].max(1)>=128
            for flag,(tree,near) in enumerate(trees):
                subset=dyed==flag
                labels_far[y[subset],x[subset]]=near[tree.query(xyz[subset])[1]]
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            if node=='Mage' and not stage7:
                # Transfer samples both sides of some narrow seams. Keep the approved neighbours exact.
                old=prior['meshes'][lods[level-1]]['primitives'][i]
                material=prior['materials'][old['material']]
                original=embedded(prior,prior_bin,material['pbrMetallicRoughness']['baseColorTexture']['index'])
                relief=embedded(prior,prior_bin,material['normalTexture']['index'])
                np.save(base/f'{part}{level}_labels.npy',labels_far)
            for tag in targets:
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma={'Mantle':1.35,'Trousers':1.25,'Pouch':1.1,'Hair':1.6,'Beard':1.4,'Face':.41}.get(tag,.78)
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
                if not stage7 and tag in ('Boot','Cuff','Rope','Hair','Beard'):
                    albedo[m]=original[m]
                if node=='Mage' and not stage7 and tag not in wool+['Jerkin']:
                    normal[m]=relief[m]
                avg=measures(albedo[m],w,far_mask[m] if tag in wool else None)
                delta=max(np.max(abs(v/record[tag]['0'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta)
                info=record[tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                if tag in ('Mantle','Trousers','Hair','Beard'):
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
    return record,worst

assert SUPERSAMPLE==4
mage,m=balance('Mage')
staff,s=balance('Staff')
(P/'review'/('s7' if stage7 else 'lods')/'means.json').write_text(json.dumps({**mage,**staff},indent=2))
assert max(m,s)<3,(m,s)
