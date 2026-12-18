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
stats['inputs']=json.loads((work/'inputs.json').read_text())
stats['iou']={}
stats['raw_iou']={}
stats['rows']={}
sheet=Image.new('RGB',(960,2400))
# Narrow masks on the master, just the wisps in front of the ears. Both alphas
# are measured on the same valid pixels. Keep the unmasked scores as a check.
wisps={
    6:[[(383,497),(408,484),(416,614),(400,590)],[(852,485),(879,511),(861,607)]],
    7:[[(437,466),(475,448),(477,591),(505,707),(462,650),(446,596)]],
    8:[[(515,466),(565,496),(565,638),(530,730),(540,612)]],
    10:[[(673,495),(720,467),(683,612),(694,733),(660,634)]]
}
stats['shoulder_pct']={}
from scipy.spatial import cKDTree
def outline(mask):
    # Both external contours. A one-row horizontal residual is unstable on sloping shoulders.
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])
def distance(a,b,top,h):
    contour=outline(a)
    z=(1-(contour[:,0]-top)/h)*1649.7
    return cKDTree(outline(b)).query(contour[(z>=1300)&(z<=1510)])[0].max()*100/h
stats['landmarks']={}
# Follow the shadow along the jaw where skin meets skin and the gradient is weak.
jaw={
    6:[(418,608),(433,675),(454,721),(495,761),(539,791),(595,816),(641,824),
       (686,819),(728,801),(773,770),(804,732),(829,684),(847,608)],
    7:[(442,591),(463,642),(490,691),(538,733),(598,766),(651,788),(707,804),
       (749,809),(780,804),(805,786)],
    8:[(319,810),(364,803),(419,792),(471,772),(525,746),(562,717),(590,676),(608,626)],
    10:[(602,627),(627,674),(664,719),(700,748),(755,774),(802,793),(857,808),(907,817)]
}
def features(i,clay,master,marks):
    # Gradient maxima trace the master's feature lines. Coral crosses are the reference,
    # green circles are the projections, both at the same camera as the clay.
    canvas=background(clay)
    g=np.array(background(master).convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    mag=np.hypot(*np.gradient(g))
    mask=Image.fromarray(np.uint8(np.clip((mag-3)*20,0,180)))
    canvas.paste((248,176,81),(0,0,*canvas.size),mask)
    draw=ImageDraw.Draw(canvas)
    draw.line(jaw[i],fill='#f8b051',width=2,joint='curve')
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


for src in sorted((P/'references_hd').glob('[0-9][0-9]_*.png')):
    file=src.name
    i=int(file[:2])
    if 'marks' in sys.argv and i<6:continue
    if i==5 or (quick and not (work/file).exists()): continue
    master=Image.open(src).convert('RGBA')
    if not quick:assert (work/file).stat().st_mtime>=(work/'fmp_astra.blend').stat().st_mtime
    raw=Image.open(work/file).convert('RGBA')
    if not quick:assert raw.height==(1200 if i<5 else 1254)
    if i>5:
        if quick:raw=raw.resize(master.size)
        assert raw.size==master.size
        for col,im in enumerate((master,raw)):
            grey=background(im).convert('L').resize((480,480),Image.Resampling.LANCZOS)
            sheet.paste(grey,(480*col,(i-6)*480))
    clay=align(raw,master) if i<5 else raw
    a,b=[np.array(im)[:,:,3]>127 for im in (master,clay)]
    stats['raw_iou'][file]=float((a&b).sum()/(a|b).sum())
    if i in wisps:
        valid=Image.new('1',master.size,1)
        for polygon in wisps[i]:ImageDraw.Draw(valid).polygon(polygon,fill=0)
        a &= np.asarray(valid)
        b &= np.asarray(valid)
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
        features(i,clay,master,result).save(out/('features_'+file))
        stats['landmarks'][file]=result
    if 'marks' in sys.argv:continue
    background(raw).save(out/('clay_'+file))
    Image.blend(background(clay),background(master),.5).save(out/('overlay_'+file))

if 'marks' in sys.argv:sys.exit()
sheet.save(out/'head_pairs.png')
if quick:sys.exit()

extras=['bow','apron','cap','lineup','comparison']
extras.extend('open_'+v+'_'+s for v in ('back','palm','side') for s in ('left','right'))
extras.extend('neck_'+v+'_'+s for v in ('up','down') for s in ('nape','throat'))
extras.extend('shoulder_'+v+'_'+s for v in ('hang','reach') for s in ('front','back','side'))
extras.extend('layer_'+v+'_'+s for v in ('0','30') for s in ('front','side'))
blend=work/'fmp_astra.blend'
stats['blend_sha256']=hashlib.sha256(blend.read_bytes()).hexdigest()
for name in extras:
    picture=work/(name+'.png')
    assert picture.stat().st_mtime>=blend.stat().st_mtime, name
    background(Image.open(picture).convert('RGBA')).save(out/picture.name)

trial=stats['trials']=json.loads((work/'trial.json').read_text())
section=json.loads((work/'sections.json').read_text())
v=surface['v'].astype(float)*1000
mirrored=cKDTree(v).query(v*np.array([-1,1,1]))[0]
by_part={}
for part in stats['material_triangles']:
    subset=mirrored[np.unique(surface['tri'][surface['tag']==part])]
    by_part[part]=dict(p99_mm=round(float(np.percentile(subset,99)),5),max_mm=round(float(subset.max()),5))
stats['symmetry_by_part']=by_part
# Recheck lengths on both finished hands after the smoothing and mirroring steps.
lengths=[]
for digit in json.loads((work/'rings.json').read_text()):
    centres=[v[row].mean(0) for row in digit]
    lengths.append(float(np.linalg.norm(np.diff(centres,axis=0),axis=1).sum()))
stats['final_digit_mm']=lengths
assert np.allclose(lengths[:5],lengths[5:],atol=.01)
assert np.allclose(lengths[:5],stats['finger_mm'],atol=.2)
stats['finger_mm']=lengths[:5]
stats['finger_ratios']=[round(x/lengths[2],4) for x in lengths[:5]]
front=v[section['apron']]
depth=np.linalg.norm(front-v[section['reverse']],axis=-1)
width=np.ptp(front[-1,:,0])
skirt=np.ptp(v[section['skirt'][len(front)-1],0])
stats['apron']=dict(thickness_mm=[depth.min(),np.median(depth),depth.max()],width_mm=width,
                    width_pct=100*width/skirt,bottom_z_mm=front[-1,:,2].mean())
# Top to chin in the two unposed masters, both at their actor scale.
pfem=json.loads((P.parent/'mm6_pfem_astra/work/mesh.json').read_text())
head=(stats['height_m']-stats['landmarks_mm']['chin'][2]/1000)*105.6564
other=(pfem['height_m']-pfem['landmarks_mm']['chin'][2]/1000)*106.6034
stats['head_units']=dict(fmp=head,pfem=other,delta_pct=(head/other-1)*100)
stats['reference_ratios']=[.8244,.9071,1.,.9415,.7684]
from likeness import measure
import stance
extra=stats['review_metrics']=measure(stats)
print('Extended checks',{k:v for k,v in extra.items() if k!='jaw_and_neck'},trial['hang'])
(out/'gate.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')

assert extra['width_error_pct']<=2 and extra['corner_error_pct']<=1
assert all(x['error_pct']<=2 for x in extra['face_width'].values())
assert extra['roots']['max_angle_deg']<=45 and extra['roots']['max_height_mm']<=8
assert max(extra[i]['max_pct'] for i in ('8','10'))<=1.5
assert max(abs(trial['hang']['widths']-stance.targets))<=.02
assert stats['height_m']==1.6497 and stats['floor_m']==0 and abs(head/other-1)<=.03
assert stats['triangles']<=12000 and stats['connected'] and min(stats['component_volumes_m3'])>0
for k in ('hair_inside','inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
          'inconsistent','loose','zero_area','self_intersections','open_hair_edges'):
    assert stats[k]==0,k
assert stats['dihedral'] and all(t['maximum_deg']<=35 for t in stats['dihedral'].values())
assert len(stats['digit_branch_sizes'])==10
assert max(abs(np.subtract(stats['finger_ratios'],stats['reference_ratios'])))<=.035
assert len(stats['iou'])==10 and len(stats['landmarks'])==4
for file,x in stats['iou'].items():
    i=int(file[:2])
    if i in (1,2,3,4):assert x>=.90,(file,x)
    if i in points:
        assert x>=.93,(file,x)
        marks=stats['landmarks'][file]
        assert len(marks)>=30 and max(t['error_pct'] for t in marks.values())<=2.5
assert front.shape==(9,9,3) and abs(np.median(depth)-4)<.2
assert len(trial)==12 and len(trial['layers'])==4
for name,t in trial.items():
    if name=='layers':
        for layer in t.values():
            assert layer['samples']==162 and layer['crossings']==0 and layer['thigh_clearance_mm']>0
            assert layer['inner_gap_mm'][0]>=5 and layer['inner_gap_mm'][1]<=15 and layer['outer_gap_mm'][0]>0
    else:
        assert t['intersections']==0 and t['min_area_mm2']>0 and t.get('min_tail_clearance_mm',1)>0,name
assert abs(trial['reach']['measured_flex_deg']-60)<.1
for pose in ('hang','reach'):
    assert min(trial[pose][tag+'_clearance_mm'] for tag in ('sleeve','hand'))>0
print('Stage 1 checks passed.',stats['head_units'],stats['apron'])
