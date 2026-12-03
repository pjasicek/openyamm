"""Transfer the installed per-LOD paint and tangent normals directly onto the three lower layouts."""
from common import *
from PIL import Image
from scipy import ndimage
import io
from merge_head_material import compact,append_accessor,accessor_array
g=Glb(ROOT/'work/near.glb');orig=Glb(BODY);doc=g.json
def tangent(xyz,uv):
    p=xyz[:,1:]-xyz[:,:1];d=uv[:,1:]-uv[:,:1];sgn=np.where(np.linalg.det(d)<0,-1.,1.)
    n=unit(np.cross(p[:,0],p[:,1]))
    t=unit((d[:,1,1,None]*p[:,0]-d[:,0,1,None]*p[:,1])*sgn[:,None])
    return np.stack((t,np.cross(n,t)*sgn[:,None],n),axis=-1)
def slots(mat):
    pbr=mat['pbrMetallicRoughness']
    return [pbr['baseColorTexture'],pbr['metallicRoughnessTexture'],mat['normalTexture'],mat['extras']['openyamm_region_mask']]
for l,size in [(1,896),(2,512),(3,256)]:
    pr=doc['meshes'][l]['primitives'][0];op=orig.json['meshes'][l]['primitives'][0];at=pr['attributes']
    idx=g.accessor(pr['indices']).astype(int).reshape(-1,3);uv0=g.accessor(at['TEXCOORD_0'])[idx]
    uv=np.load(ROOT/f'work/layout{l}.npy');fmap=np.full((size,size),-1,int);source=np.zeros((size,size,2),'f')
    for i,(a,b,c) in enumerate(uv*size):
        low=np.maximum(np.floor(np.min([a,b,c],axis=0)).astype(int),0)
        hi=np.minimum(np.ceil(np.max([a,b,c],axis=0)).astype(int),size)
        y,x=np.mgrid[low[1]:hi[1],low[0]:hi[0]];mat=np.column_stack([b-a,c-a])
        if abs(np.linalg.det(mat))<1e-10:continue
        st=np.stack([x+.5-a[0],y+.5-a[1]],axis=-1)@np.linalg.inv(mat).T
        use=(st.min(2)>=0)&(st.sum(2)<=1)
        iy,ix=y[use],x[use]; fmap[iy,ix]=i;source[iy,ix]=uv0[i,0]+st[use]@(uv0[i,1:]-uv0[i,0])
    inside=fmap>=0;near=ndimage.distance_transform_edt(~inside,return_distances=False,return_indices=True)
    coords=source[inside];xyz=g.accessor(at['POSITION'])[idx];rot=tangent(xyz,uv).transpose(0,2,1)@tangent(xyz,uv0)
    for k,(a,b) in enumerate(zip(slots(orig.json['materials'][op['material']]),slots(doc['materials'][pr['material']]))):
        img=orig.json['images'][orig.json['textures'][a['index']]['source']];bv=orig.json['bufferViews'][img['bufferView']]
        arr=np.asarray(Image.open(io.BytesIO(orig.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGBA' if k==3 else 'RGB'))
        h,w=arr.shape[:2];tc=[coords[:,1]*h-.5,coords[:,0]*w-.5]
        px=np.stack([ndimage.map_coordinates(chan.astype('f'),tc,order=1,mode='nearest') for chan in arr.transpose(2,0,1)],axis=1)
        if k==2:px=(unit(np.einsum('vij,vj->vi',rot[fmap[inside]],unit(px/127.5-1)))+1)*127.5
        arr=np.zeros((size,size,px.shape[-1]),'uint8');arr[inside]=np.clip(px.round(),0,255)
        buf=io.BytesIO();Image.fromarray(arr[tuple(near)]).save(buf,format='PNG');data=buf.getvalue()
        im=doc['images'][doc['textures'][b['index']]['source']];g.bin+=b'\0'*(-len(g.bin)%4)
        im['bufferView']=len(doc['bufferViews']);doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
    unique,inv=np.unique(np.column_stack([idx.ravel(),uv.reshape(-1,2).round(7)]),axis=0,return_inverse=True)
    for name,i in list(at.items()):
        if name=='TEXCOORD_0':at[name]=g.append_accessor(unique[:,1:],'VEC2')
        else:
            acc=doc['accessors'][i];vals=accessor_array(doc,g.bin,i)[unique[:,0].astype(int)]
            at[name]=append_accessor(doc,g.bin,vals,acc,34962)
    pr['indices']=append_accessor(doc,g.bin,inv.reshape(-1,1).astype('uint16'),dict(componentType=5123,type='SCALAR'),34963)
g.json,g.bin=compact(doc,g.bin);g.write(ROOT/'work/painted.glb')
