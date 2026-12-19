"""Sample the exported ramp and the actual desktop mip chain at the lead's close framing."""
from colour_gate import rasterize, pixels, pose, eye, erode, stats
from regions import P,root,Glb,tri,data,parts,rv,work
from texels import sample
from tier_textures import apply,linear_to_srgb,srgb_to_linear,LUMA
import io,json,subprocess
import numpy as np
from PIL import Image
from functools import lru_cache

w=P/'work/s5'
out=P/'review/s5'
relative='worlds/mm6/models/mm6_pmn2.glb'

@lru_cache(None)
def asset(run):
    return Glb(w/run/relative)

@lru_cache(28)
def read(run,key,level=0):
    g=asset(run)
    image=next(im for im in g.json['images'] if im['name']=='pmn2_'+key)
    if 'bufferView' in image:
        v=g.json['bufferViews'][image['bufferView']]
        k=v.get('byteOffset',0)
        return np.array(Image.open(io.BytesIO(g.bin[k:k+v['byteLength']])))
    path=(w/run/relative).parent/image['uri']
    target=w/(path.stem+f'-{level}.rgba')
    size=subprocess.check_output([root/'build/game/openyamm_model_texture_cook','--preview',path,target,str(level)],text=True)
    x,y=map(int,size.split())
    a=np.fromfile(target,'u1').reshape(y,x,4)
    target.unlink()
    return a if key=='region_mask' else a[:,:,:3]

def ramp(run,tier):
    row=next(m for m in asset(run).json['materials'] if m['name']=='Mage_'+tier)
    stops=row['extras']['openyamm_region_ramps']
    # The renderer stores the ramp stops as sRGB8.
    return [dict(range=r['range'],colors=srgb_to_linear(np.rint(linear_to_srgb(np.array(r['colors']))*255)/255)) for r in stops]

def draw(run,tier,base,mask):
    return 255*apply(base/255,mask/255,ramp(run,tier))

def grain(y,mask):
    delta=y-.25*(np.roll(y,1,0)+np.roll(y,-1,0)+np.roll(y,1,1)+np.roll(y,-1,1))
    return float(100*delta[erode(mask)].std()/y[mask].mean())

def info(rgb,mask):
    y,*_,h,s=stats(rgb[mask])
    return dict(Y=y,hue=h,sat=round(s*.01,5),grain=round(grain(rgb@LUMA,mask),4))

def texel(run):
    im=read(run,'basecolor')
    f,_,valid=sample('body',len(im))
    tag=parts[np.load(work/'body_uv.npz')['which']][f]
    mask=np.array(Image.fromarray(read(run,'region_mask')[:,:,:3]).resize(im.shape[:2],Image.Resampling.BILINEAR))
    result={}
    for name in ['Mantle','Trousers','Pouch','Jerkin','Arm']:
        m=valid&(tag==name)
        for t in ('ABCD' if name in ['Mantle','Trousers','Pouch'] else 'A'):
            rgb=np.zeros_like(im,'f')
            rgb[m]=draw(run,t,im[m],mask[m])
            result[name+t]=info(rgb,m)
    return result

def layout(yaw):
    # Roughly 510 px tall. Work in a local crop of the 900 px shot.
    q=pose('Standing',0)
    a=np.deg2rad(yaw)
    direction=np.array([np.sin(a),-np.cos(a),0])
    x,y,z=((q-[0,0,eye]-direction*3.4)@np.array([[np.cos(a),np.sin(a),0],[0,0,1],-direction]).T).T
    focal=940
    W,H=330,600
    project=np.stack((W/2+x*focal/z,25-y*focal/z,-1/z),1)
    uv=data['uv']
    row,col,face,coords=rasterize(project[tri],tri,uv,W,H,True)
    # Footprint including foreshortening. Two samples along the longer axis.
    p=project[tri][:,:,:2]
    delta=np.linalg.pinv(p[:,1:]-p[:,:1])@(uv[:,1:]-uv[:,:1])
    _,sing,v=np.linalg.svd(delta)
    offset=.25*sing[face,0,None]*v[face,0]*[1,-1]
    lod=np.log2(np.maximum(sing[face,1],sing[face,0]*.5)*2048).clip(0,4)
    visible=np.full((H,W),'',dtype='U12')
    visible[row,col]=parts[face]
    return (row,col),coords,offset,lod,visible

