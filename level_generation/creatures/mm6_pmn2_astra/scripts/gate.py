"""Stage 1 gate. The alphas come from the same raw frames as the review pictures."""
from pathlib import Path
import math
import json
import hashlib
from PIL import Image, ImageFilter, ImageDraw

from cameras import points, projections, height
import numpy as np
P=Path(__file__).resolve().parents[1]
import sys
quick='quick' in sys.argv
out=P/('work' if quick else 'review')
work=P/'work'
stats=json.loads((work/'mesh.json').read_text())
surface=np.load(work/'surface.npz')
from collections import Counter
for tag in ('Hair','Beard'):
    group=surface['tri'][surface['tags']==tag]
    edges=Counter(tuple(sorted((u,v))) for f in group for u,v in zip(f,np.roll(f,1)))
    stats[tag.lower()+'_rim_edges']=sum(n==1 for n in edges.values())
    assert max(edges.values())==2 and stats['dihedrals'][tag]['edges']==sum(n==2 for n in edges.values())
stats['inputs']=json.loads((work/'inputs.json').read_text())
stats['iou']={}
stats['profile_max_pct']={}
stats['rows']={}
stats['shoulder_pct']={}
from scipy.spatial import cKDTree
def outline(mask):
    # Both external contours. A one-row horizontal residual is unstable on sloping shoulders.
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])
def distance(a,b,top,h):
    contour=outline(a)
    z=(1-(contour[:,0]-top)/h)*1800
    return cKDTree(outline(b)).query(contour[(z>=1300)&(z<=1510)])[0].max()*100/h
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


pairs=Image.new('RGB',(1254,3135))
for src in sorted((P/'references_hd').glob('[01]*.png')):
    file=src.name
    i=int(file[:2])
    master=Image.open(work/('matte_'+file)).convert('RGBA')
    if not quick:assert (work/file).stat().st_mtime>=(work/'pmn2_astra.blend').stat().st_mtime
    raw=Image.open(work/file).convert('RGBA')
    if quick and i>5:raw=raw.resize(master.size)
    else:assert raw.height==(1536 if i<5 else 1254) or quick
    clay=align(raw,master) if i<5 else raw
    a,b=[np.array(im)[:,:,3]>127 for im in (master,clay)]
    iou=float((a&b).sum()/(a|b).sum())
    stats['iou'][file]=iou
    # Compare every scanline down to the last row of the beard before the jump to the throat.
    if i in (8,10):
        step=1 if i==8 else -1
        rows=slice(270 if i==8 else 255,1092 if i==8 else 1075)
        offset=abs(a[rows,::step].argmax(1)-b[rows,::step].argmax(1))
        print('Profile',file,offset.max(),np.flatnonzero(offset>15)[:25]+rows.start)
        stats['profile_max_pct'][file]=100*int(offset.max())/height[i]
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
    if i>=6:
        for j,im in enumerate((background(master).convert('L'),background(clay))):
            pairs.paste(im.resize((627,627),Image.Resampling.LANCZOS),(j*627,(i-6)*627))
    if i in points:
        result={}
        proj=projections(i,stats)
        for name,ref in points[i].items():
            # The right cheek faces the camera in 10. Midline landmarks have a single vertex.
            key=name+'_R' if i==10 and name+'_R' in proj else name
            xy=proj[key]
            result[name]=dict(vertex=stats['landmark_vertices'][key],reference=ref,projection=[round(float(k),2) for k in xy],
                              error_pct=round(math.dist(xy,ref)/height[i]*100,4))
        print(len(result),'points, worst',max((v['error_pct'],k) for k,v in result.items()))
        if quick: print(' '.join(f"{k} {int(m['projection'][0]-m['reference'][0])}/{int(m['projection'][1]-m['reference'][1])}" for k,m in result.items() if m['error_pct']>1.8))
        features(clay,master,result).save(out/('features_'+file))
        stats['landmarks'][file]=result
    background(raw).save(out/('clay_'+file))
    Image.blend(background(clay),background(master),.5).save(out/('overlay_'+file))
if quick:sys.exit(0)
pairs.save(out/'head_pairs.png')

def frame(name,size):
    file=work/(name+'.png')
    assert file.stat().st_mtime>=(work/'pmn2_astra.blend').stat().st_mtime
    im=Image.open(file).convert('RGBA')
    assert im.size==size
    return im

for view in ['open_back','open_palm','open_side','fist_thumb','fist_knuckles']:
    for side in ['left','right']:
        name=view+'_'+side
        background(frame(name,(900,900))).save(out/(name+'.png'))
for group,poses,sides in [('shoulder',('carry','hang','lift'),('front','back','side')),
                          ('neck',('up60','down60','up-60','down-60'),('throat','nape'))]:
    for pose in poses:
        for side in sides:
            name=f'{group}_{pose}_{side}'
            background(frame(name,(850,850))).save(out/(name+'.png'))

