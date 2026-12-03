"""Store the first mip of the independent middle-distance paint. Keep tangent normals and colour space correct."""
from pathlib import Path
import numpy as np,json
from PIL import Image
from glb import Glb,png
P=Path(__file__).resolve().parents[1];src=P/'export/mm6_hrp.glb';g=Glb(src);d=g.doc
def maps(level):
    result={}
    for pr in d['meshes'][level]['primitives']:
        mids={pr['material'],*[entry['material'] for entry in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[])]}
        for mi in mids:
            m=d['materials'][mi];p=m['pbrMetallicRoughness']
            for tex,kind in [(p.get('baseColorTexture'),'color'),(m.get('normalTexture'),'normal'),(p.get('metallicRoughnessTexture'),'data'),(m.get('extras',{}).get('openyamm_region_mask'),'mask')]:
                if tex:result[d['textures'][tex['index']]['source']]=kind
    return result
mid=maps(1);assert len(mid)==11 and all(not (set(mid)&maps(l).keys()) for l in (0,2,3))
done=0
for index,kind in mid.items():
    img=g.image(index).convert('RGB');w,h=img.size
    if w==512 and h==512:continue
    assert (w,h)==(1024,1024)
    a=np.asarray(img,dtype='f4')/255
    if kind=='color':a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
    if kind=='normal':a=2*a-1
    aa=a.reshape(512,2,512,2,3).mean(axis=(1,3))
    if kind=='color':aa=np.where(aa<.0031308,12.92*aa,1.055*aa**(1/2.4)-.055)
    if kind=='normal':aa=(aa/np.maximum(np.linalg.norm(aa,axis=2,keepdims=True),1.e-10)+1)/2
    g.set_image(index,png(Image.fromarray(np.rint(np.clip(aa,0,1)*255).astype('u1'))));done+=1
if done:g.save(src)
print(json.dumps(dict(independent_mid_maps=len(mid),size=512,resized=done)))
