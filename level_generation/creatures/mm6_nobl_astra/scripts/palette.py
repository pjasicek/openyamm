"""Paired native colour samples and installed LOD0 texture measurements (sRGB)."""
from donors import *
import io,json,colorsys
Y=np.array([.2126,.7152,.0722],np.float32)
def linear(a):
    t=np.asarray(a,dtype='f')/255
    return np.where(t<=.04045,t/12.92,((t+.055)/1.055)**2.4)
def srgb(a):
    return 255*np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)
def hsv(rgb):
    return np.array(colorsys.rgb_to_hsv(*(rgb/255)))*[360,100,100]
def get_image(g,texture):
    record=g.json['images'][g.json['textures'][texture['index']]['source']]
    b=g.json['bufferViews'][record['bufferView']]
    j=b.get('byteOffset',0)
    return Image.open(io.BytesIO(g.bin[j:j+b['byteLength']]))
def apply_ramp(rgb,ramp):
    lo,hi=ramp['range']
    v=((linear(rgb)@Y-lo)/(hi-lo)).clip(0,1)*15
    values=np.asarray(ramp['colors'],'f')
    j=np.minimum(v.astype(int),14)
    return srgb(values[j]+(values[j+1]-values[j])*(v-j)[...,None])
def swatches():
    src=np.stack([np.asarray(Image.open(P.parent/f'mm6_nobl/native_variants/noblsta0_{k}.png').convert('RGB')) for k in range(777,780)],axis=2).astype(float)
    y,x=np.indices(src.shape[:2])
    a,b,c=src.transpose(2,3,0,1)
    olive=(abs(a[0]-a[1])<2)&(a[0]>a[2]+8)&(b[2]>b[0]+25)
    crimson=(a[0]>a[1]+15)&(b[2]>b[0]+15)
    belt=(abs(y-(.26*(x-114)+111))<3.4)&(x>112)&(x<163)&(abs(x-133)>6)
    jewel=(((x-137)**2+(y-105)**2<=8)|((x-138)**2+(y-83)**2<=3)|
           ((abs(x-137)-18)**2+(y-53)**2<=3))
    return [src[mask] for mask in [olive&(y<69)&(y>40),crimson&~jewel&(y>73)&(y<100),
             belt&(b[2]>b[0]+4),jewel&(b[2]>b[0]+4)]]
def installed():
    g=Glb(models/'mm6_nobl.glb')
    m=g.json['materials'][:3]
    base=np.array(get_image(g,m[0]['pbrMetallicRoughness']['baseColorTexture']))
    mask=np.array(get_image(g,m[0]['extras']['openyamm_region_mask']))
    prim=g.json['meshes'][0]['primitives'][0]
    idx=g.accessor(prim['indices']).astype(int).reshape(-1,3)
    v=g.accessor(prim['attributes']['POSITION'])[idx]@C.T*1000
    uv=g.accessor(prim['attributes']['TEXCOORD_0'])[idx]
    rng=np.random.default_rng(746)
    e,f=(v[:,1:]-v[:,:1]).transpose(1,0,2)
    area=np.linalg.norm(np.cross(e,f),axis=1)
    k=rng.choice(len(idx),size=700000,p=area/area.sum())
    r=rng.dirichlet([1,1,1],len(k))
    p=np.einsum('nk,nkj->nj',r,v[k])
    q=np.einsum('nk,nkj->nj',r,uv[k])%1
    def read(pic):
        return pic[tuple((q[:,::-1]*pic.shape[:2]).astype(int).T)]
    rgb=read(base).astype(float)
    w=read(mask)
    x,y,z=p.T
    x=abs(x)
    fixed=(w.max(1)==0)
    red,green,blue=rgb.T
    parts=dict(capelet=(w[:,0]>245)&(z>1270),cape=(w[:,0]>245)&(z<1030),tunic=(w[:,1]>245)&(z>1110),
         panel=(w[:,1]>245)&(z<900),sleeve=fixed&(x>210)&(x<315)&(z>1060)&(z<1240)&(abs(red-blue)<13),
         trousers=fixed&(z>650)&(z<780)&(x>130)&(x<187)&(abs(red-blue)<12)&(green<75),
         glove=fixed&(x>393)&(z<1150)&(red>1.3*blue)&(green<74),
         face=(z>1520)&(z<1630)&(y<-40)&(red>blue*1.35),hair=(z>1540)&(y>35)&(abs(red-blue)<26),
         greave=(z>200)&(z<490)&(y<0)&(blue>70)&(abs(red-blue)<25))
    result={}
    for name,pick in parts.items():
        data=rgb[pick]
        means=[data.mean(0)]
        if name in ['cape','capelet','tunic','panel']:
            means.extend(apply_ramp(data,t['extras']['openyamm_region_ramps'][int(name in ('tunic','panel'))]).mean(0) for t in m)
        print(name,len(data),np.round(means,1).tolist(),np.round(np.asarray(means)@Y,1))
        result[name]=np.asarray(means).tolist()
    (R/'s3/installed.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':
    for pix in swatches():
        print(len(pix),pix.mean(0).round(1),[hsv(v).round(1).tolist() for v in pix.mean(0)])
    installed()