def filtered(run,key,coords,offset,lod):
    # Interpolate colour in linear light and the other channels as data.
    base=key=='basecolor'
    mip=(lod-(0 if base else 1)).clip(0,4)
    data=np.zeros((len(coords),4 if key=='region_mask' else 3))
    for k in range(5):
        a=1-abs(mip-k)
        keep=a>0
        if not keep.any():continue
        src=read(run,key,k)
        if base:src=srgb_to_linear(src.astype('f')/255)
        for sign in (-1,1):
            data[keep]+=.5*a[keep,None]*pixels(src,coords[keep]+sign*offset[keep])
    return linear_to_srgb(data)*255 if base else data

def projected(run,tier,layout):
    index,coords,offset,lod,tags=layout
    rgb=draw(run,tier,*[filtered(run,n,coords,offset,lod) for n in ('basecolor','region_mask')])
    normal=filtered(run,'normal',coords,offset,lod)[:,:2]/127.5-1
    normal*=next(m['normalTexture']['scale'] for m in asset(run).json['materials'] if m['name']=='Mage_A')
    # Small-slope approximation for a partly sky-lit surface. Average two tangent orientations.
    image=np.zeros((*tags.shape,3))
    result={}
    for name in ['Mantle','Jerkin','Arm','Trousers','Pouch']:
        m=tags==name
        if name in ('Mantle','Jerkin'):
            _,x=np.indices(m.shape)
            m&=abs(x-165)<51
        image[index]=rgb
        values=info(image,m)
        values['pixels']=int(m.sum())
        slopes=[]
        for axis in (0,1):
            image[index]=rgb*(1+.26*normal[:,axis,None])
            slopes.append(grain(image@LUMA,m))
        values['lit_grain']=np.round(np.mean(slopes),4)
        result[name]=values
    return result

# Y' and four-neighbour grain from the lead's close shot. The HUD covers B's legs there.
reference={'A':{'Mantle':(85.2,2.6),'Jerkin':(63.2,2.4),'Trousers':(57.1,None),'Arm':(97.8,None)},
           'B':{'Mantle':(157.5,.7),'Jerkin':(55.5,None),'Arm':(98.8,None)},
           'C':{'Mantle':(151.5,1.3),'Jerkin':(44.8,2.9),'Trousers':(82.3,None),'Arm':(81.4,None)}}
def predict():
    near=np.array(Image.open(P/'review/ingame/after/02-near.png'))[:,:,:3]@LUMA
    pants=np.hstack([near[545:567,771:793],near[545:567,807:829]])
    reference['B']['Trousers']=(float(157.5*pants.mean()/near[426:443,770:830].mean()),None)
    output={}
    for tier,yaw in zip('ABC',[24,0,-24]):
        geo=layout(yaw)
        old,new=[projected(run,tier,geo) for run in ['before','cooked']]
        result={}
        for name,(mean,g) in reference[tier].items():
            x,y=old[name],new[name]
            prediction=mean*y['Y']/x['Y']
            grain5=np.sqrt(max(0,g*g+y['lit_grain']**2-x['lit_grain']**2)) if g else None
            result[name]=dict(old=x,new=y,game=mean,predicted=prediction,grain=g,predicted_grain=grain5)
            print(tier,name,round(mean,2),'->',round(prediction,2),'grain',g,'->',round(grain5,2) if g else '-',x,y,flush=True)
        output[tier]=result
    (out/'projection.json').write_text(json.dumps(output,indent=2))
def review_maps():
    # Keep the viewer GLBs intact. Only the inspection renders use the decoded desktop maps.
    from viewer_variants import bake
    for run,tiers in [('before','AC'),('cooked','ABCD')]:
        im=Image.fromarray(read(run,'basecolor'))
        mask=Image.fromarray(read(run,'region_mask'))
        for tier in tiers:
            rgb=bake(im,mask,ramp(run,tier))
            Image.fromarray(rgb).save(w/f'{run}_{tier}.png')
        Image.fromarray(read(run,'head_basecolor')).save(w/f'{run}_head.png')
        n=read(run,'normal').copy()
        scale=next(m['normalTexture']['scale'] for m in asset(run).json['materials'] if m['name']=='Mage_A')
        assert scale==3
        xy=scale*(n[:,:,:2]/127.5-1)
        n[:,:,:2]=np.rint((np.clip(xy,-1,1)+1)*127.5)
        n[:,:,2]=np.rint(127.5*(1+np.sqrt(np.clip(1-((n[:,:,:2]/127.5-1)**2).sum(2),0,1))))
        Image.fromarray(n).save(w/f'{run}_normal.png')

if __name__=='__main__':
    import sys
    sys.path.insert(0,str(P.parent/'mm7_m274_texpass_claude/scripts'))
    if 'maps' in sys.argv:
        review_maps()
        sys.exit(0)
    predict()
    results={k:texel(k) for k in ('base','test','cooked')}
    print(results['cooked'])
    (out/'texels.json').write_text(json.dumps(results,indent=2))
