"""Stage 1 gate. The alphas come from the same raw frames as the review pictures."""
from pathlib import Path
import math
import json
import hashlib
from PIL import Image, ImageFilter, ImageDraw
from cameras import points, projections, cut
import numpy as np
P=Path(__file__).resolve().parents[1]
import sys
final='prepaint' in sys.argv
out=P/('review/s3' if final else 'review')
out.mkdir(exist_ok=True)
work=P/'work'
if final:
    stats=json.loads((out/'bind.json').read_text())
    d=np.load(work/'bound.npz')
    surface=dict(v=d['v']*1000,tri=d['tri'],tags=d['tag'])
    work=work/'prepaint'
else:
    stats=json.loads((work/'mesh.json').read_text())
    stats['inputs']=json.loads((work/'inputs.json').read_text())
    stats['hands']=json.loads((work/'trial.json').read_text())
    surface=np.load(work/'surface.npz')
stats['iou']={}
stats['rows']={}
stats['shoulder_pct']={}
from scipy.spatial import cKDTree
# Vertices at the two ends of each binding edge. The hem and yoke share this closed strip.
v=surface['v']
bind=surface['tri'][surface['tags']=='Coif trim']
seam=set()
for a,b in zip(bind.T,np.roll(bind,1,1).T):
    for i,j in zip(a,b):
        if max(v[i,2],v[j,2])<1580 and np.linalg.norm(v[i,:2]-v[j,:2])<.001:
            seam.add(tuple(sorted((i,j))))
assert len(seam)==40
stats['binding_mm']=max(float(np.linalg.norm(v[i]-v[j])) for i,j in seam)
assert stats['binding_mm']<=4
def outline(mask):
    # Both external contours. A one-row horizontal residual is unstable on sloping shoulders.
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])
def distance(a,b,top,h):
    contour=outline(a)
    z=(1-(contour[:,0]-top)/h)*1870
    return cKDTree(outline(b)).query(contour[(z>=1360)&(z<=1570)])[0].max()*100/h
