"""One camera and pixel scale per pose. Enlarge finished pixels with nearest-neighbour sampling."""
from cut4c import *
from studio import view, background, scene, ImageDraw, ImageFont, sheet, unit
from functools import lru_cache

poses=[('Standing',0,0,0),('Standing',0,180,0),('Attack',.45,25,4),('Attack',.60,38,5),
       ('Sprint',.13,63,5),('Death',.85,-32,12),('Dead',0,20,43)]
sizes={1:450,2:180,3:72}
model=Model(base)
@lru_cache(None)
def posed(clip,tm):
    world=model.world(model.sample(clip,tm))
    mat=world[model.joints]@model.inverse_binds
    x=deform(attrs,mat[None])[0]
    normal=np.einsum('nk,nkij->nij',attrs['WEIGHTS_0'],mat[attrs['JOINTS_0'].astype(int),:3,:3])
    return x,normal

@lru_cache(None)
def original(level,clip,tm,tier,base=base):
    name=f'export_body{level}'
    world=model.world(model.sample(clip,tm))
    result=[]
    # Only the sword and maps are shared with the current export.
    for pr in base.json['meshes'][level]['primitives']:
        a={k:base.accessor(j) for k,j in pr['attributes'].items()}
        x=deform(a,(world[model.joints]@model.inverse_binds)[None])[0]
        n=np.einsum('nk,nkij,nj->ni',a['WEIGHTS_0'],(world[model.joints]@model.inverse_binds)[a['JOINTS_0'].astype(int),:3,:3],a['NORMAL'])
        mat=next(row['material'] for row in pr['extensions']['KHR_materials_variants']['mappings'] if tier in row['variants'])
        result.append((x,base.accessor(pr['indices']).astype(int).reshape(-1,3),unit(n@C.T),a['TEXCOORD_0'],(name,mat)))
    return result+[scene(name,tier,clip,tm)[-1]]

def render(level,count,pose,tier=0,large=False,pixels=None,folder=work):
    clip,tm,angle,elevation=pose
    body=original(level,clip,tm,tier)
    if count:
        data=np.load(folder/f'mesh{count}.npz')
        x,normal=posed(clip,tm)
        f=data['faces']
        new=[]
        for i in [0,1]:
            rows=(f[:,0]>=0)&(head==i)
            corners=f[rows].ravel()
            n=data['norm'][rows].reshape(-1,3)
            new.append((x[corners],np.arange(len(corners)).reshape(-1,3),
                        unit(np.einsum('nij,nj->ni',normal[corners],n)@C.T),
                        data['uv'][rows].reshape(-1,2),body[i][-1]))
        body=new+[body[-1]]
    a,e=np.deg2rad([angle,elevation])
    axes=np.array([[np.cos(a),np.sin(a),0],[-np.sin(e)*np.sin(a),np.sin(e)*np.cos(a),np.cos(e)]])
    box=np.vstack([k[0] for k in original(0,clip,tm,0)])@axes.T
    mid=(box.min(0)+box.max(0))/2@axes
    scale=(620 if large else pixels or sizes[level])/1700
    w,h=np.ceil((np.ptp(box,0)+60)*scale).astype(int)
    return view(body,angle,w,h,mid,h/scale,elevation=elevation,aa=3 if not large else 2)

def picture(level,count,j,tier=0):
    path=work/f'row_{level}_{count}_{j}_{tier}.png'
    sources=[Path(__file__),source/actor,source/sword]
    if count:sources.append(work/f'mesh{abs(count)}.npz')
    if not path.exists() or any(p.stat().st_mtime>path.stat().st_mtime for p in sources):
        ref=level-1 if count<0 else level
        render(ref,abs(count),poses[j],tier,pixels=sizes[level]).save(path)
    return Image.open(path).convert('RGBA')

def compare(level,prior,chosen,final):
    rows=[]
    stats=[]
    for j,pose in enumerate(poses):
        pictures=[picture(level,0,j),*[picture(level,c,j) for c in targets[level]]]
        if level==1:
            ref=render(0,0,pose,pixels=450)
        else:
            ref=picture(level,-prior,j)
        if final:
            pictures.extend(picture(level,chosen,j,tier) for tier in [1,2])
        alpha=np.array(ref)[:,:,3]>127
        values=[]
        for img in pictures[:4]:
            m=np.array(img)[:,:,3]>127
            values.append(round(float((m^alpha).sum()/(m|alpha).sum()*100),3))
        stats.append(values)
        row=sheet([background(im) for im in [ref]+pictures],1+len(pictures))
        rows.append(row)
    path=out if final else work
    widths=[p.width for p in rows]
    scale=3 if final else 1
    w=max(max(widths)*scale,780)
    heights=[(1+scale)*row.height+90 if final else row.height+38 for row in rows]
    doc=Image.new('RGB',(w,sum(heights)+62),'#22282f')
    draw=ImageDraw.Draw(doc)
    def label(x,y,s,size=17,fg='#edf4f9',anchor='lm'):
        draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size),fill=fg,anchor=anchor)
    label(16,25,f'SWORDSMAN    /    LOD {level}    ·    {sizes[level]} px    ·    A   except B and C     /     1×' + ('  and  3×' if final else ''),20)
    y=62
    for j,(row,(clip,tm,yaw,el)) in enumerate(zip(rows,poses)):
        view=('front' if j==0 else 'back' if j==1 else 'kneeling' if j==5 else 'mid-stride' if j==4 else '')
        text=f'{clip} {view}    {tm:.2f} s    ·    {yaw}°'
        if final:
            label(15,y+18,text+'      /      outline change vs finer level     ' + '    '.join(f'{a:.2f}%' for a in stats[j]),16)
            doc.paste(row,((w-row.width)//2,y+36))
            pos=y+row.height+62
        else:pos=y+18
        names=[f'L{level-1}  {prior:,}',f'4b  {[0,5041,2341,1283][level]:,}']
        names.extend(f'{n:,}'+('  A' if chosen==n else '') for n in targets[level])
        if final:names.extend([f'{chosen:,} B',f'{chosen:,} C'])
        width=row.width*scale
        tile=width/len(names)
        for k,name in enumerate(names):
            label(w/2+(k+.5-len(names)/2)*tile,pos,name,min(19,int(tile/6.5)),'#8de6ca' if name.endswith((' A',' B',' C')) else '#e4e9f2','mm')
        doc.paste(row.resize((width,row.height*scale),Image.Resampling.NEAREST),((w-width)//2,pos+16))
        y+=heights[j]
    doc.save(path/f'LOD{level}.png',compress_level=3)
    if final:
        assert max(np.array(stats)[:,1+targets[level].index(chosen)])<=[0,2,4,5][level]
    print(level,stats,flush=True)
    (path/f'poses{level}.json').write_text(json.dumps(dict(poses=poses,columns=['4b']+targets[level],outline_pct=stats),indent=2))

if __name__=='__main__' and sys.argv[1] in ('sheets','trial'):
    prior=11950
    for active,chosen in enumerate(map(int,sys.argv[2:]),1):
        compare(active,prior,chosen,sys.argv[1]=='sheets')
        prior=chosen
elif __name__=='__main__' and sys.argv[1]=='preview':
    for arg in sys.argv[2:]:
        count=int(arg)
        active=next(l for l,c in targets.items() if count in c)
        shots=[background(render(active,j,pose,0,True)) for pose in poses[:2] for j in (0,count)]
        sheet(shots,4).save(work/f'check{count}.png')
