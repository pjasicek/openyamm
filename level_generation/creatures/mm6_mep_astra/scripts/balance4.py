"""Preserve material colour after the house box bake. Use world area, independent mask channels and all three dyes."""
import json,shutil,sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from transfer_textures import rasterize,read_glb,source_faces,unwrapped_uvs,floats,SUPERSAMPLE
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply,srgb_to_linear,linear_to_srgb
w=P/'work/s4'
assert SUPERSAMPLE==4
ramps=json.loads((w/'maps/mep_ramps.json').read_text())['materials']
names=[['accent','coat','trousers','limbs','leather'],['turban','hair','face']]

def pixels(doc,b,level,i,src):
    pr=doc['meshes'][level]['primitives'][i]
    if not level:
        f=source_faces(doc,b,pr)
        uv=floats(doc,b,pr['attributes']['TEXCOORD_0'])[f]
        stem=['mep','mep_head'][i]
        rgb=np.array(Image.open(w/f'maps/{stem}_basecolor.png').convert('RGB'))
        mask=Image.open(w/f'maps/{stem}_region_mask.png').convert('RGBA')
        mask=np.stack([np.asarray(ch.resize((len(rgb),)*2,Image.Resampling.BILINEAR)) for ch in mask.split()],-1)
    else:
        f,uv=unwrapped_uvs(doc,b,pr,i,np.load(src/f'lod{level}.npz'))
        rgb=np.array(Image.open(src/f'lod{level}_p{i}_basecolor.png'))
        mask=np.array(Image.open(src/f'lod{level}_p{i}_mask.png'))
    pos=floats(doc,b,pr['attributes']['POSITION'])[f]
    e=pos[:,1:]-pos[:,:1]
    area=np.linalg.norm(np.cross(e[:,0],e[:,1]),axis=1)
    density=area/abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
    t,x,y,_=rasterize(uv,len(rgb))
    weight=np.zeros(rgb.shape[:2])
    weight[y,x]=density[t]
    m=mask[:,:,:3 if i else 4].astype(float)
    m[:,:,-1]*=255/78
    label=m.argmax(-1)
    label[m.max(-1)<127]=len(names[i])-1
    label[weight==0]=-1
    return rgb,mask,weight,label

def mean(rgb,mask,weight,label,i):
    a=label>=0
    wi=weight[a]
    idx=label[a]
    denom=np.bincount(idx,weights=wi)
    def summary(data):
        groups=np.array([np.bincount(idx,weights=wi*x)/denom for x in data.T]).T
        return np.vstack([groups,np.average(groups,axis=0,weights=denom)])
    base=rgb[a]/255.
    dye=mask[a]/255.
    return np.stack([summary(rgb[a])]+[summary(255*apply(base,dye,r)) for r in ramps[i]['ramps'].values()],1)

for series in sys.argv[1:]:
    path=w/series
    doc,b=read_glb(path/'lods.glb')
    src,dest=path/'guarded',path/'balanced'
    shutil.copytree(src,dest,dirs_exist_ok=True)
    stats={}
    for i in (0,1):
        ref=mean(*pixels(doc,b,0,i,src),i)
        for level in [2,3]:
            prefix=f'lod{level}_p{i}'
            rgb,mask,wt,label=pixels(doc,b,level,i,src)
            orm,normal=[np.array(Image.open(src/f'{prefix}_{k}.png')) for k in ['mr','normal']]
            fields=np.dstack([srgb_to_linear(rgb/255.),orm,normal/127.5-1])
            for j,name in enumerate(names[i]):
                m=label==j
                sigma={'face':.35,'accent':.44,'hair':.84,'trousers':.92,'coat':.93}.get(name,.72)
                a=wt*m
                values=nd.gaussian_filter(fields*a[:,:,None],(sigma,sigma,0))[m]/nd.gaussian_filter(a,sigma)[m,None]
                col=255*linear_to_srgb(values[:,:3])
                col+=ref[j,0]-np.average(col,weights=wt[m],axis=0)
                rgb[m]=np.rint(col).clip(0,255)
                orm[m]=np.rint(values[:,3:6]).clip(0,255)
                v=values[:,6:9]
                normal[m]=np.rint(127.5*(1+v/np.linalg.norm(v,axis=1,keepdims=True)))
            actual=mean(rgb,mask,wt,label,i)
            err=100*abs(actual/ref-1)
            for k,name in enumerate(names[i]+[['body','head'][i]]):
                stats.setdefault(name,{'0':ref[k].tolist()})[str(level)]=dict(means=actual[k].tolist(),
                    max_channel_pct=float(err[k].max()),dye_pct=float(err[k,1:].max()))
                print(series,level,name,np.round(err[k].max(1),2),flush=True)
            pad=tuple(nd.distance_transform_edt(label==-1,return_distances=False,return_indices=True))
            for kind,data in [('basecolor',rgb),('mr',orm),('normal',normal),('mask',mask)]:
                Image.fromarray(data[pad]).save(dest/f'{prefix}_{kind}.png')
    (path/'means.json').write_text(json.dumps(stats,indent=2))
