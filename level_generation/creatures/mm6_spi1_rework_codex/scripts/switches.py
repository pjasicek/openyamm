"""Render cooked, culled triangles at the projection and hysteresis thresholds from engine/render/ModelLod.h."""
from common import *
from surface import *
from glb import Glb as Maps
from texlib import bilinear
from PIL import Image,ImageDraw
from ctypes import CDLL,c_int,c_void_p,c_bool
from functools import lru_cache
import subprocess,math,itertools,os
subprocess.run(['c++','-O2','-shared','-fPIC',P/'scripts/raster.cpp','-o',P/'work/raster.so'],check=True)
r=CDLL(str(P/'work/raster.so')).projectFaces
r.argtypes=[c_int,c_int]+[c_void_p]*5+[c_bool]
r.restype=None
folder=P/'review/switches';folder.mkdir(exist_ok=True)
def unit(x):return x/np.linalg.norm(x)
def render(mesh,pos,view,centre,diam,px,camera,sh=False):
    factor=2;size=math.ceil(px*1.1+4);pix=size*factor
    view=unit(np.array(view));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
    d=pos-centre;depth=camera-d@view
    scale=((px/diam)*np.ones(len(pos)) if sh else 700/depth)
    xy=np.stack((d@right,-d@up),axis=1)*scale[:,None]
    proj=np.ascontiguousarray(np.c_[(xy+size*.5)*factor,depth if not sh else np.ones(len(d))*50-d@view])
    ids=np.full((pix,pix),-1,'i');weights=np.zeros((pix,pix,2),'f');z=np.zeros((pix,pix),'f')
    tr=np.ascontiguousarray(mesh.tri,dtype='i')
    # Submit both orientations of a double-sided material to the same backface-culling raster.
    # Single-sided cooker output already contains its intentional reverse triangles.
    if mesh.two_sided:tr=np.ascontiguousarray(np.vstack([tr,tr[:,::-1]]))
    r(pix,len(tr),*[x.ctypes.data for x in (tr,proj,ids,weights,z)],False)
    covered=ids>=0;t=tr[ids[covered]]
    uv=mesh.uv[t[:,2]]+((mesh.uv[t[:,:2]]-mesh.uv[t[:,2],None])*weights[covered,:,None]).sum(1)
    if sh:return covered,None,size
    # Pixel footprint of the posed triangle, expressed in unscaled normalized UV.
    screen=proj[tr,:2]/factor
    u=mesh.uv[tr]
    dx1,dy1=(screen[:,1]-screen[:,0]).T
    dx2,dy2=(screen[:,2]-screen[:,0]).T
    det=dx1*dy2-dx2*dy1
    det=np.where(abs(det)>1e-14,det,1.)[:,None]
    u1,u2=u[:,1]-u[:,0],u[:,2]-u[:,0]
    sx=(dy2[:,None]*u1-dy1[:,None]*u2)/det
    sy=(dx1[:,None]*u2-dx2[:,None]*u1)/det
    footprint=np.maximum(np.linalg.norm(sx,axis=1),np.linalg.norm(sy,axis=1))
    return covered,(uv,footprint[ids[covered]]),size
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
@lru_cache(maxsize=12)
def cooked_chain(path):
    raw=P/'work/tmp/spider-switch.rgba'
    chain=[]
    while True:
        job=subprocess.run([REPO/'build/game/openyamm_model_texture_cook','--preview',path,raw,str(len(chain))],
            check=True,capture_output=True,text=True)
        w,h=map(int,job.stdout.split()[:2])
        chain.append(np.frombuffer(raw.read_bytes(),'u1').reshape(h,w,4))
        raw.unlink()
        if max(w,h)==1:return chain
def images(doc,level,folder):
    mat=doc['materials'][doc['meshes'][level]['primitives'][0]['material']]
    def chain(slot):
        return cooked_chain(folder/doc['images'][doc['textures'][slot['index']]['source']]['uri'])
    return chain(mat['pbrMetallicRoughness']['baseColorTexture']),chain(mat['extras']['openyamm_region_mask'])
def filtered(chain,coords):
    uv,footprint=coords
    level=np.clip(np.log2(np.maximum(footprint*chain[0].shape[0],1)),0,len(chain)-1)
    first=level.astype(int);weight=level-first
    out=np.zeros((len(uv),4))
    for k,data in enumerate(chain):
        ids=(first==k)|((first+1==k)&(weight>0))
        if not ids.any():continue
        color=bilinear(data,uv[ids]) if data.shape[0]>1 else data[0,0]
        out[ids]+=np.where(first[ids]==k,1-weight[ids],weight[ids])[:,None]*color
    return out/255
def paint(data,ramps):
    base,m=data
    s=linear(base[:,:3])
    lum=s@np.array([.2126,.7152,.0722])
    for i,reg in enumerate(ramps):
        ramp=np.asarray(reg['colors']);lo,hi=reg['range'];x=np.clip((lum-lo)/(hi-lo),0,1)*15
        colors=np.stack([np.interp(x,np.arange(16),col) for col in ramp.T],1)
        s=s*(1-m[:,i,None])+colors*m[:,i,None]
    return rgb(s)