stats['landmarks']={}
def features(clay,master,marks):
    # Gradient maxima trace the master's feature lines. Coral crosses are the reference,
    # green circles are the projections, both at the same camera as the clay.
    canvas=background(clay)
    g=np.array(background(master).convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    mag=np.hypot(*np.gradient(g))
    mask=Image.fromarray(np.uint8(np.clip((mag-3)*20,0,180)))
    canvas.paste((248,176,81),(0,0,*canvas.size),mask)
    draw=ImageDraw.Draw(canvas)
    for m in marks.values():
        u,v=m['reference']
        x,y=m['projection']
        draw.line((x,y,u,v),fill='#c0d0e0')
        draw.ellipse((x-5,y-5,x+5,y+5),outline='#32e6bc',width=2)
        draw.line((u-5,v,u+5,v),fill='#ff5669',width=2)
        draw.line((u,v-5,u,v+5),fill='#ff5669',width=2)
    return canvas

def box(im):
    x,y,r,b=im.getchannel('A').point(lambda i:255*(i>127)).getbbox()
    return (x+r)/2,y,b-y

def align(im,target):
    # A uniform scale, centring the bounding boxes. No per-axis stretch or local warps.
    x,y,h=box(im)
    tx,ty,th=box(target)
    s=h/th
    return im.transform(target.size,Image.Transform.AFFINE,(s,0,x-tx*s,0,s,y-ty*s),Image.Resampling.BICUBIC)

def background(im):
    canvas=Image.new('RGB',im.size,(45,49,55))
    canvas.paste(im,mask=im.getchannel('A'))
    return canvas


for src in sorted((P/'references_hd').glob('*.png')):
    file=src.name
    i=int(file[:2])
    if final and i not in points:continue
    master=Image.open(src).convert('RGBA')
    raw=Image.open(work/file).convert('RGBA')
    assert raw.height==(1536 if i<5 else 1254)
    clay=align(raw,master) if i<5 else raw
    a,b=[np.array(im)[:,:,3]>127 for im in (master,clay)]
    iou=float((a&b).sum()/(a|b).sum())
    stats['iou'][file]=iou
    _,y,h=box(master)
    if i in (1,2,3,4):
        stats['shoulder_pct'][file]=max(distance(a,b,y,h),distance(b,a,y,h))
        print('Shoulder outline',file,stats['shoulder_pct'][file])
    widths=[]
    for j in np.linspace(y,y+h-1,24).round().astype(int):
        r,m=int(b[j].sum()),int(a[j].sum())
        widths.append(dict(row=int(j),master_px=m,render_px=r,delta_pct=round(100*(r-m)/m,2) if m else None))
    stats['rows'][file]=widths
    print(file,round(iou,5))
    if i in points:
        result={}
        proj=projections(i,stats)|cut(i,surface)
        for name,ref in points[i].items():
            xy=proj[name]
            result[name]=dict(reference=ref,projection=[round(float(k),2) for k in xy],
                              error_pct=round(math.dist(xy,ref)/h*100,4))
        print(len(result),'points, worst',max((v['error_pct'],k) for k,v in result.items()))
        features(clay,master,result).save(out/('features_'+file))
        stats['landmarks'][file]=result
    background(raw).save(out/('clay_'+file))
    Image.blend(background(clay),background(master),.5).save(out/('overlay_'+file))

if final:
    for side in ['L','R']:
        name='hand_'+side+'.png'
        background(Image.open(work/name)).save(out/name)
    assert len(stats['landmarks'])==4 and min(stats['iou'].values())>=.93
    assert all(len(p)>=20 and max(m['error_pct'] for m in p.values())<=2.5 for p in stats['landmarks'].values())
    stats['blend_sha256']=hashlib.sha256((work.parent/'rig.blend').read_bytes()).hexdigest()
    (out/'head_gate.json').write_text(json.dumps(stats,indent=2))
    sys.exit(0)

for view in ['open_back','open_palm','open_side','fist_thumb','fist_knuckles']:
    for side in ['left','right']:
        name=view+'_'+side+'.png'
        im=Image.open(work/name)
        assert im.size==(900,900)
        background(im).save(out/name)
for name in ['collar','standing']:
    background(Image.open(work/(name+'.png'))).save(out/(name+'.png'))
canvas=Image.new('RGB',(2048,1536))
for j,name in enumerate(['standing','installed']):
    frame=background(Image.open(work/(name+'.png')))
    assert frame.size==(1024,1536)
    canvas.paste(frame,(1024*j,0))
canvas.save(out/'comparison.png')

if (out/'before_1b').exists():
    pairs=[('clay_06_head_front',(365,472,890,764)),('collar',(151,546,1001,991)),
           ('clay_02_back',(263,224,857,501)),('clay_01_front',(278,857,842,1502)),
           ('clay_03_left',(378,1190,749,1510))]
    sheet=Image.new('RGB',(1708,sum(y1-y0+8 for name,(x0,y0,x1,y1) in pairs)),(28,32,36))
    y=0
    for name,b in pairs:
        for i,path in enumerate([out/'before_1b',out]):
            im=Image.open(path/(name+'.png')).crop(b)
            sheet.paste(im,(i*858+(850-im.width)//2,y))
        y+=im.height+8
    sheet.save(out/'changes_1b.png')
# Hsiao et al., Hand Anthropometry of U.S. Firefighters, table 2, male means.
male=np.array([70.8,75.8,83.8,79.6,65.2])
model=np.array(stats['digit_lengths_mm']).reshape(2,5)
ratios=model/model[:,2,None]
error=float(np.abs(ratios-male/male[2]).max())
stats['finger_ratios']=dict(sample_mm=male.tolist(),reference=(male/male[2]).tolist(),
                            hands=ratios.tolist(),max_abs_error=error)
stats['blend_sha256']=hashlib.sha256((work/'model.blend').read_bytes()).hexdigest()
(out/'gate.json').write_text(json.dumps(stats,indent=2))
assert max(stats['shoulder_pct'].values())<=1.5
assert len(stats['iou'])==10 and len(stats['landmarks'])==4
for file,x in stats['iou'].items():
    if int(file[:2]) in (1,2,3,4):assert x>=.90
    if file in stats['landmarks']:assert x>=.93
assert all(len(p)>=20 and max(m['error_pct'] for m in p.values())<=2.5 for p in stats['landmarks'].values())
assert stats['triangles']<=12000 and stats['floor_m']==0 and stats['connected']
assert stats['component_volumes_m3'][0]>0
assert not any(stats[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                   'loose','inconsistent','zero_area','self_intersections'))
assert not any(d['over_35'] for d in stats['dihedrals'].values())
assert len(stats['tips_after_cuts'])==10 and error<=.035
assert stats['hands']['standing']['halberd_hits']==0 and abs(stats['hands']['standing']['butt_m'])<1e-5
for t in (stats['hands']['38mm'],stats['hands']['shaft']):
    for result in t.values():
        assert not result['shaft_hits'] and not result['hand_self_hits'] and result['palm_mm']<1.
print('Stage 1 checks passed')
