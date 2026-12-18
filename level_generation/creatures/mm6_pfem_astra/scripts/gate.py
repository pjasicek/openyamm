"""Measure alpha and landmark agreement in the same camera frames used for review."""
from pathlib import Path
import math
import sys
import json
import hashlib
from PIL import Image, ImageFilter, ImageDraw
from landmarks import cameras, points, project
import numpy as np

P=Path(__file__).resolve().parents[1]
out=P/'review'
out.mkdir(exist_ok=True)
quick='gate' in sys.argv or 'bust' in sys.argv
work=P/'work'/'quick' if quick else P/'work'
stats=json.loads((work/'mesh.json').read_text())
refs=json.loads((P/'creature_3d_progress.json').read_text())['references_hd']
stats['iou']={}
stats['rows']={}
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

for i,file in enumerate(sorted(refs)):
    if quick and i not in (range(6,10) if 'bust' in sys.argv else range(1,5)): continue
    src=P/'references_hd'/file
    assert hashlib.sha256(src.read_bytes()).hexdigest()==refs[file]
    master=Image.open(src).convert('RGBA')
    raw=Image.open(work/file).convert('RGBA')
    if i<6:
        clay=align(raw,master)
        if i==5:
            # The clasped hero has a much narrower overall bounding box. Keep the whole A-pose in frame.
            clay=raw
            master=align(master,raw)
            # Centre the belt. The asymmetrically clasped arms shift the hero's bounding box.
            master=master.transform(raw.size,Image.Transform.AFFINE,(1,0,-16,0,1,0))
    else:
        clay=raw.resize(master.size)
        a,b=[np.array(im)[:,:,3]>127 for im in (master,clay)]
        stats['iou'][file]=float((a&b).sum()/(a|b).sum())
        print(file,'IoU',round(stats['iou'][file],5))
        if quick: Image.blend(background(clay),background(master),.5).resize(raw.size).save(work/('overlay_'+file))
    if 1<=i<=4:
        a,b=[np.array(im)[:,:,3]>127 for im in (master,clay)]
        iou=float((a&b).sum()/(a|b).sum())
        stats['iou'][file]=iou
        _,y,h=box(master)
        samples=np.linspace(y,y+h-1,24).round().astype(int)
        widths=[]
        for j in samples:
            r=int(b[j].sum())
            m=int(a[j].sum())
            widths.append(dict(row=int(j),master_px=m,render_px=r,delta_pct=round(100*(r-m)/m,2)))
        stats['rows'][file]=widths
        print(file,'rows over 3%',[r['row'] for r in widths if abs(r['delta_pct'])>3])
        print(file,round(iou,5),[round((r['render_px']-r['master_px'])*1660/h) for r in widths])
    if i in points:
        hh=cameras[i][1]
        result={}
        for name,ref in points[i].items():
            xy=project(i,stats['landmarks_mm'][name])
            result[name]=dict(reference=ref,projection=[round(k,2) for k in xy],
                              error_pct=round(math.dist(xy,ref)/hh*100,3))
        print(file,len(result),'points, worst',max((v['error_pct'],k) for k,v in result.items()))
        if not quick: features(clay,master,result).save(out/('features_'+file))
        stats['landmarks'][file]=result
    if not quick:
        background(raw).save(out/('clay_'+file))
        Image.blend(background(clay),background(master),.5).save(out/('overlay_'+file))

if not quick:
    hands=sorted(work.glob('1[0-5]_*.png'))
    assert len(hands)==6
    for name in hands:
        background(Image.open(name)).save(out/('clay_'+name.name))
    stats['blend_sha256']=hashlib.sha256((work/'model.blend').read_bytes()).hexdigest()
    # Female mean lengths in mm, Hsiao et al. (2015), table 2. Compare proportions
    # rather than imposing the sample's absolute hand size on a 1.66 m figure.
    reference=[64.8,71.3,78.6,74.,60.4]
    ratios=[x/reference[2] for x in reference]
    stats['female_finger_ratios']=[round(r,4) for r in ratios]
    stats['finger_ratio_error']=[round(abs(a-b),4) for a,b in zip(stats['finger_ratios'],ratios)]
    counts=stats['material_triangles']
    stats['face_triangles']=sum(counts[k] for k in ('Face','Ear','Lip','Brow','Lash','Eye','Limbus','Iris','Pupil'))
    stats['hair_triangles']=sum(counts[k] for k in ('Hair','Band','Tie','Braid'))
    stats['triangles_per_hand']=(counts['Hand']+counts['Nail'])//2
    (out/'gate_s1d.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert all(stats['iou'][file]>=(.93 if i>=6 else .9) for i,file in enumerate(sorted(refs)) if i not in (0,5))
    assert len(stats['landmarks'])==3 and min(map(len,stats['landmarks'].values()))>=30
    assert max(r['error_pct'] for v in stats['landmarks'].values() for r in v.values())<=2.5
    assert stats['triangles']<=13000 and stats['body_p99_mm']<=2 and stats['connected']
    assert not stats['open_hair_edges']
    assert all(stats['dihedral'][k]['maximum_deg']<=35 for k in ('Hair','Braid','Band'))
    assert 1600<=stats['hair_triangles']<=2200
    assert stats['face_triangles']>=2500 and 700<=stats['triangles_per_hand']<=900
    assert len(stats['digit_branch_sizes'])==10 and len(stats['finger_ratio_error'])==5
    assert max(stats['finger_ratio_error'])<=.035
    assert abs(stats['height_m']-1.66)<.0166
    assert stats['closest_skin_normal_hit_mm']>=3
    assert all(v>0 for v in stats['component_volumes_m3'])
    assert all(not stats[k] for k in ('self_intersections','zero_area','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                     'inside_faces','loose','inconsistent','floor_m'))
