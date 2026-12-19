"""Resample the approved paint, region mask and tangent vectors onto the new near atlas; keep the prior far UVs."""
from common import *
from copy import deepcopy
from PIL import Image,ImageFilter
from scipy import ndimage
import io
sys.path.insert(0,str(ROOT.parents[2]/'tools'))
from merge_head_material import compact
g=Glb(BODY); old=Glb(BODY); doc=g.json
pr=doc['meshes'][0]['primitives'][0]; at=pr['attributes']
idx=g.accessor(pr['indices']).astype(int).reshape(-1,3)
uv0=g.accessor(at['TEXCOORD_0'])[idx]
uv=np.load(ROOT/'work/layout.npy')
size=2048
# For each destination texel store its original UV and triangle for tangent-space rotation.
src=np.zeros((size,size,2),np.float32); face=np.full((size,size),-1,np.int32)
for i,(a,b,c) in enumerate(uv*size):
    low=np.maximum(np.floor(np.min([a,b,c],axis=0)).astype(int),0)
    hi=np.minimum(np.ceil(np.max([a,b,c],axis=0)).astype(int),size)
    y,x=np.mgrid[low[1]:hi[1],low[0]:hi[0]]
    mat=np.column_stack((b-a,c-a))
    if abs(np.linalg.det(mat))<1e-10: continue
    st=(np.stack([x+.5-a[0],y+.5-a[1]],axis=-1))@np.linalg.inv(mat).T
    mask=(st.min(2)>=-1e-7)&(st.sum(2)<=1.0000001)
    iy,ix=y[mask],x[mask]
    face[iy,ix]=i
    src[iy,ix]=uv0[i,0]+st[mask]@(uv0[i,1:]-uv0[i,0])
inside=face>=0; fy,fx=np.nonzero(inside); tc=src[inside]; fi=face[inside]
near=ndimage.distance_transform_edt(~inside,return_distances=False,return_indices=True)
def sample(arr,uv):
    h,w,_=arr.shape
    xy=[uv[:,1]*h-.5,uv[:,0]*w-.5]
    return np.stack([ndimage.map_coordinates(chan.astype(np.float32),xy,order=1,mode='nearest') for chan in arr.transpose(2,0,1)],axis=1)
def frame(xyz,uv):
    dp=xyz[:,1:]-xyz[:,:1]; du=uv[:,1:]-uv[:,:1]
    normal=unit(np.cross(dp[:,0],dp[:,1]))
    det=np.linalg.det(du); sign=np.where(det<0,-1.,1.)
    tangent=unit((du[:,1,1,None]*dp[:,0]-du[:,0,1,None]*dp[:,1])*sign[:,None])
    return np.stack([tangent,np.cross(normal,tangent)*sign[:,None],normal],axis=2)
xyz=old.accessor(old.json['meshes'][0]['primitives'][0]['attributes']['POSITION'])[idx]
old_frame=frame(xyz,uv0); fresh_frame=frame(xyz,uv)
transform=fresh_frame.transpose(0,2,1)@old_frame
def write_image(image_id,im):
    buf=io.BytesIO(); im.save(buf,format='PNG'); data=buf.getvalue()
    g.bin+=b'\0'*(-len(g.bin)%4)
    doc['images'][image_id]['bufferView']=len(doc['bufferViews'])
    doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data))); g.bin+=data
def new_attribute(v,original):
    desc=doc['accessors'][original]
    if desc['componentType']==5126: return g.append_accessor(v,desc['type'])
    return integer(v,desc['type'],desc['componentType'])
def integer(v,typ,component):
    arr=np.ascontiguousarray(v,dtype={5121:'u1',5123:'<u2',5125:'<u4'}[component])
    assert np.array_equal(arr,v)
    g.bin+=b'\0'*(-len(g.bin)%4)
    ix=len(doc['bufferViews']); doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=arr.nbytes)); g.bin+=arr.tobytes()
    doc['accessors'].append(dict(bufferView=ix,componentType=component,type=typ,count=len(arr)))
    return len(doc['accessors'])-1
# LOD1's accepted geometry uses the old UV coordinates. Give it a dedicated half-size mip.
for i in range(3):
    mat=deepcopy(doc['materials'][i]); mat['name']+='_LOD1'
    doc['materials'].append(mat)
p1=doc['meshes'][1]['primitives'][0]; p1['material']=9
for item in p1['extensions']['KHR_materials_variants']['mappings']: item['material']+=9
for im_i in range(4):
    image=doc['images'][im_i]; bv=doc['bufferViews'][image['bufferView']]
    im=Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGB' if im_i!=3 else 'RGBA')
    doc['images'].append(deepcopy(image)); lod_im=len(doc['images'])-1
    # One channel at a time: resizing RGBA premultiplies by alpha, which is the mask's skin region.
    write_image(lod_im,Image.merge(im.mode,[ch.resize((1040,512),Image.Resampling.LANCZOS) for ch in im.split()]))
    tex_i=next(i for i,t in enumerate(doc['textures']) if t['source']==im_i)
    lod_t=len(doc['textures']); doc['textures'].append(dict(doc['textures'][tex_i],source=lod_im))
    for mat in doc['materials'][-3:]:
        for slot in [mat['pbrMetallicRoughness']['baseColorTexture'],mat['pbrMetallicRoughness']['metallicRoughnessTexture'],mat['normalTexture'],mat['extras']['openyamm_region_mask']]:
            if slot['index']==tex_i: slot['index']=lod_t
    pixels=sample(np.asarray(im),tc)
    if im_i==2:
        vec=unit(pixels/127.5-1)
        pixels=(unit(np.einsum('vij,vj->vi',transform[fi],vec))+1)*127.5
    if im_i==0:
        # The approved two 2K paint returns share the locked body/head UVs. Recover their subpixel luminance detail.
        for head,tag in [(False,'body'),(True,'head')]:
            sel=(tc[:,0]>.5)==head; local=tc[sel].copy(); local[:,0]=(local[:,0]*2080-(1056 if head else 0))/1024
            raw=Image.open(ROOT.parent/'mm6_fgt_claude/meshy'/('head_retexture_v1' if head else 'retexture_v1')/'texture_urls_0_base_color.png').convert('L')
            high=np.asarray(raw,dtype=float)-np.asarray(raw.filter(ImageFilter.GaussianBlur(1.25)),dtype=float)
            pixels[sel,:3]+=sample(high[:,:,None],local)*.45
    arr=np.zeros((size,size,pixels.shape[1]),np.uint8); arr[fy,fx]=np.clip(np.rint(pixels),0,255).astype('u1')
    im=Image.fromarray(arr[tuple(near)])
    write_image(im_i,im); doc['images'][im_i]['name']='fgt_'+['colour','metal_rough','normal','region'][im_i]+'_2k'
# Split only where a new texture seam needs distinct coordinates.
pairs=np.column_stack((idx.ravel(),uv.reshape(-1,2).round(7)))
unique,inv=np.unique(pairs,axis=0,return_inverse=True)
for k,i in list(at.items()): at[k]=g.append_accessor(unique[:,1:],'VEC2') if k=='TEXCOORD_0' else new_attribute(g.accessor(i)[unique[:,0].astype(int)],i)
pr['indices']=integer(inv.reshape(-1,1),'SCALAR',5123)
g.json,g.bin=compact(doc,g.bin); doc['buffers'][0]['byteLength']=len(g.bin)
g.write(ROOT/'work/painted.glb')
print('texel coverage',inside.mean(),'triangles',len(idx),'vertices',len(unique))
