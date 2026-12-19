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
hair=surface['tri'][surface['tags']=='Hair']
from collections import Counter
edges=Counter(tuple(sorted((u,v))) for f in hair for u,v in zip(f,np.roll(f,1)))
stats['hair_rim_edges']=sum(n==1 for n in edges.values())
assert max(edges.values())==2 and stats['dihedrals']['Hair']['edges']==sum(n==2 for n in edges.values())
stats['inputs']=json.loads((work/'inputs.json').read_text())
stats['iou']={}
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
    z=(1-(contour[:,0]-top)/h)*1750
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


pairs_image=Image.new('RGB',(996,2490))
for src in sorted((P/'references_hd').glob('*.png')):
    file=src.name
    if quick and (not (work/file).exists() or (work/file).stat().st_mtime<(work/'cle_astra.blend').stat().st_mtime):
        continue
    i=int(file[:2])
    master=Image.open(src).convert('RGBA')
    if not quick:assert (work/file).stat().st_mtime>=(work/'cle_astra.blend').stat().st_mtime
    raw=Image.open(work/file).convert('RGBA')
    assert raw.height==(1152 if i<5 else 896) or quick
    clay=align(raw,master) if i<5 else raw.resize(master.size,Image.Resampling.LANCZOS)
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
    if i>=6:
        ref=background(master)
        ref.paste(ref.convert('L').convert('RGB'),mask=master.getchannel('A'))
        pairs_image.paste(ref.resize((498,498)),(0,498*(i-6)))
        pairs_image.paste(background(raw).resize((498,498)),(498,498*(i-6)))
    background(raw).save(out/('clay_'+file))
    Image.blend(background(clay),background(master),.5).save(out/('overlay_'+file))
if quick or 'portraits' in sys.argv:sys.exit(0)

pairs_image.save(out/'head_pairs.png')
images=[name+'_'+v+'_'+s for name in ('open','fist') for v in ('back','palm','thumb','little')
        for s in ('left','right')]
images+=[group+'_'+v for group in ('arm','leg') for v in ('front','back','side')]
images+=['neck_'+pose+'60_'+v for pose in ('up','down','level') for v in ('throat','nape')]
images+=['standing','comparison','lineup','inside','staff','finial']
for name in images:
    path=work/(name+'.png')
    assert path.stat().st_mtime>=(work/'cle_astra.blend').stat().st_mtime,path
    if name.startswith('arm_') or name in ('staff','standing','finial'):
        assert path.stat().st_mtime>=(work/'cle_staff_astra.blend').stat().st_mtime,path
    background(Image.open(path).convert('RGBA')).save(out/path.name)
stats['staff']=json.loads((work/'staff.json').read_text())
stats['staff']['blend_sha256']=hashlib.sha256((work/'cle_staff_astra.blend').read_bytes()).hexdigest()
stats['trials']=json.loads((work/'trial.json').read_text())
stats['hands']=json.loads((work/'grip.json').read_text())
stats['binding_scale']=110
stats['lineup_scales']=dict(pfem=106.6034,pman=101.19956,cle=110,gua=107.27)
scale=1578/1750
stats['authoring_height_m']=stats.pop('height_m')
stats['height_m']=round(stats['authoring_height_m']*scale,6)
stats['sprite_height_units']=stats['height_m']*110
stats['landmarks_authoring_mm']=stats.pop('landmarks_mm')
for field in ('shortest_edge_mm','symmetry_p99_mm','symmetry_max_mm','symmetry_max_off_belt_mm'):
    stats[field]*=scale
stats['min_triangle_mm2']*=scale**2
stats['component_volumes_m3']=[v*scale**3 for v in stats['component_volumes_m3']]
stats['digit_lengths_mm']=[v*scale for v in stats['digit_lengths_mm']]
for hand in stats['hands']['shaft'].values():
    for key in ('min_gap_mm','palm_mm'):hand[key]*=scale
    hand['digit_mm']=[v*scale for v in hand['digit_mm']]
