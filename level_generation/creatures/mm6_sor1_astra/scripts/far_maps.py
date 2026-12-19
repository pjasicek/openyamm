"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,regions,sample,coords
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
dye=['Skirt','Robe','Sleeve','Wing','Collar','Lining']
ramps=json.loads((tex/'sor1_ramps.json').read_text())['materials'][0]['ramps']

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
    mask=np.ones((len(rgb),3))
    return {tier:mean(255*apply(rgb/255.,mask,stops),weight) for tier,stops in ramps.items()}

def balance(folder,report=P/'review/s4/means.json',grade=None):
    assert SUPERSAMPLE==4
    src=folder/('balanced' if grade else 'bake')
    dest=folder/('s4b' if grade else 'balanced')
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(P/'work/reduced.glb')
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record={}
    worst=0
    for i,part in enumerate(['body','head']):
        atlas=np.load(P/f'work/{part}_uv.npz')
        groups=regions(atlas).astype('<U12')
        f,pt,ok=sample(part,1024)
        if i:
            groups[np.isin(groups,['Hair','Beard','Brow'])]='Hair'
            groups[groups!='Hair']='Face'
        else:
            groups[np.isin(groups,['Wrist','Nail'])]='Hand'
            groups[np.isin(groups,['Sole'])]='Shoe'
            groups[np.isin(groups,['Gather'])]='Sleeve'
            groups[np.isin(groups,['Binding'])]='Collar'
            groups[np.isin(groups,['Hem'])]='Lining'
            groups[np.isin(groups,['Gem'])]='Brocade'
            groups[(groups=='Robe')&(coords(part)[:,:,2].mean(1)<1.128)]='Skirt'
            groups[(groups=='Gold')&(np.abs(coords(part)[:,:,2].mean(1)-1.128)<.026)]='Buckle'
        base=Image.open(tex/f'sor1_{part}_basecolor.png')
        source=np.asarray(Image.open(tex/f'sor1_{part}_region_mask.png'))[:,:,0]>128
        # The collar corner is on the head atlas, and the throat return is on the body.
        names=groups[f]
        names[source&~np.isin(names,dye)]='Collar'
        names[~source&np.isin(names,dye)]='Face' if i else 'Hand'
        trees={}
        for masked in (False,True):
            use=ok&(source==masked)
            if use.any():trees[masked]=(cKDTree(pt[use]),names[use])
        f,_,ok=sample(part,base.width)
        areas=density(coords(part),atlas['uv'])[f]
        rgb=np.asarray(base)
        targets={}
        labels=names if i else groups[f]
        for tag in np.unique(labels[ok]):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],tag)
            record[part+'_'+tag]={'0':{k:v.tolist() for k,v in ref.items()}}
        for level in ((1,2,3) if grade else (2,3)):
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
            if grade:
                # The four corners moved after the UV freeze. Use the new triangle areas.
                pos=grade.positions(pos)
            t,x,y,b=rasterize(uv,size)
            xyz=np.einsum('ik,ikj->ij',b,pos[t])[:,[0,2,1]]*[1000,-1000,1000]
            labels_far=np.full((size,size),'',dtype='U12')
            far_mask=read('mask')[y,x,0]>128
            for key,(tree,near) in trees.items():
                m=far_mask==key
                if m.any():labels_far[y[m],x[m]]=near[tree.query(xyz[m])[1]]
            if level==1 and not i:
                # The near level retains both original shell surfaces. Use their actual vertex
                # membership here. Nearest-point queries confuse the six-mm lining with wool.
                sections=json.loads((P/'work/sections.json').read_text())
                v=np.load(P/'work/s2/rig.npz')['v']
                source_ids=cKDTree(v).query(pos[:,:,[0,2,1]]*[1000,-1000,1000])[1]
                for label in ('inner','outer'):
                    ids=np.isin(source_ids,sections[label]).all(1)[t]&far_mask
                    labels_far[y[ids],x[ids]]='Lining' if label=='inner' else 'Skirt'
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                m=labels_far==tag
                if not m.any() and i and tag=='Collar':
                    # The outside corner is below one texel in the last head atlas.
                    continue
                assert m.any(),tag
                w=weight[m]
                if grade:
                    # Preserve the approved far filtering, masks and cloth. Apply the same
                    # correction as the near mesh, including the colours of the fine trims.
                    if tag not in dye:
                        color=grade.adjust(tag,albedo[m].astype(float))
                        color+=targets[tag]-mean(color,w)
                        albedo[m]=np.rint(color).clip(0,255)
                else:
                    sigma={'Skirt':1.12,'Robe':1.12,'Hair':1.08,'Face':.45}.get(tag,.78)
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
                delta=max(np.max(abs(v/record[part+'_'+tag]['0'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta)
                info=record[part+'_'+tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                if not grade and tag in ('Skirt','Hair'):
                    # Residual luma against a local average before and after the extra filter.
                    def detail(a):
                        luma=a@LUMA
                        low=gaussian_filter(luma*weighted[:,:,0],1)[m]/gaussian_filter(weighted[:,:,0],1)[m]
                        return np.sqrt(mean((luma[m]-low)**2,w))
                    info['highpass_rms']=[detail(read('basecolor')),detail(albedo)]
                    assert info['highpass_rms'][1]<info['highpass_rms'][0]
                print(tag,level,round(delta,3),'%',flush=True)
            pad=tuple(distance_transform_edt(labels_far=='',return_distances=False,return_indices=True))
            if grade:
                original=read('basecolor')
                keep=read('mask')[:,:,0]>128
                result=albedo[pad]
                result[keep]=original[keep]
                if not i:
                    trim=labels_far[y,x]=='Gold'
                    row,col=y[trim],x[trim]
                    point=xyz[trim]
                    orm[row,col,0]=grade.necklace_specular(orm[row,col],point)
                    Image.fromarray(orm[pad]).save(dest/f'{prefix}_mr.png')
                Image.fromarray(result).save(dest/f'{prefix}_basecolor.png')
                continue
            for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal)]:
                Image.fromarray(image[pad]).save(dest/f'{prefix}_{kind}.png')
    report.write_text(json.dumps(record,indent=2))
    assert worst<3,worst
    return dest

if __name__=='__main__':balance(P/'work')