if __name__!='__main__':
    versions=[]
else: versions=[('before',OLD),('after',OUT)]
results=[]
if versions and sys.argv[1:]==['after']:
    versions=[('after',OUT)]
    results=[x for x in json.loads((P/'review/switches.json').read_text()) if x['version']=='before']
for version,source in versions:
    path=P/f'work/stage/roots/{version}/worlds/mm6/models/mm6_spi1.glb'
    m=Model(Glb(path));ms=surfaces(m);maps=Maps(source)
    tiers=[m['extras']['openyamm_region_ramps'] for m in maps.doc['materials'][:3]]
    assert maps.doc['extensions']==m.glb.json['extensions']
    assert all(a['extras'].get('openyamm_region_ramps')==b['extras'].get('openyamm_region_ramps') for a,b in zip(maps.doc['materials'],m.glb.json['materials']) if 'extras' in a)
    data=[images(m.glb.json,l,path.parent) for l in range(4)]
    for clip,phase in [('Standing',0),('Walk2',.075),('Attack',.25),('Attack',.442),('Dead',0)]:
        pose=palette(m,clip,phase);xyz=[a.skin(pose) for a in ms]
        # modelPoseBounds transforms the corners of each joint's influenced bind-space AABB.
        corners=[]
        for j,matrix in enumerate(pose):
            ix=((ms[0].j==j)&(ms[0].w>0)).any(1)
            if np.any(ix):
                v=ms[0].xyz[ix];box=np.array(list(itertools.product(*zip(v.min(0),v.max(0)))))
                corners.extend(box@matrix[:3,:3].T+matrix[:3,3])
        lo,hi=np.min(corners,0),np.max(corners,0);centre=(hi+lo)/2;diam=np.linalg.norm(hi-lo)
        for name,view in [('front',[0,.12,1]),('quarter',[.78,.28,.75]),('side',[-1,.1,.05])]:
            for level,down,up in [(1,450,550),(2,180,220),(3,72,88)]:
                for direction,live_px in [('down',down),('up',up)]:
                    px=live_px*1.5 if clip=='Dead' else live_px
                    dist=diam*(.5+700/px)
                    rendered=[render(ms[l],xyz[l],view,centre,diam,px,dist) for l in [level-1,level]]
                    texels=[(filtered(data[l][0],uv),filtered(data[l][1],uv)) for (_,uv,_),l in zip(rendered,[level-1,level])]
                    for tier,ramps in enumerate(tiers):
                        frames=[rgba(mask,paint(samples,ramps),size) for (mask,_,size),samples in zip(rendered,texels)]
                        prefix=f'{version}-{clip}-{phase:.3f}-{name}-{level}-{direction}-{"ABC"[tier]}'
                        row=dict(version=version,clip=clip,phase_s=phase,view=name,dir=view,centre=centre.tolist(),focal_px=700,
                            distance=dist,distance_world=dist*json.loads((P/'review/tiers.json').read_text())[tier]['model_scale'],diameter=diam,projected_px=px,transition=direction,level=level,tier='ABC'[tier],scores=score(*frames))
                        if version=='after' or tier==0:
                            plate=Image.new('RGB',(frames[0].width*2,frames[0].height),(120,120,128))
                            for i,im in enumerate(frames):plate.paste(im,(i*im.width,0),im)
                            plate.save(folder/(prefix+'.png'));row['image']=prefix+'.png'
                        results.append(row)
        # Shadow cascade texel sizes are independent of camera pixels; evaluate four levels from the light.
        for level,texels in [(0,281.6),(1,230.4),(1,211.2),(2,172.8),(2,70.4),(3,57.6)]:
            view=[-.55,.85,.35];pairs=[]
            for l in range(level+1):
                cc,_,s=render(ms[l],xyz[l],view,centre,diam,texels,60,True)
                sh,_,_=render(ms[4+level],xyz[4+level],view,centre,diam,texels,60,True)
                cm=rgba(cc,[155,155,155],s);sm=rgba(sh,[155,155,155],s);pairs.append(score(cm,sm)[0])
                if version=='after':
                    diff=np.full((s,s,3),[48,48,48],'u1');a=np.asarray(cm)[:,:,3]>127;b=np.asarray(sm)[:,:,3]>127
                    diff[a&b]=155;diff[a&~b]=[85,180,235];diff[b&~a]=[255,92,55]
                    Image.fromarray(diff).save(folder/f'shadow-{clip}-{phase:.3f}-{level}-{texels:.1f}-colour{l}.png')
            results.append(dict(version=version,clip=clip,phase_s=phase,shadow_level=level,orthographic_texels=texels,light=view,colour_pair_outline=pairs))
if results:save(P/'review/switches.json',results)
