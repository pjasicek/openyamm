"""Use the approved ivory/eye/tooth paint classes to exclude both palette channels at near and far resolutions."""
from common import *
from PIL import Image
from scipy import ndimage
import io
from merge_head_material import compact
g=Glb(ROOT/'work/revised.glb');old=Glb(BODY)
def im(g,ti):
    i=g.json['textures'][ti]['source'];bv=g.json['bufferViews'][g.json['images'][i]['bufferView']]
    return np.asarray(Image.open(io.BytesIO(g.bin[bv['byteOffset']:bv['byteOffset']+bv['byteLength']])).convert('RGBA')).copy()
def replace(ti,arr):
    b=io.BytesIO();Image.fromarray(arr).save(b,format='PNG');data=b.getvalue()
    g.bin+=b'\0'*(-len(g.bin)%4);imgs=g.json['images'];i=g.json['textures'][ti]['source']
    imgs[i]['bufferView']=len(g.json['bufferViews']);g.json['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(data)));g.bin+=data
classes=[]
for tag in ('','head_'):
    classes.append(np.asarray(Image.open(C/'mm7_m178_claude/textures'/f'm178_{tag}material_classes.png')))
old_class=np.concatenate([classes[0],np.repeat(classes[0][:,-1:],16,1),np.repeat(classes[1][:,:1],16,1),classes[1]],axis=1)
assert old_class.shape==(1024,2080)
orig=old.json['meshes'][0]['primitives'][0];old_uv=old.accessor(orig['attributes']['TEXCOORD_0'])[old.accessor(orig['indices']).astype(int).reshape(-1,3)]
uv=np.load(ROOT/'work/layout.npy')
reports={}
for l in range(4):
    p=g.json['meshes'][l]['primitives'][0];m=g.json['materials'][p['material']]
    slot=m['extras']['openyamm_region_mask']['index'];mask=im(g,slot);h,w=mask.shape[:2];protected=np.zeros((h,w),bool)
    if l==0:
        cov=np.zeros((h,w),bool)
        original_normal=im(old,old.json['materials'][0]['normalTexture']['index'])[:,:,:3]
        normal_out=np.zeros((h,w,3),np.uint8)
        xyz=old.accessor(orig['attributes']['POSITION'])[old.accessor(orig['indices']).astype(int).reshape(-1,3)]
        dp=xyz[:,1:]-xyz[:,:1];n=unit(np.cross(dp[:,0],dp[:,1]))
        def frames(layout):
            du=layout[:,1:]-layout[:,:1];sign=np.where(np.linalg.det(du)<0,-1.,1.)
            tangent=unit((du[:,1,1,None]*dp[:,0]-du[:,0,1,None]*dp[:,1])*sign[:,None])
            return np.stack([tangent,-np.cross(n,tangent)*sign[:,None],n],axis=2)
        transform=frames(uv).transpose(0,2,1)@frames(old_uv)
        from scipy.ndimage import map_coordinates
        nh,nw=original_normal.shape[:2]
        for i,(a,b,c) in enumerate(uv*[w,h]):
            low=np.maximum(np.floor(np.min([a,b,c],axis=0)).astype(int),0);hi=np.minimum(np.ceil(np.max([a,b,c],axis=0)).astype(int),[w,h])
            yy,xx=np.mgrid[low[1]:hi[1],low[0]:hi[0]];mat=np.column_stack([b-a,c-a])
            if abs(np.linalg.det(mat))<1e-10:continue
            st=np.stack([xx+.5-a[0],yy+.5-a[1]],axis=-1)@np.linalg.inv(mat).T
            use=(st.min(2)>=0)&(st.sum(2)<=1)
            xy=((old_uv[i,0]+st[use]@(old_uv[i,1:]-old_uv[i,0]))*[2080,1024]).astype(int).clip([0,0],[2079,1023])
            tc=old_uv[i,0]+st[use]@(old_uv[i,1:]-old_uv[i,0])
            co=[tc[:,1]*nh-.5,tc[:,0]*nw-.5]
            # Bilinear lookups on four local pixels avoid cloning the whole atlas per triangle.
            q=np.stack(co,axis=1);q0=np.floor(q).astype(int);dq=q-q0
            samples=0
            for dy in (0,1):
                for dx in (0,1):
                    pixels=original_normal[(q0[:,0]+dy).clip(0,nh-1),(q0[:,1]+dx).clip(0,nw-1)]
                    samples=samples+pixels*((dq[:,0] if dy else 1-dq[:,0])*(dq[:,1] if dx else 1-dq[:,1]))[:,None]
            nr=unit((samples/127.5-1)@transform[i].T)
            normal_out[yy[use],xx[use]]=((nr+1)*127.5).round().clip(0,255).astype('u1')
            protected[yy[use],xx[use]]=np.isin(old_class[xy[:,1],xy[:,0]],[4,5,6]);cov[yy[use],xx[use]]=True
        nearest=ndimage.distance_transform_edt(~cov,return_distances=False,return_indices=True);protected=protected[tuple(nearest)]
        replace(m['normalTexture']['index'],normal_out[tuple(nearest)])
    elif l==1:
        protected=np.isin(np.asarray(Image.fromarray(old_class).resize((w,h),Image.Resampling.NEAREST)),[4,5,6])
    else:
        # The far paints already carry the projected mask. Protect unambiguous bright bone and eye mip interiors.
        color=im(g,m['pbrMetallicRoughness']['baseColorTexture']['index'])[:,:,:3].astype(float)/255
        sat=(color.max(2)-color.min(2))/np.maximum(color.max(2),1e-6)
        protected=(color.min(2)>.48)&(sat<.27)
        protected|=(color[:,:,0]>.64)&(color[:,:,1]>.55)&(color[:,:,2]<color[:,:,1]*.43)
    prior=mask[:,:,:2].copy();mask[protected,:2]=0
    reports[l]=dict(protected_texels=int(protected.sum()),altered=int(np.any(prior!=mask[:,:,:2],axis=2).sum()),max_after=int(mask[protected,:2].max(initial=0)))
    replace(slot,mask)
g.json,g.bin=compact(g.json,g.bin);g.write(ROOT/'work/finished.glb');save(ROOT/'review/protected-classes.json',reports)
