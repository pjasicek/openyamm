"""Stage 6. Local colour correction in the frozen head atlas."""
from repaint_glb import P, w, Image, repack, digest, json, sys
import numpy as np
from scipy.ndimage import gaussian_filter, distance_transform_edt

source=w/'original_s5'
head='head_basecolor.png'

def correct():
    rgb=np.array(Image.open(source/'textures'/head))
    y,x=np.mgrid[290:390,675:785]
    # Coordinates along and across the mouth, in pixels of the rotated atlas.
    u=-.766*(x-735.5)-.643*(y-332)
    v= .643*(x-735.5)-.766*(y-332)
    # Stop on the skin side of the red border. Leave the bow and philtrum intact.
    edge=np.interp(u,[-46,-40,-35,-30,-24,-18,-12,-6,9,16,23,30,36,43],
                      [-5, -6,-7.5,-9,-11.5,-13.5,-15,-16,-16,-13,-10,-7,-4,-3])
    def fade(t):
        t=t.clip(0,1)
        return t*t*(3-2*t)
    # Match the warm skin on each side. Feather the light correction only, retaining the grain.
    left=np.interp(u,[-51,-46,-42,-37,-33,-25,-19,-13,-10,-6],[0,11,30,50,54,49,46,46,34,0])
    right=np.interp(u,[12,21,28,34,40,47,51],[0,6,9,12,16,6,0])
    left*=fade((v+21.8+1.4*fade((u+26)/13))/5.7)
    right*=fade((v+19)/10)
    paint=left[...,None]*[1,.77,.62]+right[...,None]*[1,.43,.12]
    delta=np.rint(gaussian_filter(paint,(1,1,0))*fade((edge-v)/2.1)[...,None])
    # Exclude mixed red edge texels too.
    delta[rgb[y,x,1].astype(int)-rgb[y,x,2]<=10]=0
    assert np.all((v<edge)&(v>-26)&((u<-4)|(u>10)) | (delta.max(2)==0))
    rgb[y,x]=np.clip(rgb[y,x]+delta,0,255)
    return Image.fromarray(rgb)

def distance(level):
    sys.path[:0]=[str(P.parent/d) for d in ('lod_repair_claude/scripts','claude_shared')]
    from transfer_textures import read_glb,transfer,unwrapped_uvs,floats,rasterize
    from tier_textures import srgb_to_linear,linear_to_srgb
    name=f'lod{level}_p1_basecolor.png'
    chart=w/f'bake/lod{level}.npz'
    assert digest(chart)==digest(source/'work/balanced'/chart.name)
    data=np.load(chart)
    size=int(data['p1_size'])
    def bake(path):
        doc,buf=read_glb(path)
        near,far=[doc['meshes'][i]['primitives'][1] for i in (0,level)]
        corners,uv=unwrapped_uvs(doc,buf,far,1,data)
        param=floats(doc,buf,far['attributes']['TEXCOORD_0'])[corners]
        maps,_=transfer(doc,buf,near,far,corners,uv,size,param_uv=param)
        return maps['basecolor']
    old=bake(source/'work/transfer5.glb')
    new=bake(w/'transfer6.glb')
    new.save(w/'bake'/name)
    # Carry only the local change through the S5 skin filter. Keep its global colour balance.
    _,x,y,_=rasterize(data['p1_uv'],size)
    inside=np.zeros((size,size),bool)
    inside[y,x]=True
    pad=tuple(distance_transform_edt(~inside,return_indices=True,return_distances=False))
    def filtered(im):
        linear=srgb_to_linear(np.asarray(im)[pad]/255.)
        return 255*linear_to_srgb(gaussian_filter(linear,(.38,.38,0)))
    rgb=np.array(Image.open(source/'work/balanced'/name))
    assert np.array_equal(rgb,rgb[pad])
    change=np.rint(filtered(new)-filtered(old))[pad]
    assert change.min()==0 and 0<np.any(change,axis=2).sum()<100
    Image.fromarray(np.clip(rgb+change,0,255).astype('uint8')).save(w/'balanced'/name)
    return 'work/balanced/'+name

def area(path):
    before=np.asarray(Image.open(source/path),int)
    diff=np.asarray(Image.open(P/path))-before
    y,x=np.nonzero(diff.any(axis=2))
    return dict(pixels=len(x),bounds_xy_inclusive=[int(i) for i in (x.min(),y.min(),x.max(),y.max())],
                peak_rgb=diff.max((0,1)).tolist())

if __name__=='__main__':
    old=source/'mm7_m322.glb'
    gate=json.loads((source/'review/s5/gate.json').read_text())
    assert digest(old)==gate['sha256']
    assert digest(P/'textures/ramps.json')==digest(source/'textures/ramps.json')
    correct().save(P/'textures'/head)
    for src,dst in [('lod0','lod0'),('transfer5','transfer6')]:
        info=repack(source/f'work/{src}.glb',w/f'{dst}.glb')
        assert info['changed']==[head]
    paths=['textures/'+head,distance(2),distance(3)]
    result=repack(old,P/'export/mm7_m322_astra.glb')
    assert result['changed']==[path.split('/')[-1] for path in paths]
    assert result['identical_accessors']==361 and result['images']==24
    result.update(clips=gate['clips'],triangles=gate['triangles'],areas={s:area(s) for s in paths})
    (P/'review/s6/gate.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['areas'])
