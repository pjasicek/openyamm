"""Re-transfer head maps over the frozen unwrap. Keep the S6 balance outside the corrections."""
from jaw import P,W,Glb,src,sculpt,unit
from repaint_glb import digest,repack
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
import sys
sys.path[:0]=[str(P.parent/d) for d in ('lod_repair_claude/scripts','claude_shared')]
from transfer_textures import read_glb,transfer,unwrapped_uvs,floats,rasterize
from tier_textures import srgb_to_linear,linear_to_srgb

# Pigment stays on the original UV correspondence. At the fold, a fresh nearest-face
# lookup would project the nape onto the inner hair. Only normals need the new frame.
guide=W/'pigment7.glb'
repack(src/'work/transfer6.glb',guide)

def distance(level):
    chart=W/f'bake/lod{level}.npz'
    assert digest(chart)==digest(src/'work/balanced'/chart.name)
    data=np.load(chart)
    size=int(data['p1_size'])
    def bake(path,normal=False):
        doc,buf=read_glb(path)
        near,far=[doc['meshes'][i]['primitives'][1] for i in (0,level)]
        mat=doc['materials'][near['material']]
        if not normal:del mat['normalTexture']
        corners,uv=unwrapped_uvs(doc,buf,far,1,data)
        param=floats(doc,buf,far['attributes']['TEXCOORD_0'])[corners]
        maps,_=transfer(doc,buf,near,far,corners,uv,size,param_uv=param)
        return maps
    before=bake(src/'work/transfer6.glb',True)
    after=bake(guide)
    after['normal']=bake(W/'transfer7.glb',True)['normal']
    _,x,y,_=rasterize(data['p1_uv'],size)
    inside=np.zeros((size,size),bool)
    inside[y,x]=True
    pad=tuple(distance_transform_edt(~inside,return_indices=True,return_distances=False))
    def filtered(maps,kind):
        a=np.array(maps[kind],float)
        if kind=='mask':return a
        hair=np.asarray(maps['mask'])[:,:,1]>=128
        if kind=='normal':a=a/127.5-1
        if kind=='basecolor':a=srgb_to_linear(a/255)
        out=np.zeros_like(a)
        for group,sigma in [(hair,.82),(~hair,.38)]:
            use=inside&group
            band=(sigma,sigma,0)
            w=use[:,:,None].astype(float)
            out[use]=gaussian_filter(w*a,band)[use]/gaussian_filter(w,band)[use]
        if kind=='basecolor':return 255*linear_to_srgb(out)
        if kind=='normal':return 127.5*(unit(out)+1)
        return out
    for kind,im in after.items():
        name=f'lod{level}_p1_{kind}.png'
        base=np.array(Image.open(src/'work/balanced'/name))
        delta=np.rint(filtered(after,kind)-filtered(before,kind))[pad]
        updated=np.clip(base+delta,0,255).astype('uint8')
        assert np.array_equal(updated,updated[pad])
        print(name,np.count_nonzero((updated!=base).any(2)),flush=True)
        im.save(W/'bake'/name)
        Image.fromarray(updated).save(W/'balanced'/name)

for level in (2,3):distance(level)
guide.unlink()
target=P/'export/mm7_m322_astra.glb'
draft=W/'preview7.glb'
repack(src/'mm7_m322.glb',draft)
sculpt(Glb(draft)).write(draft)
draft.replace(target)
