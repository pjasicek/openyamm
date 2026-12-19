"""Felt and worn suede in bind-space millimetres. Keep all geometry and the Stage 3 pigments."""
import colorsys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from pigment import collar_wool, distance, gauss, noise, smooth
from regions import P, parts, rv, tex, work
from texels import sample
from tier_textures import linear_to_srgb

def dyes(cfg,levels,out):
    # Split the existing coverage. The shaded trousers need a different response for each dye.
    mask=np.array(Image.open(tex/'pmn2_region_mask.png'))
    f,_,_=sample('body',len(mask))
    trousers=parts[np.load(work/'body_uv.npz')['which']][f]=='Trousers'
    mask[trousers,1]=mask[trousers,0]
    mask[trousers,0]=0
    Image.fromarray(mask).save(out/'pmn2_region_mask.png')
    entry=cfg['materials'][0]
    entry.update(mask=str(out/'pmn2_region_mask.png'),regions=['wool','trousers'])
    for tier,row in levels['cloth'].items():
        rgb=np.array(colorsys.hsv_to_rgb(row['hue']/360,row['saturation'],1))
        ramps=[]
        for tag,neutral in [('mantle',154),('trousers',166)]:
            # Slope through the neutral point keeps the pile visible under the dye.
            limits=[.08,.72]
            y=linear_to_srgb(np.linspace(*limits,16))*255/neutral
            shade=np.clip(y,.65,1.34)
            stops=shade[:,None]*row[tag]*rgb/(255*(rgb@rv.LUMA))
            stops/=np.maximum(1,stops.max(1))[:,None]
            ramps.append(dict(range=limits,colors=rv.srgb_to_linear(stops).round(7).tolist()))
        entry['ramps'][tier]=ramps

def grain(x,y,z):
    # Irregular clumps, crossing tufts and isolated raised tips. No repeat in UV space.
    lump=noise(x,y,z,4.4)
    tuft=noise(.68*x+.73*z,y,(-.73*x+.68*z)*.35,1.85)
    nub=np.maximum(0,noise(x,y,z,3.35)-.46)**1.4
    nap=.75*lump+.56*tuft+.53*nub+.31*noise(x,y,z,2.4)
    return np.clip((nap-nap.mean())/nap.std(),-2.45,2.65)

def surface(rgb,normal,levels):
    f,xyz,inside=sample('body',len(rgb))
    tags=parts[np.load(work/'body_uv.npz')['which']][f]
    relief=np.zeros_like(f,'f')
    for wool,group in ((True,['Mantle','Collar','Lining','Hem','Pouch','Trousers']),
                       (False,['Jerkin','Skirt','Welt'])):
        select=inside&np.isin(tags,group)
        x,y,z=xyz[select].T
        tag=tags[select]
        base=rgb[select].astype('f')
        nap=grain(x,y,z)
        if wool:
            base[tag=='Trousers']*=166/135
            # Feather into the undyed base at the shared neck ring.
            weight=np.ones_like(z)
            collar=tag=='Collar'
            weight[collar]=collar_wool(x[collar],y[collar],z[collar])
            mottle=.06*np.tanh(1.7*noise(x,y,z,39))
            change=weight*(levels['wool_grain']*nap+mottle)
            relief[select]=weight*nap*levels['wool_relief']
        else:
            edge=distance('skirt',x,y,z,24)
            rub=gauss(edge/14)+gauss((z-1081+8*np.sin(x*.021))/29)+(tag=='Welt')*.75
            wear=np.maximum(0,noise(x*.52,y,z,3.8)+.3)*rub
            raised=np.clip((base@rv.LUMA-64)/12,-1,1)
            change=levels['suede_grain']*nap+.18*wear+.035*raised
            change-=np.average(change,weights=base@rv.LUMA)
            relief[select]=(nap-.45*wear)*levels['suede_relief']
        rgb[select]=np.rint(base*(1+change[:,None])).clip(0,255)
    # Differentiate the height in tangent space, +v down the image. Skip empty chart edges.
    height=relief.reshape(len(normal),2,len(normal),2).mean((1,3))
    dy,dx=np.gradient(height)
    ok=nd.binary_erosion(height!=0)
    vec=normal[ok]/127.5-1
    vec[:,0]-=dx[ok]
    vec[:,1]+=dy[ok]
    vec/=np.linalg.norm(vec,axis=1)[:,None]
    normal[ok]=np.rint((vec+1)*127.5)
    _,_,valid=sample('body',len(normal))
    pad=nd.distance_transform_edt(~valid,return_distances=False,return_indices=True)
    return normal[tuple(pad)]
