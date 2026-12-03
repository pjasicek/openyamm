"""Measure the body LOD silhouette at one shared pose, with the original pilot as the overlay."""
import math
from PIL import Image,ImageDraw,ImageFont
from review_mesh import *

def silhouette(a,faces,palette,view):
    pos=a['POSITION']; hom=np.column_stack([pos,np.ones(len(pos))]); points=np.zeros((len(pos),3))
    total=np.zeros(len(pos))
    for k in ('0','1'):
        if 'JOINTS_'+k not in a:continue
        ww=a['WEIGHTS_'+k]; jj=a['JOINTS_'+k]
        blend=np.einsum('nk,nkij->nij',ww,palette[jj])
        points+=np.einsum('nij,nj->ni',blend,hom)[:,:3]
        total+=ww.sum(1)
    points/=np.maximum(1e-10,total[:,None])
    x=points[:,0]*math.cos(view)-points[:,2]*math.sin(view)
    px=np.rint(np.column_stack([128+x*148,265-points[:,1]*148])).astype(int)
    out=Image.new('1',(256,280))
    draw=ImageDraw.Draw(out)
    for tri in px[faces].reshape(-1,6).tolist():draw.polygon(tri,fill=1)
    return np.asarray(out)

before=Glb(BODY);after=Glb(EXPORT/BODY.name);m=Model(after)
original={x['name']:x for x in before.json['meshes']}
w=m.world(m.sample('Standing',0))
palette=w[m.joints]@m.inverse_binds
rows=[]
im=Image.new('RGB',(1024,3*304),'#181c21');draw=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
for level,mesh in enumerate(after.json['meshes'][:4]):
    other=original[mesh['name']]
    for j,(label,angle) in enumerate([('front',0),('three-quarter',.71),('side',np.pi/2)]):
        a=silhouette(*geom(before,other),palette,angle)
        b=silhouette(*geom(after,mesh),palette,angle)
        union=np.count_nonzero(a|b); overlap=np.count_nonzero(a&b)/union
        rgb=np.full((*a.shape,3),[24,28,33],dtype='B')
        rgb[a&b]=[195,198,193];rgb[a&~b]=[253,141,86];rgb[b&~a]=[65,194,225]
        im.paste(Image.fromarray(rgb),(level*256,j*304+24))
        draw.text((level*256+8,j*304+4),f'LOD{level}   {label}   {overlap:.1%}',font=font,fill='white')
        rows.append(dict(lod=level,view=label,iou=overlap))
im.save(P/'review/lod-silhouettes.png')
(P/'review/metrics/lod-silhouettes.json').write_text(json.dumps(dict(body_sha256=hashlib.sha256((EXPORT/BODY.name).read_bytes()).hexdigest(),
    reference_sha256=hashlib.sha256(BODY.read_bytes()).hexdigest(),pose='candidate Standing at 0 s, body only',rows=rows),indent=2)+'\n')

# Compare the rigid props in their original socket space. Clip only the portion buried behind the registered plate.
anchors=json.loads((P/'review/metrics/arrow-anchors.json').read_text())
props=[('Sword',PROPS[0],PROPS[0],None),*[(n,PROPS[1],v['file'],v) for n,v in anchors.items()]]
im=Image.new('RGB',(960,9*110),'#181c21'); draw=ImageDraw.Draw(im); prop_rows=[]
for row,(node,oldfile,newfile,anchor) in enumerate(props):
    old=Glb(SOURCE/oldfile);new=Glb(EXPORT/newfile)
    for lod in range(4):
        meshes=[]
        for current,asset in enumerate((old,new)):
            attrs,idx=geom(asset,asset.json['meshes'][lod]); pos=attrs['POSITION'].astype(float)
            polys=pos[idx]
            if anchor:
                origin=np.array(anchor['native_entry']);axis=np.array(anchor['axis'])
                if current: polys+=origin
                else:
                    sign=1 if node=='Arrows' else -1
                    polys=polys[sign*polys[:,:,0].mean(1)>0]
                trimmed=[]
                for triangle in polys:
                    cut=[]
                    for a,b in zip(triangle,np.roll(triangle,-1,axis=0)):
                        da=(a-origin)@axis; db=(b-origin)@axis
                        if da>=0:cut.append(a)
                        if (da>=0)!=(db>=0):cut.append(a+(b-a)*da/(da-db))
                    if len(cut)>=3:trimmed.append(np.asarray(cut))
                polys=trimmed
            meshes.append(polys)
        for view,angle in enumerate([0,.71,np.pi/2]):
            co,si=np.cos(angle),np.sin(angle)
            def project(q):return np.stack([q[:,1],q[:,0]*co-q[:,2]*si],axis=1)
            ref=project(np.concatenate(meshes[0]));lo=ref.min(0);hi=ref.max(0)
            scale=min(215/max(.001,(hi-lo)[0]),72/max(.001,(hi-lo)[1]))
            masks=[]
            for polys in meshes:
                out=Image.new('1',(240,86)); pen=ImageDraw.Draw(out)
                for q in polys:
                    xy=np.rint((project(q)-(lo+hi)/2)*scale+[120,43]).astype(int)
                    pen.polygon(xy.reshape(-1).tolist(),fill=1)
                masks.append(np.asarray(out))
            a,b=masks;iou=float((a&b).sum()/(a|b).sum())
            rgb=np.full((*a.shape,3),[24,28,33],dtype='B')
            rgb[a&b]=[195,198,193];rgb[a&~b]=[253,141,86];rgb[b&~a]=[65,194,225]
            label=['front','oblique','side'][view]; x=lod*240;y=(row*3+view)*110
            im.paste(Image.fromarray(rgb),(x,y+21)); draw.text((x+3,y+1),f'{node} L{lod} {label} {iou:.0%}',font=font,fill='white')
            prop_rows.append(dict(node=node,lod=lod,view=label,iou=iou))
im.save(P/'review/prop-silhouettes.png')
(P/'review/metrics/prop-silhouettes.json').write_text(json.dumps(dict(comparison='corresponding native prop LOD, visible shaft beyond entry plane',rows=prop_rows),indent=2)+'\n')
