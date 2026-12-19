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
labels=['Standing','Walking  13  ·  full span','Walking  14  ·  sole span','Running  10','Attack  15','Standing  ·  turn +60°']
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

def frame(ref,direction,size,ss):
    rot=camera(direction)
    v=ref@rot
    scale=size/np.ptp(v[:,1])
    width=int(np.ceil(np.ptp(v[:,0])*scale))+10
    height=size+8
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

def panel(g,level,base,frames=poses,directions=views,extra=False):
    mesh=g.json['meshes'][level]
    t,split=meshdata(g,level)
    uv=attr(g,mesh,'TEXCOORD_0')
    j=attr(g,mesh,'JOINTS_0').astype(int)
    weights=attr(g,mesh,'WEIGHTS_0')
    normal=attr(g,mesh,'NORMAL')
    maps=[material(g,p) for p in mesh['primitives']]
    actor=Model(g)
    size=sizes[level-1]*3//2
    ss=2 if level==1 else 4 if level==2 else 8
    if extra:
        size=sizes[level-1]
        ss=2 if level==1 else 4
    for i,x in enumerate(posed(g,level,frames)):
        skin=palette(actor,joint_ids(g),*frames[i])[:,:,:3]
        n=unit(np.einsum('vi,vijk,vk->vj',weights,skin[j],normal))
        for direction in directions.values():
            height=round(size*np.ptp(base[i][:,1])/1.661291) if extra else size
            rot,offset,w,h=frame(base[i],direction,height,ss)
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
                for m,mask in zip(maps,[f<split,f>=split]):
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
        for tag,model in [('installed',old),('candidate',g)]:
            path=folder/f'{tag}_{level}.png'
            pics=list(panel(model,level,base))
            widths=[max(pic.width for pic in pics[k::3])+6 for k in range(3)]
            h=pics[0].height
            grid=Image.new('RGB',(sum(widths),len(poses)*h),(74,82,92))
            for k,im in enumerate(pics):
                col=k%3
                grid.paste(im,(sum(widths[:col])+(widths[col]-im.width)//2,k//3*h))
            grid.save(path)
            (path.with_suffix('.json')).write_text(json.dumps(widths))
        widths=json.loads((folder/f'installed_{level}.json').read_text())
        original=[Image.open(folder/f'{tag}_{level}.png') for tag in ('installed','candidate')]
        assert original[0].size==original[1].size
        h=original[0].height//len(poses)
        for frac in [2/3,1]:
            height=round(sizes[level-1]*1.5*frac)
            page=2 if height==675 else 3 if height>=270 else 6
            row=round(h*frac)+26
            for first in range(0,len(poses),page):
                result=Image.new('RGB',(max(604,round(sum(widths)*frac)*2+48),42+row*page),'#20262e')
                draw=ImageDraw.Draw(result)
                def label(x,y,msg):draw.text((x,y),msg,font=font,fill='#f4ddba')
                label(14,11,f'LOD {level}   /   {height} px      Installed left   ·   {count:,} triangles right      F   S   B')
                for i in range(first,first+page):
                    py=39+row*(i-first)
                    label(14,py,labels[i])
                    left=(result.width-2*sum(round(w*frac) for w in widths)-30)//2
                    for k,width in enumerate(widths):
                        x=sum(widths[:k])
                        for grid in original:
                            im=grid.crop((x,h*i,x+width,h*(i+1)))
                            im=im.resize((round(width*frac),round(h*frac)),Image.Resampling.LANCZOS)
                            result.paste(im,(left,py+19))
                            left+=im.width+1
                        left+=12
                suffix=f'_{first//page+1}' if page<len(poses) else ''
                result.save(out/f'light_{stem}lod{level}_{height}{suffix}.png')

def other_clips(g):
    frames=[('Fidget',31,0,0),('Hit',6,0,0),('Death',26,0,0),('Death',35,0,0),('Dead',0,0,0)]
    base=posed(g,0,frames)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
    grid=Image.new('RGB',(2210,980),'#20262e')
    draw=ImageDraw.Draw(grid)
    y=4
    for level,size in enumerate(sizes,1):
        pics=list(panel(g,level,base,frames,{'side':[1,0,0]},True))
        x=10
        for im,(clip,key,_,_) in zip(pics,frames):
            draw.text((x,y),f'L{level}  {clip}  {key}',font=font,fill='#f4ddba')
            grid.paste(im,(x,y+24+max(a.height for a in pics)-im.height))
            x+=max(im.width+6,150)
        assert x<=grid.width+6
        y+=max(a.height for a in pics)+36
    assert y<=grid.height
    grid.crop((0,0,grid.width,y)).save(out/'light_clips.png')

def tiers(g):
    # Apply the exported KHR material mappings before sampling the two dye ramps.
    ext='KHR_materials_variants'
    base=posed(g,0,poses[:1])
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
    grid=Image.new('RGB',(1000,1500),'#20262e')
    draw=ImageDraw.Draw(grid)
    for i,variant in enumerate(g.json['extensions'][ext]['variants']):
        x,y=15,10+i*494
        draw.text((x,y+2),variant['name'],font=font,fill='#f4ddba')
        x+=80
        for level,size in enumerate(sizes,1):
            for pr in g.json['meshes'][level]['primitives']:
                mappings=pr['extensions'][ext]['mappings']
                pr['material']=next(m['material'] for m in mappings if i in m['variants'])
            if not i:
                draw.text((x,y+2),f'LOD {level}  ·  {size} px',font=font,fill='#f4ddba')
            for pic in panel(g,level,base,poses[:1],{'front':views['front'],'back':views['back']},True):
                grid.paste(pic,(x,y+484-pic.height))
                x+=pic.width+4
            x+=12
        assert x<=grid.width
    grid.crop((0,0,x+32,1492)).save(out/'light_tiers.png')

if __name__=='__main__':
    folder=folder/sys.argv[1]
    if sys.argv[1]=='installed':
        outline(Glb(source),out/'light_installed.json')
    elif sys.argv[2:]==['tiers']:
        tiers(Glb(folder/'pfem.glb'))
    elif sys.argv[2:]==['other']:
        other_clips(Glb(folder/'pfem.glb'))
    elif len(sys.argv)==2:
        outline(Glb(folder/'reduced.glb'),folder/'preflight.json')
    else:
        g=Glb(folder/'pfem.glb')
        outline(g,folder/'outline.json')
        sheets(g,sys.argv[2],list(map(int,sys.argv[3:])) or [1,2,3])
        if len(sys.argv)==3:
            other_clips(g)
            tiers(g)
