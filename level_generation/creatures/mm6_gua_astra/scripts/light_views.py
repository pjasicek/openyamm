"""Orthographic review of the exported skins. Compare exactly the same camera and pixel grid."""
import json,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
from light import P,source,folder,out,attr,Glb,Model,poses,posed,sys,unit,palette,joint_ids
from clay import clay
sys.path.insert(0,str(P.parent/'claude_shared'))
from tier_textures import apply

views=dict(front=[0,0,1],side=[1,0,0],back=[0,0,-1])
labels=['Standing','Walking  9','Jog  3','Running  10','Attack  15','Turn  +60°']
sizes=[450,180,72]

def meshdata(g,level):
    mesh=g.json['meshes'][level]
    tri=[]
    offset=0
    for p in mesh['primitives']:
        tri.append(g.accessor(p['indices']).astype(int).reshape(-1,3)+offset)
        offset+=g.json['accessors'][p['attributes']['POSITION']]['count']
    return np.vstack(tri),len(tri[0])

def camera(direction):
    u=unit(np.cross([0,1,0],direction))
    return np.array([u,-np.cross(direction,u),-np.array(direction)]).T

def visible(xyz,tri,w,h,depth=False):
    data=np.empty((*tri.shape,4),'f')
    data[:,:,:3]=xyz[tri]
    data[:,:,3]=np.arange(len(tri))[:,None]
    index=np.full((h,w),-1,'f')
    z=np.full_like(index,100)
    clay(w,h,index.ctypes.data,z.ctypes.data,len(tri),data.ctypes.data)
    return (index.astype(int),z) if depth else index.astype(int)

def frame(ref,direction,size,ss,prop=None):
    rot=camera(direction)
    v=ref@rot
    scale=size/np.ptp(v[:,1])
    if prop is not None:v=np.vstack([v,prop@rot])
    width=int(np.ceil(np.ptp(v[:,0])*scale))+10
    height=int(np.ceil(np.ptp(v[:,1])*scale))+8
    centre=(v.max(0)+v.min(0))/2
    return rot*[ss*scale,ss*scale,1],np.array([width*ss/2,height*ss/2,0])-centre*[ss*scale,ss*scale,1],width,height

def silhouette(q,t,fr,ss):
    rot,offset,w,h=fr
    m=visible(q@rot+offset,t,w*ss,h*ss)>=0
    return m.reshape(h,ss,w,ss).sum((1,3))*2>ss*ss

def outline(g,dest):
    old=Glb(source)
    base=posed(old,0,poses)
    t0,_=meshdata(old,0)
    data={}
    for level,size in enumerate(sizes,1):
        tri,_=meshdata(g,level)
        xyz=posed(g,level,poses)
        result={}
        for i,label in enumerate(labels):
            for name,direction in views.items():
                fr=frame(base[i],direction,size,6)
                a=silhouette(base[i],t0,fr,6)
                b=silhouette(xyz[i],tri,fr,6)
                result[label+' '+name]=100*int((a^b).sum())/int((a|b).sum())
        data[str(level)]=dict(triangles=len(tri),worst=max(result.values()),outline_pct=result)
        print(level,len(tri),np.round(list(result.values()),2),'max',max(result.values()),flush=True)
    dest.write_text(json.dumps(data,indent=2)+'\n')

def texture(g,tex):
    image=g.json['images'][g.json['textures'][tex['index']]['source']]
    view=g.json['bufferViews'][image['bufferView']]
    a=view.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(g.bin[a:a+view['byteLength']])),np.float32)/255

def sample(tex,uv):
    yx=(uv[:,::-1]*tex.shape[:2]-.5).T
    return np.column_stack([map_coordinates(c,yx,order=1,mode='nearest') for c in tex.transpose(2,0,1)])

def material(g,p):
    m=g.json['materials'][p['material']]
    extras=m['extras']
    maps=[texture(g,m['pbrMetallicRoughness']['baseColorTexture']),texture(g,m['pbrMetallicRoughness']['metallicRoughnessTexture'])]
    if 'openyamm_region_mask' in extras:
        maps.extend([texture(g,extras['openyamm_region_mask']),extras['openyamm_region_ramps']])
    return maps

