"""Reproject the shipped MM7 maps into the new UVs, preserving the game's per-tier material contract."""
from common import *
import copy
from scipy.spatial import cKDTree
from mesh import hand_components
from transfer_textures import closest_on_triangles
from PIL import Image
from scipy.ndimage import distance_transform_edt
from transfer_textures import rasterize,material_maps,image,sample,frame
from merge_head_material import compact,add_image
from build_actor_lods import append_accessor

def accessor(g,v,kind,ctype):
    v=np.ascontiguousarray(v,{5123:np.uint16,5126:np.float32}[ctype])
    meta={'componentType':ctype,'type':kind,'count':len(v),'min':v.min(0).reshape(-1).tolist(),'max':v.max(0).reshape(-1).tolist()}
    return append_accessor(g.json,g.bin,meta,v.tobytes())

def pictures(g,mat,data,uv,size,lod):
    source={k:image(g.json,g.bin,i) for k,i in material_maps(mat).items()}
    tris=data['tri'];old_uv=data['uv'][tris];xyz=data['pos'][tris];vn=data['normal'][tris]
    fi,x,y,bary=rasterize(uv,size);cov=np.zeros((size,size),bool);cov[y,x]=1
    nearest=distance_transform_edt(~cov,return_distances=False,return_indices=True)
    original=Glb(OLD);op,orig,orig_tri=primitive(original,lod)
    old_tex=original.accessor(op['attributes']['TEXCOORD_0'])
    hand_sources={}
    for side,sel in hand_components(orig,orig_tri).items():
        hand_tri=orig_tri[sel]
        hand_sources[side]=(hand_tri,cKDTree(orig[hand_tri].mean(1)))
    colors={k:np.zeros((size,size,3),np.uint8) for k in source}
    for lo in range(0,len(fi),30000):
        sl=slice(lo,lo+30000);i=fi[sl];b=bary[sl];tex=np.einsum('nk,nkd->nd',b,old_uv[i])
        # The old fingers have many UV seams. Project each texel onto one original skin triangle.
        # Interpolating three independently selected islands would paint bracer and skirt pixels on the fist.
        for side,(hand_tri,tree) in hand_sources.items():
            hand=data['hand'][i] & ((xyz[i,0,0]<0)==(side=='R'))
            if not hand.any():continue
            pts=np.einsum('nk,nkd->nd',b[hand],xyz[i[hand]])
            _,near=tree.query(pts,k=min(8,len(hand_tri)))
            ids=hand_tri[near];v=orig[ids]
            dist,weights=closest_on_triangles(pts,v[:,:,0],v[:,:,1],v[:,:,2])
            best=dist.argmin(1);row=np.arange(len(pts))
            tex[hand]=np.einsum('nk,nkd->nd',weights[row,best],old_tex[ids[row,best]])
        for kind,src in source.items():
            color=sample(src,tex,nearest=kind=='mask')
            if kind=='normal':
                normals=normalize(np.einsum('nk,nkd->nd',b,vn[i]))
                e1,e2=xyz[i,1]-xyz[i,0],xyz[i,2]-xyz[i,0]
                def tbn(u):
                    t,bt=frame(e1,e2,u[i,1]-u[i,0],u[i,2]-u[i,0],normals)
                    return np.stack([t,-bt,normals],-1)
                vec=color/127.5-1
                vec[:,2]=np.sqrt(np.maximum(0,1-(vec[:,:2]**2).sum(1)))
                normal=np.einsum('nij,nj->ni',tbn(old_uv),vec)
                mapped=np.linalg.solve(tbn(uv)+np.eye(3)*1e-10,normal[...,None])[...,0]
                color=normalize(mapped)*127.5+127.5
                color[data['hand'][i]]=[128,128,255]
            if kind=='mask':color[data['hand'][i]]=0
            colors[kind][y[sl],x[sl]]=np.rint(color).clip(0,255)
    return {k:Image.fromarray(v[tuple(nearest)]) for k,v in colors.items()}

def build():
    g=Glb(OLD);doc=g.json
    for lod,size in enumerate((2048,1024,512,256)):
        data=np.load(P/f'work/mesh{lod}.npz');uv=np.load(P/f'work/uv{lod}.npy').astype('f4')
        tri=data['tri']
        # Retain split vertex normals while deduplicating only identical UV corners.
        unique,inv=np.unique(np.column_stack([tri.ravel(),uv.reshape(-1,2)]),axis=0,return_inverse=True)
        ix=unique[:,0].astype(int)
        attrs={k:accessor(g,data[n][ix],'VEC3',5126) for k,n in [('POSITION','pos'),('NORMAL','normal')]}
        attrs['TEXCOORD_0']=accessor(g,unique[:,1:],'VEC2',5126)
        for k in range(data['w'].shape[1]//4):
            for name,key,ctype in [('JOINTS','j',5123),('WEIGHTS','w',5126)]:
                attrs[f'{name}_{k}']=accessor(g,data[key][ix,4*k:4*k+4],'VEC4',ctype)
        indices=accessor(g,inv.ravel(),'SCALAR',5123)
        p=doc['meshes'][lod]['primitives'][0];p['indices']=indices;p['attributes']=attrs
        sp=doc['meshes'][lod+4]['primitives'][0];sp['indices']=indices;sp['attributes']=dict(attrs)
        if lod:
            sp['attributes']['POSITION']=accessor(g,(data['pos']-data['normal']*(.001*lod))[ix],'VEC3',5126)
        oldmat=doc['materials'][p['material']]
        imgs=pictures(g,oldmat,data,uv,size,lod)
        table={k:add_image(doc,g.bin,v,f'm190_lod{lod}_{k}',0) for k,v in imgs.items()}
        for mapping in p['extensions']['KHR_materials_variants']['mappings']:
            v=mapping['variants'][0];mat=copy.deepcopy(doc['materials'][mapping['material']])
            mat['name']=f'Dwarf_{chr(65+v)}_atlas{lod}'
            mat['pbrMetallicRoughness']['baseColorTexture']['index']=table['basecolor']
            mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']=table['mr']
            mat['normalTexture']['index']=table['normal'];mat['extras']['openyamm_region_mask']['index']=table['mask']
            # The shipped AO uses the same packed map as specular/roughness when present.
            if 'occlusionTexture' in mat:mat['occlusionTexture']['index']=table['mr']
            mapping['material']=len(doc['materials']);doc['materials'].append(mat)
            if not v:p['material']=mapping['material']
        sp['material']=p['material']
        if 'extensions' in sp:sp['extensions']=copy.deepcopy(p['extensions'])
        print('baked LOD',lod,size,len(tri),flush=True)
    g.json,g.bin=compact(doc,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(P/'work/body.glb')
if __name__=='__main__':build()
