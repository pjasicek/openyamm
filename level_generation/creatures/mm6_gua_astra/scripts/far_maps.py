"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
from far_mail import averages
sets=json.loads((tex/'gua_ramps.json').read_text())['materials']

def density(tris,uv):
    edges=tris[:,1:]-tris[:,:1]
    area=np.linalg.norm(np.cross(edges[:,0],edges[:,1]),axis=1)
    return area/np.maximum(abs(np.linalg.det(uv[:,1:]-uv[:,:1])),1e-14)

def mean(pixels,weight):
    return np.average(pixels,axis=0,weights=weight)

def balance(folder,geometry,report):
    assert SUPERSAMPLE==4
    src=folder/'bake'
    dest=folder/'balanced'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(geometry)
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record,mail={},{}
    for i,part in enumerate(['body','head']):
        atlas=np.load(P/f'work/{part}_uv.npz')
        groups=atlas['tags'].astype('U16')
        if i:
            groups[np.isin(groups,['Crest','Dome','Rivet','Rim','Nasal'])]='Helmet'
            groups[groups!='Helmet']='Face'
        else:
            groups[np.isin(groups,['Hand','Nail','Arm','Collar'])]='Skin'
            groups[np.isin(groups,['Belt','Brass','Binding','Lining'])]='Belt'
            groups[~np.isin(groups,['Skin','Belt','Shoe','Sole'])]='Binding'
        item=sets[i]
        ramps=item['ramps']
        base=Image.open(tex/(item['mask'].replace('region_mask','basecolor')))
        mask=np.asarray(Image.open(tex/item['mask']).convert('RGBA').resize(base.size,Image.Resampling.NEAREST))
        rgb=np.asarray(base)[:,:,:3]
        f,pt,ok=sample(part,base.width)
        areas=density(atlas['positions'],atlas['uv'])[f]
        use=ok&(mask[:,:,:3].max(2)<128)
        tree=cKDTree(pt[use])
        near=groups[f[use]]
        chain='Mail'
        def regions(labels,channels):
            for j,name in enumerate(['Sleeves','Trousers',chain]):
                labels[channels[:,j]>=128]=name
            return labels
        labels=regions(groups[f[ok]],mask[ok])
        def measures(v,channels,w):
            return {tier:mean(255*apply(v/255.,channels/255.,stops),w) for tier,stops in ramps.items()}
        targets,cloth={},{}
        ref=rgb[ok]
        for tag in np.unique(labels):
            m=labels==tag
            name=part+'/'+tag
            w=areas[ok][m]
            channels=mask[ok][m]
            near_rgb=ref[m].astype(float)
            targets[tag]=mean(near_rgb,w)
            if tag in ('Sleeves','Trousers'):
                y=srgb_to_linear(near_rgb/255.)@LUMA
                order=np.argsort(y)
                cloth[tag]=((np.cumsum(w[order])-.5*w[order])/w.sum(),y[order])
            measured=measures(near_rgb,channels,w)
            record[name]={'0':{k:v.tolist() for k,v in measured.items()}}
            if tag==chain:
                full=channels[:,2]==255
                linear=srgb_to_linear(near_rgb[full]/255)
                mail[part]=dict(near=averages(linear@LUMA,ramps))
                # Project the LOD0 links to unresolved wire before the nonlinear tier ramp.
                ground=1.073*255*linear_to_srgb(mean(linear,w[full]))
                target=measures(ground[None],channels[full][:1],np.ones(1))
                record[name]['unresolved_0']={k:v.tolist() for k,v in target.items()}
        for level in (2,3):
            prefix=f'lod{level}_p{i}'
            def read(kind):
                return np.array(Image.open(src/f'{prefix}_{kind}.png'))
            albedo=read('basecolor')
            orm=read('mr')
            normal=read('normal')
            far_mask=read('mask')
            size=len(albedo)
            data=np.load(src/f'lod{level}.npz')
            pr=doc['meshes'][lods[level-1]]['primitives'][i]
            tri,uv=unwrapped_uvs(doc,buf,pr,i,data)
            pos=floats(doc,buf,pr['attributes']['POSITION'])[tri]
            t,x,y,b=rasterize(uv,size)
            xyz=np.einsum('ik,ikj->ij',b,pos[t])[:,[0,2,1]]*[1000,-1000,1000]
            labels_far=np.full((size,size),'',dtype='U16')
            labels_far[y,x]=regions(near[tree.query(xyz)[1]],far_mask[y,x])
            if not i:
                # The sole tapers from 16 mm to 11 mm. Stop its dark underside crossing the seam.
                labels_far[y[xyz[:,2]<11],x[xyz[:,2]<11]]='Sole'
                high=(labels_far[y,x]=='Sole')&(xyz[:,2]>16)
                labels_far[y[high],x[high]]='Shoe'
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                name=part+'/'+tag
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma=2 if tag==chain else .48
                weighted=(weight*m)[...,None]
                blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[m]
                values=blur/gaussian_filter(weighted,(sigma,sigma,0))[m]
                color=255*linear_to_srgb(values[:,:3])
                if tag==chain:
                    color=ground+.60*(color-mean(color,w))
                    values[:,4]+=30
                elif tag in cloth:
                    # Preserve the distribution seen by all three nonlinear ramps.
                    y=values[:,:3]@LUMA
                    order=np.argsort(y)
                    q=(np.cumsum(w[order])-.5*w[order])/w.sum()
                    gain=np.empty_like(y)
                    gain[order]=np.interp(q,*cloth[tag])/np.maximum(y[order],1e-8)
                    color=255*linear_to_srgb(values[:,:3]*gain[:,None])
                else:
                    if tag in ('Shoe','Sole'):
                        color=np.clip(color,.74*targets[tag],1.26*targets[tag])
                    color+=targets[tag]-mean(color,w)
                    # Ordered rounding avoids a half-code bias on nearly flat dark binding.
                    color=color.clip(0,255)
                    order=np.argsort(color-np.floor(color),axis=0)
                    diff=(mean(color,w)-mean(np.floor(color),w))*w.sum()
                    up=np.cumsum(w[order[::-1]],axis=0)<=diff
                    color=np.floor(color)+np.take_along_axis(up,np.argsort(order[::-1],axis=0),axis=0)
                albedo[m]=np.rint(color).clip(0,255)
                orm[m]=np.rint(values[:,3:6]).clip(0,255)
                vec=values[:,6:9]
                vec/=np.maximum(1e-8,np.linalg.norm(vec,axis=1,keepdims=True))
                normal[m]=np.rint(127.5*(vec+1))
                if tag==chain:
                    full=m&(far_mask[:,:,2]==255)
                    before=srgb_to_linear(read('basecolor')[full]/255.)@LUMA
                    after=srgb_to_linear(albedo[full]/255.)@LUMA
                    mail[part][str(level)]=dict(before=averages(before,ramps),after=averages(after,ramps),
                        sigma_linear=[float(before.std()),float(after.std())])
                    assert after.std()<.5*before.std()
                avg=measures(albedo[m],far_mask[m],w)
                aim=record[name]['unresolved_0' if tag==chain else '0']
                delta=max(np.max(abs(v/aim[k]-1))*100 for k,v in avg.items())
                info=record[name][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                print(name,level,round(delta,3),'%',flush=True)
            pad=tuple(distance_transform_edt(labels_far=='',return_distances=False,return_indices=True))
            for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal)]:
                Image.fromarray(image[pad]).save(dest/f'{prefix}_{kind}.png')
    report.write_text(json.dumps(record,indent=2)+'\n')
    (folder/'mail.json').write_text(json.dumps(mail,indent=2)+'\n')
    return dest
