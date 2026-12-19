"""Body-only coverage between the chest, sleeve loops and inside of each pauldron."""
from steel import *
from clay import clay,unit
from PIL import Image,ImageDraw
from multiprocessing import get_context
import json,sys
from scipy.ndimage import label, binary_dilation
size=960
mask=~np.isin(tags,['Scabbard','Grip']) & ~((T.min(1)>=5607)&(T.max(1)<5743))
body=T[mask]
review=P/'review/s8'
def paths(v):
    paths=[]
    for inner,rings,g,under,seam,*_ in sides_data:
        centre=v[inner].mean(0)
        sleeve=v[rings[:5]].mean(1)
        path=np.vstack([v[4371+7*24:4371+8*24].mean(0),v[seam].mean(0),centre,sleeve])
        # Fill the projected attachment area right through the shirt to the lining of the steel.
        axis=[centre,.22*centre+.78*sleeve[0],.86*sleeve[1]+.14*sleeve[2],
              .29*sleeve[1]+.71*sleeve[2],sleeve[2]]
        strips=[]
        rim=[]
        # The lip overhangs the upper arm. Sweep the entire original fan for
        # through-holes, and span the bearing area to the crown for open slits.
        for a,b,arch in zip(axis,v[under],v[g[[0,2,4,5,6]]]):
            rim.extend(np.stack([np.broadcast_to(a,b[:-1].shape),b[:-1],b[1:]],1))
            span=arch[3:9]
            strips.extend(np.stack([np.broadcast_to(a,span[:-1].shape),span[:-1],span[1:]],1))
        paths.append((path,np.array(strips),np.array(rim)))
    return paths
def render(v,paths,num):
    high=num>=16
    angle=(num-16)*np.pi/2 if high else num*np.pi/8
    center=np.mean([p[0][2] for p in paths],0)
    direction=np.array([np.sin(angle)*3000,-np.cos(angle)*3000,4400 if high else 1397-center[2]])
    f=unit(direction)
    u=unit(np.cross([0,0,1],f))
    matrix=np.stack([u,-np.cross(f,u),-f],1)
    def project(x):
        a=(x-center-direction)@matrix
        a[...,:2]=size/2+a[...,:2]*np.linalg.norm(direction)/a[...,2:]
        return a
    pix=project(v)
    points=np.ascontiguousarray(np.column_stack([pix,np.ones(len(pix))])[body],np.float32)
    points[:,:,3]=np.flatnonzero(mask)[:,None]+1
    image=np.zeros((size,size),'f')
    depth=np.full_like(image,8000.)
    clay(size,size,image.ctypes.data,depth.ctypes.data,len(points),points.ctypes.data)
    coverage=(image>0).astype('uint8')
    results=[]
    # Also look for enclosed daylight across the original full stage 5 fans,
    # including the unsupported corners. Only the outside sky can reach the frame.
    regions,n=label(coverage==0,structure=np.ones((3,3)))
    outside=np.zeros(n+1,bool)
    outside[regions[[0,-1]]]=True
    outside[regions[:,[0,-1]]]=True
    outside[0]=True
    holes=~outside[regions]
    for path,strips,rim in paths:
        # Use the same half-pixel sample position for the probe and the model.
        def swept(tris):
            surface=project(tris)
            points=np.ascontiguousarray(np.concatenate([surface,np.ones(surface.shape[:2]+(1,))],2),np.float32)
            points=np.concatenate([points,points[:,::-1]])
            field=np.zeros_like(image)
            depth.fill(8000.)
            clay(size,size,field.ctypes.data,depth.ctypes.data,len(points),points.ctypes.data)
            return field>0
        check=Image.new('L',(size,size))
        ImageDraw.Draw(check).line(project(path)[:,:2].ravel().tolist(),1,44,'curve')
        bearing=swept(strips)&(coverage==0)
        through=swept(rim)&holes
        # A helmet slot or a subpixel nick confined to one edge isn't daylight
        # between two parts. Record these separately for visual inspection.
        def between_parts(gap):
            if not gap.any():return 0
            components,n=label(gap,np.ones((3,3)))
            count=0
            for index in range(1,n+1):
                component=components==index
                near=image[binary_dilation(component,structure=np.ones((3,3)))&~component].astype(int)-1
                ids=T[near[near>=0]].min(1)
                mail=((ids>=4371)&(ids<4943))|((ids>=1772)&(ids<1868))|((ids>=2542)&(ids<2638))
                if mail.any() and ((ids>=4975)&(ids<5223)).any():count+=int(component.sum())
            return count
        results.extend([int(np.count_nonzero(np.asarray(check)&(coverage==0))),
                        between_parts(bearing),between_parts(through),int(bearing.sum()),int(through.sum())])
    return results,coverage
def test(args):
    k,i=args
    v=np.load(out/f'{k}_skin.npy',mmap_mode='r')[i,:len(V)].astype(float)
    anchors=paths(v)
    results=[]
    sheet=Image.new('L',(4*360,5*290)) if (k,i)==('Attack',30) else None
    for num in range(20):
        row,image=render(v,anchors,num)
        results.append(row)
        if sheet:
            tile=Image.fromarray(image[104:856,:]*230).resize((356,286),Image.Resampling.LANCZOS)
            sheet.paste(tile,(num%4*360,num//4*290))
    if sheet:sheet.save(review/'silhouettes.png')
    return results

if __name__=='__main__':
    samples={}
    for k in roles:
        end=round(roles[k]*60)
        samples[k]=sorted(set(range(0,end,3 if k=='Attack' else 6))|{end})
    tasks=[(k,i) for k,frames in samples.items() for i in frames]
    if 'quick' in sys.argv:tasks=[('Attack',30),('Hit',10),('Standing',0),('Death',84)]
    with get_context('fork').Pool(4) as pool:
        a=np.array(pool.map(test,tasks))
    raw=[(k,i,int(j),a[h,j,[3,4,8,9]].tolist()) for h,j in np.argwhere(a.max(2)>0) for k,i in [tasks[h]]]
    a=a[:,:,[0,1,2,5,6,7]]
    issues=[(k,i,int(j),a[h,j].tolist()) for h,j in np.argwhere(a.max(2)>0) for k,i in [tasks[h]]]
    print(a.shape,a.sum((0,1)),a.max((0,1)),len(issues),issues[:8])
    if 'quick' not in sys.argv:
        report=dict(frames=samples,renders=len(tasks)*20,issues=issues,outline_or_helmet=raw)
        (review/'silhouettes.json').write_text(json.dumps(report,indent=2))
        assert not issues