background(frame('lift_staff',(1420,752))).save(out/'lift_staff.png')
from PIL import ImageFont
lineup=background(frame('lineup',(2220,978)))
draw=ImageDraw.Draw(lineup)
font=ImageFont.truetype('DejaVuSans.ttf',20)
for x,name in zip((-1.865,-.96,0,.83,1.67),('Woman','Guard','Mage  /  Astra','Man','Mage  /  installed')):
    draw.text((1110+(x+.104)*2220/4.61,957),name,fill='#d1d3d4',anchor='mm',font=font)
lineup.save(out/'lineup.png')
sprite=Image.open(P.parent/'mm6_pmn2/native/pmn2sta0.png').convert('RGBA')
sprite=sprite.crop(sprite.getchannel('A').getbbox())
pose=frame('standing',(720,1100))
_,top,h=box(pose)
sprite=sprite.resize((round(sprite.width*h/sprite.height),h),Image.Resampling.NEAREST)
standing=Image.new('RGB',(sprite.width+790,1100),(45,49,55))
standing.paste(sprite,(38,top),sprite)
standing.paste(background(pose),(sprite.width+70,0))
standing.save(out/'standing.png')

# A heel and forefoot at the floor on each side.
sole=surface['v'][np.unique(surface['tri'][surface['tags']=='Sole'])]
stats['floor_contacts']={}
for side,sign in [('left',1),('right',-1)]:
    contact=sole[(sole[:,0]*sign>0)&(abs(sole[:,2])<.001)]
    stats['floor_contacts'][side]=dict(vertices=len(contact),span_mm=float(np.ptp(contact[:,1])))
    assert len(contact)>=4 and np.ptp(contact[:,1])>195
stats['staff']=json.loads((work/'staff.json').read_text())
stats['trials']=json.loads((work/'trial.json').read_text())
stats['hands']=json.loads((work/'grip.json').read_text())
stats['sprite_height_units']=257*.699997
stats['binding_scale']=stats['sprite_height_units']/stats['height_m']
# Hsiao et al., Hand Anthropometry of U.S. Firefighters, table 2, male means.
male=np.array([70.8,75.8,83.8,79.6,65.2])
model=np.array(stats['digit_lengths_mm']).reshape(2,5)
ratios=model/model[:,2,None]
error=float(np.abs(ratios-male/male[2]).max())
stats['finger_ratios']=dict(sample_mm=male.tolist(),reference=(male/male[2]).tolist(),
                            hands=ratios.tolist(),max_abs_error=error)
stats['blend_sha256']=hashlib.sha256((work/'pmn2_astra.blend').read_bytes()).hexdigest()
(out/'gate.json').write_text(json.dumps(stats,indent=2))
assert max(stats["profile_max_pct"].values())<=1.5
assert max(stats['shoulder_pct'].values())<=1.5
assert len(stats['iou'])==10 and len(stats['landmarks'])==4
for file,x in stats['iou'].items():
    if int(file[:2]) in (0,1,2,3,4):assert x>=.90
    if file in stats['landmarks']:assert x>=.93
assert all(len(p)>=30 and max(m['error_pct'] for m in p.values())<=2.5 for p in stats['landmarks'].values())
assert stats['triangles']<=12000 and stats['floor_m']==0 and stats['height_m']==1.8
assert len(stats['components'])==7 and stats['staff']['connected'] and stats['staff']['triangles']<=600
assert abs(stats['staff']['length_m']/stats['height_m']-.94)<.01
for mesh in (stats,stats['staff']):
    assert min(mesh['component_volumes_m3'])>0
    assert not any(mesh[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                   'loose','inconsistent','zero_area','self_intersections'))
    assert not any(d['over_35'] for d in mesh['dihedrals'].values())
assert len(stats['tips_after_cuts'])==10 and error<=.035
assert 2000<=sum(stats['material_triangles'][p] for p in ('Hair','Beard'))<=2800
assert len(stats['trials'])==11 and stats['trials']['lift']['guiding_hand_mm']<1.
for result in stats['trials'].values():
    assert result['intersections']==result['staff_hits']==0 and result['min_area_mm2']>0
assert max(stats['trials']['carry']['wrist_bend_deg'])<=16
assert set(stats['hands']['38mm'])=={'left','right'}
for result in stats['hands']['38mm'].values():
    assert not result['shaft_hits'] and not result['staff_triangle_hits'] and not result['hand_self_hits']
    assert 0<=result['palm_mm']<1 and min(result['wrap_deg'])>=120
    assert max(result['digit_mm'])<1. and result['thumb_to_index_mm']<1.
print('Stage 1 checks passed')
