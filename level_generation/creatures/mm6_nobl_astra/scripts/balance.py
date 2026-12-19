"""Transfer material IDs by the same surface correspondence as colour. Match linear-light area means."""
import io, json, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import transfer_textures as tt
from palette import P,Y,linear,srgb,apply_ramp
from texels import sample

materials=dict(cape=['Cape','Lining'],capelet=['Mantle'],panel=['Panel'],tunic=['Tunic'],
    belt=['Sash'],gems=['Gem'],cord=['Cord'],gold=['Gold'],inlay=['Inlay'],steel=['Steel'],
    gloves=['Hand','Cuff'],sleeve=['Sleeve'],trousers=['Trousers'],shoe=['Shoe','Sole','Boot'],
    leather=['Belt','Scabbard'],stock=['Stock'],face=['Face','Neck','Lip'],hair=['Hair'],
    moustache=['Moustache'],collar=['Collar'],eyes=['Eye','Iris','Pupil','Brow','Lash'])
channels=dict(cape=0,capelet=0,panel=1,tunic=1,belt=2,gems=3)
ramps=json.loads((P/'textures/ramps.json').read_text())
def classify(part,size):
    f,xyz,inside=sample(part,size)
    a=np.load(P/f'work/{part}_uv.npz')
    labels=np.zeros(len(a['tags']),np.uint8)
    for i,group in enumerate(materials.values(),1):labels[np.isin(a['tags'],group)]=i
    code=labels[f]
    if part=='body':
        gold,gloves=[list(materials).index(k)+1 for k in ('gold','gloves')]
        code[(code==gold)&(abs(xyz[:,:,0])>220)&(xyz[:,:,2]>965)]=gloves
    return code,area_weights(f,inside,a['positions'])

def area_weights(index,cover,tri):
    a,b,c=tri.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    count=np.bincount(index[cover],minlength=len(area))
    return (area/np.maximum(count,1))[index]*cover

def project(doc, binary, pr, far, index, data, codes):
    # Reuse the production UV correspondence. Only request the central sample of the 4x4 bake.
    corners, uv = tt.unwrapped_uvs(doc,binary,far,index,data)
    param = tt.floats(doc,binary,far['attributes']['TEXCOORD_0'])[corners]
    size = int(data[f'p{index}_size'])
    index_at,x,y,_ = tt.rasterize(uv,size)
    inside = np.zeros((size,size),bool)
    inside[y,x] = True
    buf = io.BytesIO()
    Image.fromarray(codes).save(buf,format='PNG')
    blob = buf.getvalue()
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(binary),byteLength=len(blob)))
    doc['images'].append(dict(bufferView=len(doc['bufferViews'])-1))
    doc['textures'].append(dict(source=len(doc['images'])-1))
    doc['materials'].append(dict(extras=dict(openyamm_region_mask=dict(index=len(doc['textures'])-1))))
    ss = tt.SUPERSAMPLE
    try:
        tt.SUPERSAMPLE = 1
        pics,_ = tt.transfer(doc,binary+blob,pr,far,corners,uv-.5/(ss*size),size,
                             material_index=len(doc['materials'])-1,param_uv=param)
    finally:
        tt.SUPERSAMPLE = ss
    face=np.zeros(inside.shape,int)
    face[y,x]=index_at
    tri=tt.floats(doc,binary,far['attributes']['POSITION'])[corners]
    return np.asarray(pics['mask'])[:,:,0],area_weights(face,inside,tri)


def fields(code,weight,mask):
    # Exclude partially covered edges from the pure region means.
    fixed=mask.max(2)==0
    for i,k in enumerate(materials,1):
        m=(code==i)&(weight>0)
        if k in channels:
            j=channels[k]
            if j in (2,3):m=(weight>0)
            m&=mask[:,:,j]==255
        else:m&=fixed
        if m.any():yield k,m

def measure(rgb,w,k):
    def mean(v):return np.average(linear(v),axis=0,weights=w)
    if k in channels:return np.array([mean(apply_ramp(rgb,r[channels[k]])) for r in ramps])
    return mean(rgb)

def match_gems(rgb,w,ref):
    # Only a handful of texels reach the far buckle. Fit their quantized values to all three ramps.
    def error():
        result=measure(rgb,w,'gems')
        return max(np.max(abs(srgb(result)/srgb(ref)-1)),np.max(abs((result@Y)/(ref@Y)-1)))
    for _ in range(3):
        for j in np.argsort(-w):
            prev=rgb[j].copy()
            best,chosen=error(),prev
            for step in range(-18,19):
                rgb[j]=(prev.astype(int)+step).clip(0,255)
                loss=error()
                if loss<best:best,chosen=loss,rgb[j].copy()
            rgb[j]=chosen
    return rgb

def balance(folder,step):
    source=folder/f'bake_{step}'
    dest=folder/f'filtered_{step}'
    shutil.copytree(source,dest,dirs_exist_ok=True)
    doc,binary=tt.read_glb(folder/(step+'.built.glb'))
    mesh=doc['meshes'][0]
    stats={}
    for i,part in enumerate(('body','head')):
        lod0=mesh['primitives'][i]
        rgb=np.array(Image.open(P/f'textures/{part}_basecolor.png'))
        code,weight=classify(part,len(rgb))
        mask=np.zeros((*code.shape,4),'uint8') if i else np.array(Image.open(P/'textures/body_mask.png'))
        near={k:measure(rgb[m],weight[m],k) for k,m in fields(code,weight,mask)}
        stats[part]={}
        for level in (2,3):
            prefix=f'lod{level}_p{i}'
            far=doc['meshes'][mesh['extras']['openyamm_lods'][level-1]]['primitives'][i]
            data=dict(np.load(source/f'lod{level}.npz'))
            ids,area=project(doc,binary,lod0,far,i,data,code)
            base=np.array(Image.open(dest/f'{prefix}_basecolor.png'))
            mask=np.zeros((*ids.shape,4),'uint8') if i else np.array(Image.open(dest/f'{prefix}_mask.png'))
            groups=dict(fields(ids,area,mask))
            record=stats[part][level]={}
            for k,ref in near.items():
                assert k in groups,(level,part,k)
                m=groups[k]
                pixels=linear(base[m])
                if k in channels:
                    for _ in range(5):
                        actual=measure(srgb(pixels),area[m],k)
                        pixels*=np.median((ref@Y)/(actual@Y))
                else:pixels*=ref/measure(base[m],area[m],k)
                base[m]=np.rint(srgb(pixels)).clip(0,255)
                if k=='gems' and level==3:base[m]=match_gems(base[m],area[m],ref)
                actual=measure(base[m],area[m],k)
                err=float(np.max(abs((actual@Y)/(ref@Y)-1)))
                colour=float(np.max(abs(srgb(actual)/srgb(ref)-1)))
                record[k]=dict(texels=int(m.sum()),near=srgb(ref).round(2).tolist(),far=srgb(actual).round(2).tolist(),
                               linear_Y_error=err,sRGB_error=colour)
                print(prefix,k,int(m.sum()),round(err*100,2),round(colour*100,2),flush=True)
            iy,ix=nd.distance_transform_edt(area==0,return_indices=True,return_distances=False)
            Image.fromarray(base[iy,ix]).save(dest/f'{prefix}_basecolor.png')
    (P/'review/lods/means.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert all(max(v['linear_Y_error'],v['sRGB_error'])<.03 for sets in stats.values() for lod in sets.values() for v in lod.values())
    return dest
