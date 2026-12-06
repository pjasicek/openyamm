"""Orthographic colour/shadow body silhouettes at the runtime screen and shadow-map sizes."""
from common import *
from PIL import Image,ImageDraw,ImageFont
armed='--with-sword' in sys.argv
weapon=Glb(SWORD) if armed else None
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
c=Image.new('RGB',(1820,6*250+75),'#1c252b');draw=ImageDraw.Draw(c)
draw.text((10,7),('Warrior and socketed sword' if armed else 'Warrior')+' silhouette at runtime size  •  grey installed  /  teal candidate extension  /  red candidate loss',font=font,fill='white')
result={};models=[Model(Glb(x)) for x in (BODY,EXPORT)]
for row,(clip,phase,direction) in enumerate([('Standing',.2,(0,0,1)),('Walking',.33,(1,.03,0)),('Attack',.718/(38/30),(-.65,.15,.75)),
        ('Sprint',.42,(.55,.14,-.82)),('Fidget',.53,(1,.03,0)),('Dead',.3,(.12,.98,.14))]):
    view=unit(np.array(direction));right=unit(np.cross([0,1,0],view));up=np.cross(view,right)
    poses=[m.world(m.sample(clip,m.clip_times(clip)[-1]*phase)) for m in models]
    def points(m,w,i):
        g=m.glb;pr=g.json['meshes'][i]['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION'])
        js=g.accessor(a['JOINTS_0']).astype(int);ws=g.accessor(a['WEIGHTS_0']);ws/=ws.sum(1)[:,None]
        pal=w[m.joints]@m.inverse_binds;mats=np.einsum('nk,nkij->nij',ws,pal[js])
        p=np.einsum('nij,nj->ni',mats[:,:3,:3],pos)+mats[:,:3,3]
        tris=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        if armed:
            socket=next(j for j,node in enumerate(g.json['nodes']) if node['name']=='Socket_Sword')
            shaft=weapon.json['meshes'][i%4]['primitives'][0];v=weapon.accessor(shaft['attributes']['POSITION'])
            wt=w[socket];v=v@wt[:3,:3].T+wt[:3,3]
            tris=np.concatenate((tris,len(p)+weapon.accessor(shaft['indices']).astype(int).reshape(-1,3)))
            p=np.concatenate((p,v))
        return np.column_stack([p@right,-p@up]),tris
    near=points(models[0],poses[0],0)[0];center=(near.max(0)+near.min(0))/2;diam=np.ptp(near,axis=0).max()
    draw.text((10,48+row*250),clip+' '+str(round(phase,3)),font=font,fill='#efefef')
    def mask(mi,l,size):
        xy,tri=points(models[mi],poses[mi],l)
        xy=np.rint((xy-center)*(size/diam)+size*.53).astype(int)
        img=Image.new('1',(int(size*1.07)+2,)*2);d=ImageDraw.Draw(img)
        for t in xy[tri].tolist():d.polygon([tuple(pt) for pt in t],fill=1)
        return np.array(img)
    x=120
    for level,(px,shpx) in enumerate(zip((480,240,96,56),(270,150,78,48))):
        for kind,n,size in [('colour',level,px),('shadow',level+4,shpx)]:
            old=mask(0,n,size);new=mask(1,n,size);ref=mask(1,0,size)
            u=(old|new).sum();key=f'{clip}/{kind}{level}';result[key]=dict(pixels=size,paired_iou=(old&new).sum()/u,
                versus_near_iou=(ref&new).sum()/(ref|new).sum())
            img=np.full((*old.shape,3),(28,37,43),'uint8');img[old&new]=[183,196,201];img[new&~old]=[60,224,184];img[old&~new]=[255,119,108]
            # Keep the actual size renders beside the overview, which fits the near columns to the contact sheet.
            tile=Image.fromarray(img);folder=ROOT/'review'/('armed-silhouettes' if armed else 'silhouettes');folder.mkdir(exist_ok=True)
            tile.save(folder/f'{clip}-{kind}{level}.png');tile.thumbnail((195,195),Image.Resampling.LANCZOS)
            c.paste(tile,(x,55+row*250));draw.text((x,251+row*250),f'{kind} {level} · {size}px',font=font,fill='white')
            x+=208
c.save(ROOT/'review'/('armed-lods.jpg' if armed else 'lods.jpg'),quality=92);save(ROOT/'review'/('armed-silhouettes.json' if armed else 'silhouettes.json'),result)