# Hsiao et al., Hand Anthropometry of U.S. Firefighters, table 2, male means.
male=np.array([70.8,75.8,83.8,79.6,65.2])
model=np.array(stats['digit_lengths_mm']).reshape(2,5)
ratios=model/model[:,2,None]
error=float(np.abs(ratios-male/male[2]).max())
stats['finger_ratios']=dict(sample_mm=male.tolist(),reference=(male/male[2]).tolist(),
                            hands=ratios.tolist(),max_abs_error=error)
stats['reopened']=json.loads((work/'verified.json').read_text())
saved=stats['reopened']['Cleric']
assert saved['different_triangles']==0 and saved['triangles']==stats['triangles'] and saved['tips']==stats['tips_after_cuts']
assert saved['height_m']==stats['height_m']
# Record deviations separately to distinguish the belt and folds from the body.
v=surface['v']*scale
section=json.loads((work/'sections.json').read_text())
rings=json.loads((work/'rings.json').read_text())
h=np.array([.048,-.262,-.964])
h/=np.linalg.norm(h)
n=np.cross(h,[.26,.97,.04])
across=np.cross(n/np.linalg.norm(n),h)
closed=np.load(work/'fists.npy')*scale
for i,side in enumerate(('left','right')):
    x=closed@(across*[-1 if i else 1,1,1])
    gaps=[]
    for row in list(zip(*rings[5*i+1:5*i+5]))[1:6]:
        gaps.append([round(float(x[b].min()-x[a].max()),4) for a,b in zip(row,row[1:])])
    stats['hands']['shaft'][side]['lateral_gaps_mm']=gaps
    assert np.max(gaps)<=1.5
wrist=section['sleeve'][-1]
stats['wrist_to_palm']=float(np.ptp(v[wrist]@across)/np.ptp(v[wrist[-1]+np.arange(1,63)]@across))
sets=dict(head=['Hair','Brow','Face','Neck','Ear','Lip','Eye','Iris','Pupil','Lash','Limbus'],
          hands=['Nail','Hand'],waist=['Belt','Brass','Tongue'],skirt=['Skirt','Lining'],
          cloak=['Cloak','Piping','Inner','Collar'],legs=['Shoe','Sole','Trousers'],upper=['Tunic','Sleeve','Cuff'])
stats['symmetry_by_region_mm']={}
for region,tags in sets.items():
    p=v[np.unique(surface['tri'][np.isin(surface['tags'],tags)])]
    delta=cKDTree(p).query(p*[-1,1,1])[0]
    stats['symmetry_by_region_mm'][region]=np.percentile(delta,[50,99,100]).round(4).tolist()
stats['blend_sha256']=hashlib.sha256((work/'cle_astra.blend').read_bytes()).hexdigest()
(out/'gate.json').write_text(json.dumps(stats,indent=2))

assert max(stats['shoulder_pct'].values())<=1.5
assert len(stats['iou'])==10 and len(stats['landmarks'])==4
for file,x in stats['iou'].items():
    if int(file[:2]) in (1,2,3,4):assert x>=.90
    if file in stats['landmarks']:assert x>=.93
assert all(len(p)>=30 and max(m['error_pct'] for m in p.values())<=2.5 for p in stats['landmarks'].values())
assert stats['triangles']<=12000 and stats['floor_m']==0 and stats['height_m']==1.578
assert min(stats['component_volumes_m3'])>0
assert not any(stats[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                   'loose','inconsistent','zero_area','self_intersections'))
assert not any(d['over_35'] for d in stats['dihedrals'].values())
assert len(stats['tips_after_cuts'])==10 and error<=.035

assert 1400<=stats['material_triangles']['Hair']<=2200
assert stats['staff']['triangles']==stats['reopened']['Staff']['triangles']<=900
assert len(stats['trials'])==8
for result in stats['trials'].values():
    assert result['intersections']==0 and result['min_area_mm2']>0
for result in stats['hands']['shaft'].values():
    assert not result['shaft_hits'] and not result['hand_self_hits'] and result['palm_mm']<1.
    assert min(result['wrap_deg'][1:])>=150 and max(result['digit_mm'][1:])<.2
print('Stage 1 checks passed')
