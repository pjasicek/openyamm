"""Evaluate the two masks and linear ramps on the saved poses, with common key and sky fill."""
from ramps import *
from sheets import Model,Glb,dark,font
from io import BytesIO

def layers():
    cfg=json.loads((maps/'ramps.json').read_text())
    def img(part,kind):
        return np.array(Image.open(maps/f'{part}_{kind}.png'))
    return [(img(part,'basecolor'),img(part,'mask'),mat['ramps']) for part,mat in zip(('body','head'),cfg['materials'])]
images=layers()
mesh=model()
motion=np.load(work/'motion.npz')
def pose(role='Standing',i=0):
    v=np.load(work/(role+'_actual.npy'),mmap_mode='r')[i]
    r=np.einsum('ij,jkl->ikl',motion['weights'],motion[role+'R'][i])
    n=np.einsum('tijk,tik->tij',r[tri],data['normals'])
    return v,tri,unit(n),mesh[3],mesh[4]
def row(*pics):
    out=Image.new('RGB',(sum(p.width for p in pics),max(p.height for p in pics)),dark)
    x=0
    for p in pics:
        out.paste(p,(x,(out.height-p.height)//2))
        x+=p.width
    return out
def view(m,look,a,c,span,w,h,**kw):
    return render(m,images,a,c,span,w,h,look,**kw)
def inputs():
    source=Image.new('RGB',(1288,644),(128,128,128))
    uv=Image.new('RGB',(1270,1270))
    for i,part in enumerate(('body','head')):
        info=json.loads((P/f'requests/{part}_retexture.json').read_text())
        for j,url in enumerate(info['multiview_image_urls']):
            img=Image.open(P/url.removeprefix('@file:'))
            img.thumbnail((322,322),Image.Resampling.LANCZOS)
            source.paste(img,(322*j+(322-img.width)//2,322*i))
        for j,name in enumerate(('density','stretch')):
            img=Image.open(work/f'{part}_{name}.png')
            uv.paste(img.resize((635,635),Image.Resampling.LANCZOS),(635*j,635*i))
    source.save(folder/'S3_sources.png')
    uv.save(folder/'S3_uv.png')
def nine():
    panels=[]
    standing=pose()
    for j,key in enumerate(looks):
        shots=[]
        for a,b in [(0,0),(180,4)]:
            p=view(standing,key,a,[0,0,877],1820,248,586)
            icon=native(key,b)
            icon.thumbnail((96,184),Image.Resampling.NEAREST)
            frame=Image.new('RGB',(98,p.height),(41,47,54))
            frame.paste(icon,((98-icon.width)//2,(p.height-icon.height)//2),icon)
            shots.extend([frame,p])
        panels.append((f'{340+j}     /     {key}     /     palette {nums[j]}',row(*shots)))
    grid('S3_nine',3,panels)
def distance():
    standing=pose()
    v=standing[0][:,2]
    h=np.ptp(v)
    c=[0,0,v.min()+h/2]
    panels=[]
    for j,key in enumerate(looks):
        panel=Image.new('RGB',(186,306),(51,59,68))
        icon=native(key,0)
        icon=icon.resize((round(icon.width*180/icon.height),180),Image.Resampling.NEAREST)
        panel.paste(icon,((96-icon.width)//2,7),icon)
        panel.paste(view(standing,key,0,c,h*194/180,90,194,ss=4,sun=True),(96,0))
        for i,a in enumerate((0,-58,180)):
            panel.paste(view(standing,key,a,c,h*92/72,62,92,ss=6,sun=True),(i*62,210))
        panels.append((str(340+j)+'   /   '+key,panel))
    grid('S3_distance',9,panels)
def close():
    panels=[]
    for j,key in enumerate(looks):
        a=(0,-29,-12)[(j//3+j)%3]
        p=view(mesh,key,a,[0,-6,1626],279,386,411)
        thumb=Image.new('RGB',(112,p.height),(43,49,56))
        for i,angle in enumerate([0,-32,145]):
            pic=view(mesh,key,angle,[0,-6,1634],234*88/70,112,88,ss=4,sun=True)
            thumb.paste(pic,(0,56+100*i))
        ImageDraw.Draw(thumb).text((30,18),'70 px',font=font,fill='white')
        panels.append((f'{340+j}    /    {key}',row(p,thumb)))
    grid('S3_faces',3,panels)
def pairs():
    source=[(raw(part,'base_color'),None,None) for part in ('body','head')]
    panels=[]
    for a,c,span in [(0,[0,-6,1624],284),(-32,[0,0,1624],293),(0,[0,0,1225],654),(180,[0,0,1435],696),
                     (0,[0,0,862],586),(-51,[-381,-15,972],403)]:
        for label,layers_,dye in [('Raw',source,None),('Finished',images,looks[2])]:
            frame=render(mesh,layers_,a,c,span,475,440,dye,unlit=True)
            panels.append((f'{label}    /    {a}°    /    unlit',frame))
    grid('S3_pairs',4,panels)
def gear():
    shots=[('Armhole and band',-23,[-232,9,1303],348,10),('Laces and studs',8,[0,-127,1238],382,0),
           ('Vest back',155,[0,103,1270],526,6),('Buckle and hilt',-19,[-76,-115,1033],355,0),
           ('Right hand',-55,[-423,-15,925],337,10),('Left palm',-127,[443,-55,922],344,0),
           ('Hose',16,[20,-14,738],612,1),('Scabbard',-68,[-200,-68,979],450,-5),
           ('Shoes',-45,[-202,-18,98],255,16)]
    grid('S3_gear',3,[(label,view(mesh,looks[0],a,c,s,506,424,tilt=t)) for label,a,c,s,t in shots])
def action():
    shots=[
        ('Hit','Both armholes',8,0,[-10,293,1296],615,-18),
        ('Hit','Raised arm and neck',8,-47,[-114,329,1328],428,9),
        ('Fidget','Bent neck',110,47,[14,-57,1544],373,-7),
        ('Death','Throat in extension',25,-23,[-26,470,1345],477,60),
        ('Death','Landing',47,149,[157,1582,163],403,19),
        ('Dead','Tail at rest',0,107,[267,1514,120],442,45)]
    panels=[]
    for role,caption,f,a,c,s,t in shots:
        p=view(pose(role,f),looks[2],a,c,s,818,462,tilt=t)
        panels.append((f'{role}    /    {f/60:.3f} s    /    {caption}',p))
    grid('S3_motion',2,panels)

def villager(file):
    g=Glb(P.parents[2]/'assets_source/worlds'/file[:3]/'models'/(file+'.glb'))
    m=Model(g)
    doc=g.json
    world=m.world(m.sample('Standing',0))
    joints=world[m.joints]@m.inverse_binds
    def img(entry,mode):
        if entry is None:return
        src=doc['textures'][entry['index']]['source']
        buf=doc['bufferViews'][doc['images'][src]['bufferView']]
        i=buf.get('byteOffset',0)
        return np.array(Image.open(BytesIO(g.bin[i:i+buf['byteLength']])).convert(mode))
    pieces=[]
    layers=[]
    offset=0
    for j,(pr,(v,t)) in enumerate(zip(m.primitives,m.skinned_positions(world))):
        prim=doc['meshes'][doc['nodes'][pr['node']]['mesh']]['primitives'][j]
        uv=g.accessor(prim['attributes']['TEXCOORD_0'])
        n=g.accessor(prim['attributes']['NORMAL'])
        rot=np.einsum('vk,vkij->vij',pr['weights'],joints[pr['joints']])[:,:3,:3]
        n=unit(np.einsum('vij,vj->vi',rot,n))[:,[0,2,1]]*[1,-1,1]
        pieces.append((v[:,[0,2,1]]*[1000,-1000,1000],t+offset,n[t],uv[t],np.full(len(t),j)))
        offset+=len(v)
        mat=doc['materials'][prim['material']]
        extras=mat.get('extras',{})
        base=img(mat['pbrMetallicRoughness']['baseColorTexture'],'RGB')
        mask=img(extras.get('openyamm_region_mask'),'RGBA')
        layers.append((base,mask,{'A':extras.get('openyamm_region_ramps',[])}))
    assert len(pieces)==2
    return tuple(map(np.concatenate,zip(*pieces))),layers,'A'

def lineup():
    panels=[]
    for label,file in [('MM6 man','mm6_pman_v2'),('MM7 elf',None),('MM6 woman','mm6_pfem'),('MM7 m352','mm7_m352')]:
        m,layers,key=villager(file) if file else (pose(),images,looks[2])
        v=m[0]
        body=render(m,layers,0,[0,0,909],1890,413,842,key)
        z=v[:,2].max()-123
        y=v[(abs(v[:,2]-z+31)<21)&(abs(v[:,0])<43),1].min()+67
        face=render(m,layers,-30,[0,y,z],363,413,423,key,distance=1000)
        panel=Image.new('RGB',(413,1269),dark)
        panel.paste(body)
        panel.paste(face,(0,846))
        panels.append((label+'   /   Standing   /   1 m',panel))
    grid('S3_lineup',4,panels)
if __name__=='__main__':
    for name in sys.argv[1:] or ['inputs','nine','distance','close','pairs','gear','action','lineup']:
        globals()[name]()
