"""Filter the two small eye patches in face space on the frozen 4c atlases."""
from brows4d import *
from sheets import Glb
from region_variants import read_glb,write_glb
from shutil import copyfile
import hashlib
import balance4 as lod

reference=work/'candidate_v1/mm7_m352_v3.glb'
assert hashlib.sha256(reference.read_bytes()).hexdigest()=='3cb9afe6f4a92e26558287650e8f2f9f142c79fbb4eee1552ca6fb908efc3941'
original=Glb(reference)
lod.ramps=lod.cfg['materials'][1]['ramps']

def atlas(level,n):
    p=original.json['meshes'][level]['primitives'][1]
    t=original.accessor(p['indices']).astype(int).reshape(-1,3)
    uv=original.accessor(p['attributes']['TEXCOORD_0'])[t]
    xyz=original.accessor(p['attributes']['POSITION'])[t][:,:,[0,2,1]]*[1000,-1000,1000]
    f,x,y,w=lod.rasterize(uv,n)
    pt=np.zeros((n,n,3))
    pt[y,x]=np.einsum('ik,ikj->ij',w,xyz[f])
    density=np.zeros((n,n))
    density[y,x]=lod.density(xyz,uv)[f]
    return pt,density

def read(path):
    return np.array(Image.open(path))

def reproject(dest,level,tree,paint,change):
    stem=f'lod{level}_p1_'
    rgb=read(lod.dest/(stem+'basecolor.png'))
    mask=read(lod.dest/(stem+'mask.png'))
    pt,weight=atlas(level,len(rgb))
    x,y,z=pt.transpose(2,0,1)
    zone=(abs(x)<54)&(z>1530)&(z<1562)&(y<-55)&(mask[:,:,1]==0)
    u=abs(x[zone])
    h=z[zone]
    # Subtract the old grade in the socket so the original lash and iris survive.
    dist,near=tree.query(pt[zone][:,[0,2]],k=[42,126,180][level-1])
    samples=paint[near].mean(1)
    delta=change[near].mean(1)*ramp01(dist[:,0],1.1,.24)[:,None]
    tone=rgb[zone].astype('f')+delta
    if level<3:
        # Project the two mapped arches including fine alpha at the arch ends.
        tone=mix(tone,samples[:,:3],ramp01(h,1544,1546))
        dye=samples[:,3]
    else:
        # A brow here is thinner than a texel. Filter one stroke across UV
        # seams in millimetres, independent of which hairs hit a texel centre.
        axis=1553+.65*band(u,36,9)-1.2*ramp01(u,39,48)
        stroke=ramp01(abs(h-axis),7.4,1.15)*ramp01(u,9,16)*ramp01(u,49,41)
        skin_rgb=skin-band(u,17,17)[:,None]*[12,11,9]
        cover=ramp01(h,1543,1546)*ramp01(h,1562,1557)*ramp01(u,54,49)
        tone=mix(tone,mix(skin_rgb,np.array([137,89,61]),stroke),cover)
        dye=124*stroke
    rgb[zone]=scale(tone)
    mask[zone,2]=scale(dye)
    for name,value in [('basecolor',rgb),('mask',mask)]:
        Image.fromarray(gf.pad(value,weight>0)).save(dest/(stem+name+'.png'))

def prepare(version):
    dest=out4d/version
    pt,valid,kind=footprint()
    x,y,z=pt.transpose(2,0,1)
    face=valid&np.isin(kind,['Brow','Face'])&(abs(x)<56)&(z>1528)&(z<1564)&(y<-53)
    tree=cKDTree(pt[face][:,[0,2]])
    base=read(dest/'head_basecolor.png')
    mask=read(dest/'head_mask.png')
    paint=np.column_stack([base[face],mask[face,2]])
    change=base[face].astype('f')-read(maps/'head_basecolor.png')[face]
    for level in (1,2,3):
        reproject(dest,level,tree,paint,change)
        for src in lod.dest.glob(f'lod{level}*'):
            if src.name not in (f'lod{level}_p1_basecolor.png',f'lod{level}_p1_mask.png'):
                copyfile(src,dest/src.name)
    # Supply the two LOD0 paint images to the existing house bake packer.
    doc,binary=read_glb(lod.base/'reduced.glb')
    data=bytearray(binary)
    for im in doc['images']:
        if im['name'] not in ('head_basecolor','head_mask'):continue
        png=(dest/(im['name']+'.png')).read_bytes()
        data.extend(bytes(-len(data)%4))
        doc['bufferViews'][im['bufferView']].update(byteOffset=len(data),byteLength=len(png))
        data.extend(png)
    write_glb(dest/'source.glb',doc,data)

if __name__=='__main__':
    for version in versions:prepare(version)
