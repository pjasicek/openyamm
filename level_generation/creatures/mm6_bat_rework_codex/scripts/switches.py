"""Render cooked, culled triangles at the projection and hysteresis thresholds from engine/render/ModelLod.h."""
from common import *
from surface import *
from glb import Glb as Maps
from texlib import bilinear
from PIL import Image,ImageDraw
from ctypes import CDLL,c_int,c_void_p,c_bool
from functools import lru_cache
import subprocess,math,itertools
subprocess.run(['c++','-O2','-shared','-fPIC',P/'scripts/raster.cpp','-o',P/'work/raster.so'],check=True)
r=CDLL(str(P/'work/raster.so')).projectFaces
r.argtypes=[c_int,c_int]+[c_void_p]*5+[c_bool]
r.restype=None
folder=P/'review/switches';folder.mkdir(exist_ok=True)
def unit(x):return x/np.linalg.norm(x)
def render(mesh,pos,view,centre,diam,px,camera,sh=False):
    factor=3;size=math.ceil(px*1.1+4);pix=size*factor
    view=unit(np.array(view));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
    d=pos-centre;depth=camera-d@view
    scale=((px/diam)*np.ones(len(pos)) if sh else 700/depth)
    xy=np.stack((d@right,-d@up),axis=1)*scale[:,None]
    proj=np.ascontiguousarray(np.c_[(xy+size*.5)*factor,depth if not sh else np.ones(len(d))*50-d@view])
    ids=np.full((pix,pix),-1,'i');weights=np.zeros((pix,pix,2),'f');z=np.zeros((pix,pix),'f')
    tr=np.ascontiguousarray(mesh.tri,dtype='i')
    r(pix,len(tr),*[x.ctypes.data for x in (tr,proj,ids,weights,z)],False)
    covered=ids>=0;t=tr[ids[covered]]
    uv=mesh.uv[t[:,2]]+((mesh.uv[t[:,:2]]-mesh.uv[t[:,2],None])*weights[covered,:,None]).sum(1)
    return covered,uv,size
def rgba(mask,colors,size):
    pixels=np.zeros(mask.shape+(4,),dtype='u1');pixels[mask,:3]=colors;pixels[mask,3]=255
    return Image.fromarray(pixels).resize((size,size),Image.Resampling.LANCZOS)
def score(a,b):
    def decode(im):
        data=np.asarray(im).astype(float);al=data[...,3:]/255
        return al[...,0]>.5,data[...,:3]*al+np.array([120,120,128])*(1-al)
    ma,ca=decode(a);mb,cb=decode(b);u=ma|mb
    return [round(100*(ma^mb).sum()/u.sum(),3),round(abs(ca-cb)[u].mean(),3)]
def rgb(linear):
    return np.clip(np.round(255*np.where(linear<=.0031308,12.92*linear,1.055*np.maximum(0,linear)**(1/2.4)-.055)),0,255).astype('u1')
def linear(x):return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
def images(maps,level):
    mat=maps.doc['materials'][maps.doc['meshes'][level]['primitives'][0]['material']]
    def image(slot):return np.asarray(maps.image(maps.doc['textures'][slot['index']]['source']))
    return image(mat['pbrMetallicRoughness']['baseColorTexture']),image(mat['extras']['openyamm_region_mask'])
def paint(data,uv,ramps):
    base,mask=data;s=linear(bilinear(base,uv)/255);m=bilinear(mask,uv)/255
    lum=s@np.array([.2126,.7152,.0722])
    for i,reg in enumerate(ramps):
        ramp=np.asarray(reg['colors']);lo,hi=reg['range'];x=np.clip((lum-lo)/(hi-lo),0,1)*15
        colors=np.stack([np.interp(x,np.arange(16),col) for col in ramp.T],1)
        s=s*(1-m[:,i,None])+colors*m[:,i,None]
    return rgb(s)
results=[]
for version,source in [('before',OLD),('after',OUT)]:
    path=P/f'work/stage/roots/{version}/worlds/mm6/models/mm6_bat.glb'
    m=Model(Glb(path));ms=surfaces(m);maps=Maps(source)
    tiers=[m['extras']['openyamm_region_ramps'] for m in maps.doc['materials'][:3]]
    data=[images(maps,l) for l in range(4)]
    for phase in [0,.24,.49]:
        pose=palette(m,'Fly',phase);xyz=[a.skin(pose) for a in ms]
        # modelPoseBounds transforms the corners of each joint's influenced bind-space AABB.
        corners=[]
        for j,matrix in enumerate(pose):
            ix=((ms[0].j==j)&(ms[0].w>0)).any(1)
            if np.any(ix):
                v=ms[0].xyz[ix];box=np.array(list(itertools.product(*zip(v.min(0),v.max(0)))))
                corners.extend(box@matrix[:3,:3].T+matrix[:3,3])
        lo,hi=np.min(corners,0),np.max(corners,0);centre=(hi+lo)/2;diam=np.linalg.norm(hi-lo)
        for name,view in [('left',[.78,.16,.75]),('right',[-.78,.16,.75]),('belly',[-.25,-.85,.45])]:
            for level,down,up in [(1,450,550),(2,180,220),(3,72,88)]:
                for direction,px in [('down',down),('up',up)]:
                    dist=diam*(.5+700/px)
                    rendered=[render(ms[l],xyz[l],view,centre,diam,px,dist) for l in [level-1,level]]
                    for tier,ramps in enumerate(tiers):
                        frames=[rgba(mask,paint(data[l],uv,ramps),s) for (mask,uv,s),l in zip(rendered,[level-1,level])]
                        prefix=f'{version}-{phase:.2f}-{name}-{level}-{direction}-{"ABC"[tier]}'
                        row=dict(version=version,phase_s=phase,view=name,dir=view,centre=centre.tolist(),focal_px=700,
                            distance=dist,diameter=diam,projected_px=px,transition=direction,level=level,tier='ABC'[tier],scores=score(*frames))
                        if version=='after' or tier==0:
                            plate=Image.new('RGB',(frames[0].width*2,frames[0].height),(120,120,128))
                            for i,im in enumerate(frames):plate.paste(im,(i*im.width,0),im)
                            plate.save(folder/(prefix+'.png'));row['image']=prefix+'.png'
                        results.append(row)
        # Shadow cascade texel sizes are independent of camera pixels; evaluate four levels from the light.
        for level,texels in [(0,310),(1,220),(2,145),(3,48)]:
            view=[-.55,.85,.35];pairs=[]
            for l in range(level+1):
                cc,_,s=render(ms[l],xyz[l],view,centre,diam,texels,60,True)
                sh,_,_=render(ms[4+level],xyz[4+level],view,centre,diam,texels,60,True)
                cm=rgba(cc,[155,155,155],s);sm=rgba(sh,[155,155,155],s);pairs.append(score(cm,sm)[0])
                if version=='after':
                    diff=np.full((s,s,3),[48,48,48],'u1');a=np.asarray(cm)[:,:,3]>127;b=np.asarray(sm)[:,:,3]>127
                    diff[a&b]=155;diff[a&~b]=[85,180,235];diff[b&~a]=[255,92,55]
                    Image.fromarray(diff).save(folder/f'shadow-{phase:.2f}-{level}-colour{l}.png')
            results.append(dict(version=version,phase_s=phase,shadow_level=level,orthographic_texels=texels,light=view,colour_pair_outline=pairs))
save(P/'review/switches.json',results)