def panel(g,level,base):
    mesh=g.json['meshes'][level]
    t,split=meshdata(g,level)
    uv=attr(g,mesh,'TEXCOORD_0')
    j=attr(g,mesh,'JOINTS_0').astype(int)
    weights=attr(g,mesh,'WEIGHTS_0')
    normal=attr(g,mesh,'NORMAL')
    pole=Glb(P/'work/mm6_gua_halberd.glb')
    weapon=Model(pole)
    shaft, = [v for v,tri in weapon.skinned_positions(weapon.world({}))]
    pm=pole.json['meshes'][0]
    maps=[material(g,p) for p in mesh['primitives']]+[material(pole,pm['primitives'][0])]
    body=len(t)
    t=np.vstack([t,meshdata(pole,0)[0]+len(uv)])
    uv=np.vstack([uv,attr(pole,pm,'TEXCOORD_0')])
    xb=next(j for j,node in enumerate(g.json['nodes']) if node.get('name')=='Xbase')
    actor=Model(g)
    size=sizes[level-1]*3//2
    ss=2 if level==1 else 4 if level==2 else 8
    for i,x in enumerate(posed(g,level,poses)):
        skin=palette(actor,joint_ids(g),*poses[i])[:,:,:3]
        n=unit(np.einsum('vi,vijk,vk->vj',weights,skin[j],normal))
        clip,time,_,_=poses[i]
        mat=actor.world(actor.sample(clip,time/30))[xb]
        prop=shaft@mat[:3,:3].T+mat[:3,3]
        x=np.vstack([x,prop])
        n=np.vstack([n,unit(attr(pole,pm,'NORMAL')@mat[:3,:3].T)])
        for name,direction in views.items():
            rot,offset,w,h=frame(base[i],direction,size,ss,prop)
            xy=x@rot+offset
            ids=visible(xy,t,w*ss,h*ss)
            image=np.full((*ids.shape,3),[74,82,92],np.uint8)
            sy,sx=np.where(ids>=0)
            for batch in range(0,len(sx),120000):
                sl=slice(batch,batch+120000)
                y,u=sy[sl],sx[sl]
                f=ids[y,u]
                corners=t[f]
                a,b,c=xy[corners,:2].transpose(1,0,2)
                ab,ac,ad=b-a,c-a,np.column_stack([u,y])+.5-a
                def cross(p,q):return p[:,0]*q[:,1]-p[:,1]*q[:,0]
                v=cross(ad,ac)/cross(ab,ac)
                z=cross(ab,ad)/cross(ab,ac)
                bc=np.column_stack([1-v-z,v,z])
                coords=np.einsum('vi,vij->vj',bc,uv[corners])
                ns=unit(np.einsum('vi,vij->vj',bc,n[corners]))@camera(direction)
                bright=.52+.57*np.maximum(ns@unit(np.array([-.45,-.66,-.83])),0)
                bright+=.22*np.maximum(ns@unit(np.array([.88,-.3,.26])),0)**2
                for m,mask in zip(maps,[f<split,(f>=split)&(f<body),f>=body]):
                    if not mask.any():continue
                    rgb=sample(m[0],coords[mask])[:,:3]
                    if len(m)>2:rgb=apply(rgb,sample(m[2],coords[mask]),m[3])
                    ao=sample(m[1],coords[mask])[:,0]
                    image[y[mask],u[mask]]=np.clip(rgb*(255*bright[mask]*(.55+.45*ao))[:,None],0,255)
            yield Image.fromarray(image).resize((w,h),Image.Resampling.LANCZOS)

def sheets(g,stem,levels):
    old=Glb(source)
    base=posed(old,0,poses)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
    for level in levels:
        count=len(meshdata(g,level)[0])
        print('Rendering',level,count,flush=True)
        original=list(panel(old,level,base))
        trial=list(panel(g,level,base))
        for frac in [2/3,1]:
            height=round(sizes[level-1]*1.5*frac)
            page={675:2,450:3,270:3}.get(height,6)
            for first in range(0,len(labels),page):
                rows=[]
                for i in range(first,first+page):
                    cells=[]
                    for k in range(i*3,i*3+3):
                        for pic in (original[k],trial[k]):
                            cells.append(pic.resize(tuple(round(a*frac) for a in pic.size),Image.Resampling.LANCZOS))
                    rows.append(cells)
                width=max(680,42+max(sum(c.width for c in r) for r in rows))
                result=Image.new('RGB',(width,39+sum(r[0].height+27 for r in rows)),'#20262e')
                draw=ImageDraw.Draw(result)
                def label(x,y,msg):draw.text((x,y),msg,font=font,fill='#f4ddba')
                label(10,9,f'LOD {level}   /   {height} px      Installed left   ·   {count:,} triangles right      Front   Side   Back')
                py=36
                for i,cells in enumerate(rows,first):
                    label(10,py,labels[i])
                    left=(width-27-sum(c.width for c in cells))//2
                    for k,im in enumerate(cells):
                        result.paste(im,(left,py+21))
                        left+=im.width+(12 if k%2 else 1)
                    py+=cells[0].height+27
                suffix=f'_{first//page+1}' if page<6 else ''
                result.save(out/f'light_{stem}lod{level}_{height}{suffix}.png')

if __name__=='__main__':
    folder=folder/sys.argv[1]
    if len(sys.argv)==2:
        outline(Glb(source),folder/'installed.json')
        outline(Glb(folder/'reduced.glb'),folder/'preflight.json')
    else:
        g=Glb(folder/'guard.glb')
        outline(g,folder/'outline.json')
        sheets(g,sys.argv[2],list(map(int,sys.argv[3:])) or [1,2,3])
