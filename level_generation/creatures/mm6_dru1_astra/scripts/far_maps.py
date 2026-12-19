"""Filter the 4x4 house bakes within each material, measuring actual surface area per texel."""
import json,shutil,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
from scipy.spatial import cKDTree
from texels import P,sample
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,LUMA,srgb_to_linear,linear_to_srgb
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from transfer_textures import read_glb,unwrapped_uvs,floats,rasterize,SUPERSAMPLE

tex=P/'textures'
sets=json.loads((tex/'dru1_ramps.json').read_text())['materials']

ramps=sets[0]['ramps']
dyes=['hood','cloak outside','cloak lining']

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
    src=folder/'bake4'
    dest=folder/'balanced4'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    doc,buf=read_glb(P/'work/reduced.glb')
    lods=doc['meshes'][0]['extras']['openyamm_lods']
    record={}
    worst=0
    for i,part in enumerate(['body','head']):
        atlas=np.load(P/f'work/{part}_uv.npz')
        tags=atlas['tags']
        if i:
            groups=np.select([tags=='Hair',np.isin(tags,['Neck','Skin']),
                              np.isin(tags,['Eye','Iris','Pupil','Limbus','Lash'])],
                             ['hair','neck','eyes'],default='face')
        else:
            labels=json.loads((P/'review/s3a/regions.json').read_text())['triangles']
            groups=np.array(labels,dtype='U16')[atlas['which']]
            groups[np.isin(tags,['Panel','Panel back'])]='panel'
            groups[np.isin(tags,['Bracer','Belt','Cuff','Boot','Hand','Leg','Arm'])]=tags[np.isin(tags,['Bracer','Belt','Cuff','Boot','Hand','Leg','Arm'])]
            groups[groups=='studs']='gold'
        f,pt,ok=sample(part,1024)
        draped=np.isin(groups,dyes+['panel'])
        tree=cKDTree(pt[ok&~draped[f]])
        nearby=groups[f[ok&~draped[f]]]
        stem='dru1_head' if i else 'dru1'
        base=Image.open(tex/(stem+'_basecolor.png')).convert('RGB')
        f,_,ok=sample(part,base.width)
        fit=np.load(folder/'s4b/surface.npz')
        surface=fit['v'][fit['tri'][atlas['which']]]
        areas=density(surface,atlas['uv'])[f]
        rgb=np.asarray(base)
        if not i:mask=np.asarray(Image.open(tex/sets[i]['mask']).convert('RGB').resize(base.size,Image.Resampling.NEAREST))
        targets={}
        labels=groups[f]
        for tag in np.unique(groups):
            m=(labels==tag)&ok
            targets[tag]=mean(rgb[m],areas[m])
            ref=measures(rgb[m],areas[m],mask[m] if tag in dyes else None)
            record[tag]={'0':{k:v.tolist() for k,v in ref.items()}}
        for level in (1,2,3):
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
            labels_far=np.full((size,size),'',dtype='U16')
            plain=np.ones(len(t),bool)
            if not i:
                # Cloth has exact paired source vertices, even along the turned rims.
                plan=np.load(folder/f'plan{level}.npz')
                s=json.loads((folder/'sections.json').read_text())
                for key,tag in [('cloak','cloak outside'),('hood','hood'),('panel','panel')]:
                    faces=plan[key]
                    indices=np.isin(plan['body'],faces).all(1)[t]
                    labels_far[y[indices],x[indices]]=tag
                    if tag!='panel':
                        inner=np.ravel(s[key.title()][1])
                        if key=='cloak':inner=np.r_[inner,np.ravel(np.array(s['rails'])[:,1])]
                        lining=np.isin(plan['body'],inner).all(1)[t]
                        labels_far[y[lining],x[lining]]='cloak lining'
                    plain&=~indices
            labels_far[y[plain],x[plain]]=nearby[tree.query(xyz[plain])[1]]
            if not i:
                far_mask=np.zeros((size,size,4),'uint8')
                far_mask[:,:,0]=np.isin(labels_far,dyes)*255
                # Near very long folds the centroid search can miss the cloth completely.
                # Reject cross-material samples before averaging all three maps together.
                raw_mask=read('mask')[:,:,0]
                red,green,blue=albedo.astype(float).transpose(2,0,1)
                clean=(raw_mask>127)&(green>2.7*red)&(blue>red)&(normal[:,:,2]>185)
                for tag in dyes:
                    surface=labels_far==tag
                    bad=surface&~clean
                    assert (surface&clean).any()
                    if not bad.any():continue
                    rows,cols=distance_transform_edt(~(surface&clean),return_distances=False,return_indices=True)
                    for a in (albedo,normal,orm):a[bad]=a[rows[bad],cols[bad]]
                # A nearest-point transfer can put a groove on the crest opposite it.
                # Follow the retained columns before the normal area filter and mean match.
                grid=np.array(s['Cloak'])
                ij=np.zeros((len(fit['v']),2))
                ij[grid]=np.stack(np.indices(grid.shape[1:]),axis=-1)
                cape=np.isin(plan['body'],grid).all(1)[t]
                irow,column=np.einsum('ij,ijk->ik',b[cape],ij[plan['body'][t[cape]]]).T
                knots=[[0,1,3,4,6,7,9,10,11,13,14,16,17,19,20],
                       [0,1,3,7,8,10,12,13,17,19,20],[0,1,3,7,10,13,17,19,20]][level-1]
                phase=np.interp(column,knots,np.arange(len(knots)))
                sign=np.where(labels_far[y[cape],x[cape]]=='cloak outside',1.,-1.)
                value=1-sign*np.cos(np.pi*phase)*[.266,.215,.185][level-1]
                pixel=albedo[y[cape],x[cape]].astype(float)
                reference=np.where(sign[:,None]>0,targets['cloak outside'],targets['cloak lining'])
                weight=np.clip((irow-3.5)/2.5,0,.94)[:,None]
                albedo[y[cape],x[cape]]=np.rint(pixel+weight*(reference*value[:,None]-pixel)).clip(0,255)
                dyed=far_mask[:,:,0]>0
                assert np.all(albedo[dyed,1]>albedo[dyed,0]*2.7)
            weight=np.zeros((size,size))
            weight[y,x]=density(pos,uv)[t]
            # Filter after the house tangent-frame conversion and box reduction.
            # Excluding gutters and other materials avoids bright skin in the hair or leather.
            channels=np.dstack([srgb_to_linear(albedo/255.),orm,normal/127.5-1])
            for tag in targets:
                m=labels_far==tag
                assert m.any(),tag
                w=weight[m]
                sigma={'scales':1.32,'panel':1.32,'hood':1.2,'cloak lining':1.24,'cloak outside':1.24,
                       'hair':1.5,'eyes':.28,'face':.38}.get(tag,.7)
                if level==1:sigma*=.63
                weighted=(weight*m)[...,None]
                blur=gaussian_filter(weighted*channels,(sigma,sigma,0))[m]
                values=blur/gaussian_filter(weighted,(sigma,sigma,0))[m]
                color=255*linear_to_srgb(values[:,:3])
                for _ in range(3):color=np.clip(color+targets[tag]-mean(color,w),0,255)
                # Round weighted fractions without shifting the almost-black sole.
                rounded=np.rint(color).clip(0,255)
                for channel,bias in enumerate(targets[tag]-mean(rounded,w)):
                    direction=np.sign(bias)
                    order=np.argsort((rounded[:,channel]-color[:,channel])*direction)
                    order=order[(rounded[order,channel]+direction>=0)&(rounded[order,channel]+direction<=255)]
                    take=np.cumsum(w[order])-.5*w[order]<abs(bias)*w.sum()
                    rounded[order[take],channel]+=direction
                albedo[m]=rounded
                orm[m]=np.rint(values[:,3:6]).clip(0,255)
                vec=values[:,6:9]
                if tag in dyes:
                    vec[:,:2]*=[.78,.53,.36][level-1]
                    vec[:,2]=np.maximum(vec[:,2],.80)
                vec/=np.linalg.norm(vec,axis=1,keepdims=True)
                normal[m]=np.rint(127.5*(vec+1))
                avg=measures(albedo[m],w,far_mask[m] if tag in dyes else None)
                delta=max(np.max(abs(v/record[tag]['0'][k]-1))*100 for k,v in avg.items())
                worst=max(worst,delta)
                info=record[tag][str(level)]={k:v.tolist() for k,v in avg.items()}
                info.update(texels=int(m.sum()),max_channel_pct=delta)
                if tag in ('scales','panel','hair','cloak outside','hood'):
                    # Residual luma against a local average before and after the extra filter.
                    def detail(a):
                        luma=a@LUMA
                        low=gaussian_filter(luma*weighted[:,:,0],1)[m]/gaussian_filter(weighted[:,:,0],1)[m]
                        return np.sqrt(mean((luma[m]-low)**2,w))
                    info['highpass_rms']=[detail(read('basecolor')),detail(albedo)]
                    assert info['highpass_rms'][1]<info['highpass_rms'][0]
                print(tag,level,round(delta,3),'%',flush=True)
            pad=tuple(distance_transform_edt(labels_far=='',return_distances=False,return_indices=True))
            if not i:Image.fromarray(far_mask[pad]).save(dest/f'{prefix}_mask.png')
            for kind,image in [('basecolor',albedo),('mr',orm),('normal',normal)]:
                Image.fromarray(image[pad]).save(dest/f'{prefix}_{kind}.png')
    (P/'review/lods/means.json').write_text(json.dumps(record,indent=2))
    assert worst<3,worst
    print("Maximum mean channel error",round(worst,3),"%")

if __name__=="__main__":balance(P/"work")
