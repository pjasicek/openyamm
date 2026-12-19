"""Look development from the exported vertices, normals, textures, attachments and material variants."""
from palette import *
from photos import sheet,background,unit,ImageDraw,ImageFont
from review import label
from functools import lru_cache
import ctypes
draw=ctypes.CDLL(str(W/'studio.so')).studio
draw.argtypes=[ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p]+[ctypes.c_int,ctypes.c_void_p]*3
draw.restype=None
@lru_cache(4)
def source_model(name):
    file=W/f'{name}.glb' if name.startswith('candidate') else models/f'mm6_{name}.glb'
    if name.startswith('candidate') and '--export' in sys.argv:
        file = P/'export'/('mm6_nobl_sword_astra.glb' if 'sword' in name else P.name+'.glb')
    if name.startswith('export'):
        level=int(name[-1])
        stem='mm6_nobl_sword_astra' if 'sword' in name else P.name
        g=Glb(P/'export'/f'{stem}.glb')
        g.json['meshes'][0]=dict(g.json['meshes'][level],name=stem)
        return Model(g)
    return Model(Glb(file))
@lru_cache(10)
def maps(name,material):
    g=source_model(name).glb
    mat=g.json['materials'][material]
    pbr=mat['pbrMetallicRoughness']
    def tex(key):return np.array(get_image(g,key).convert('RGB'))
    base=tex(pbr['baseColorTexture'])
    e=mat.get('extras',{})
    if 'openyamm_region_mask' in e:
        mask=get_image(g,e['openyamm_region_mask']).convert('RGBA')
        for r,channel in zip(e['openyamm_region_ramps'],mask.split()):
            w=np.array(channel.resize(base.shape[:2]))
            m=w>0
            src=base[m]
            base[m]=np.clip(src+(apply_ramp(src,r)-src)*(w[m,None]/255)+.5,0,255)
    normal=tex(mat['normalTexture'])
    orm=tex(pbr['metallicRoughnessTexture'])
    if not e.get('openyamm_specular_mask'):orm[:,:,0]=0
    return base,normal,orm

def scene(name='candidate',tier=0,clip='Standing',time=0):
    m=source_model(name)
    world=m.world(m.sample(clip,time) if clip and m.clips else {})
    def objects(m,name,world):
        doc=m.glb.json
        parts=[]
        for j,(p,f) in enumerate(m.skinned_positions(world)):
            entry=m.primitives[j]
            prim=doc['meshes'][0]['primitives'][j]
            attr=prim['attributes']
            n=m.glb.accessor(attr['NORMAL'])
            if entry['skinned']:
                palette=world[m.joints]@m.inverse_binds
                n=np.einsum('vk,vkij,vj->vi',entry['weights'],palette[entry['joints']][:,:,:3,:3],n)
            else:n=n@world[entry['node'],:3,:3].T
            uv=m.glb.accessor(attr['TEXCOORD_0'])
            mat=prim['material']
            for row in prim.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
                if tier in row['variants']:mat=row['material']
            parts.append((p@C.T*1000,f,unit(n@C.T),uv,(name,mat)))
        return parts
    parts=objects(m,name,world)
    if name=='candidate' or name.startswith('export_body') or (name=='nobl' and '--export' in sys.argv):
        k=next(i for i,d in enumerate(m.glb.json['nodes']) if d.get('name')=='Sword')
        gear='export_sword'+name[-1] if name.startswith('export_body') else name+'_sword'
        parts+=objects(source_model(gear),gear,world[k:k+1])
    return parts

def view(parts,yaw=0,w=500,h=750,center=(0,0,850),span=1840,distance=0,elevation=0,roll=0,aa=2):
    a,e=np.deg2rad([yaw,elevation])
    front=np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])
    U=unit(np.cross([0,0,1],front))
    Z=np.cross(front,U)
    c,s=cos(np.deg2rad(roll)),sin(np.deg2rad(roll))
    axes=np.stack((U*c-Z*s,Z*c+U*s,front),axis=1)
    H,L=h*aa,w*aa
    rgb=np.zeros((H,L,3),'f')
    depth=np.full((H,L),1e5,'f')
    for p,f,n,uv,key in parts:
        pos=(p-center)@axes
        x,y,z=pos.T
        inv=distance/np.maximum(1,distance-z) if distance else np.ones(len(z))
        q=np.column_stack([L/2+x*H/span*inv,H/2-y*H/span*inv,-z,inv,uv,n@axes])
        f=f[((q[f,0].max(1)>0)&(q[f,0].min(1)<L)&(q[f,1].max(1)>0)&(q[f,1].min(1)<H))]
        if not len(f):continue
        d=pos[f[:,1:]]-pos[f[:,:1]]
        jac=np.linalg.pinv(uv[f[:,1:]]-uv[f[:,:1]])@d
        tang=unit(jac[:,0])
        bitang=-unit(jac[:,1])
        sides=np.broadcast_to(np.column_stack([tang,bitang])[:,None,:],(len(f),3,6))
        buf=np.ascontiguousarray(np.concatenate([q[f],sides],2),'f')
        textures=maps(*key)
        draw(L,H,rgb.ctypes.data,depth.ctypes.data,len(f),buf.ctypes.data,
             *(v for pic in textures for v in [len(pic),pic.ctypes.data]))
    valid=depth<1e5
    for radius in (4,13,28):
        for axis in (0,1):
            for shift in (-radius,radius):
                gap=depth-np.roll(depth,shift,axis)
                rgb*=1-(.017*(gap>radius*span/H*.8)*(gap<128))[:,:,None]
    rgba=np.dstack([rgb,valid*255])
    return Image.fromarray(rgba.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
from numpy import sin,cos
