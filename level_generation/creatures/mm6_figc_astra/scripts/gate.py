"""Stage 1 gate. The alphas come from the same raw frames as the review pictures."""
from pathlib import Path
import math
import json
import hashlib
from PIL import Image, ImageFilter, ImageDraw
from cameras import points, projections, cuts, views
import numpy as np
P=Path(__file__).resolve().parents[1]
out=P/'review'
work=P/'work'
masters=P/'references_hd'
assert (masters/'MASTERS_READY').is_file()
stats=json.loads((work/'mesh.json').read_text())
stats['inputs']=json.loads((work/'inputs.json').read_text())
stats['hands']=json.loads((work/'trial.json').read_text())
stats.update(iou={},full_frame_iou={},shoulder_pct={},landmarks={},cameras=views)
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
for row in (masters/'SHA256SUMS').read_text().splitlines():
    sha,name=row.split()
    assert digest(masters/name)==sha
for name in ['Shield','Axe']:
    assert digest(work/f'mm6_figc_{name.lower()}.glb')==stats['inputs'][name]['sha256']
from scipy.spatial import cKDTree
def outline(mask):
    # Both external contours. A one-row horizontal residual is unstable on sloping shoulders.
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])
def distance(a,b,top,h):
    contour=outline(a)
    z=(1-(contour[:,0]-top)/h)*1765
    return cKDTree(outline(b)).query(contour[(z>=1320)&(z<=1530)])[0].max()*100/h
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

def background(im):
    canvas=Image.new('RGB',im.size,(45,49,55))
    canvas.paste(im,mask=im.getchannel('A'))
    return canvas

# End rows cover the chin (rear rim for 09). Keep the shoulders in the full frames,
# where the lead gives 01–04 priority over the narrower pauldrons of the portraits.
chin={6:696,7:684,8:688,9:679,10:674}
stats['head_end_px']=chin
def measure(src):
    file=src.name
    i=int(file[:2])
    master=Image.open(src).convert('RGBA')
    raw=Image.open(work/file).convert('RGBA')
    assert raw.size==master.size
    a,b=[np.array(im)[:,:,3]>127 for im in (master,raw)]
    def score(region):
        return float(((a&b)&region).sum()/((a|b)&region).sum())
    region=np.ones_like(a)
    stats['full_frame_iou'][file]=score(region)
    if i==0:region[705:]=False
    if i==2:
        region[690:910,:200]=False
        region[690:910,820:]=False
    if i>=6:region[chin[i]:]=False
    stats['iou'][file]=score(region)
    y=np.flatnonzero(a.any(1))
    top=int(y[0])
    h=int(y[-1]+1-top)
    print(file,round(score(region),5),'whole',round(score(True),5),flush=True)
    if i in (1,2,3,4):
        stats['shoulder_pct'][file]=float(max(distance(a,b,top,h),distance(b,a,top,h)))
        print('Shoulder outline',round(stats['shoulder_pct'][file],3))
    if i in points:
        result={}
        proj=projections(i,stats)
        refs=points[i].copy()
        if i==9:
            for name,line in cuts.items():
                for label,index in [('Left',0),('Right',-1)]:
                    k=name+label
                    refs[k]=(int(np.flatnonzero(a[line])[index]),line)
                    proj[k]=(int(np.flatnonzero(b[line])[index]),line)
        for k,ref in refs.items():
            xy=proj[k]
            result[k]=dict(reference=ref,projection=[round(float(t),2) for t in xy],
                           error_pct=round(math.dist(xy,ref)/(chin[i]-top)*100,4))
        print(len(result),'points, worst',max((v['error_pct'],k) for k,v in result.items()))
        features(raw,master,result).save(out/('features_'+file))
        stats['landmarks'][file]=result
    background(raw).save(out/('clay_'+file))
    Image.blend(background(raw),background(master),.5).save(out/('overlay_'+file))

if __name__=='__main__':
    for src in sorted(masters.glob('*.png')):measure(src)
    for view in ['open_back','open_palm','open_side','fist_thumb','fist_knuckles','fist_side']:
        for side in ['left','right']:
            name=view+'_'+side+'.png'
            im=Image.open(work/name)
            assert im.size==(900,900)
            background(im).save(out/name)
            if view=='fist_knuckles':
                from scipy.ndimage import binary_fill_holes
                solid=np.array(im.getchannel('A'))>127
                if side=='right':solid=solid[:,::-1]
                empty=(binary_fill_holes(solid)&~solid)[295:433,215:332]
                stats['hands'][side]['web_background_px']=int(empty.sum())
                assert not empty.any()
    for name in ['clay_grey_front','clay_grey_side','clay_grey_back','shoulder','sword','knee','straps','sabaton','standing']:
        background(Image.open(work/(name+'.png'))).save(out/(name+'.png'))
    # Same orthographic lens and floor, with different horizontal crops.
    canvas=Image.new('RGB',(3072,1536),(45,49,55))
    labels=ImageDraw.Draw(canvas)
    from PIL import ImageFont
    font=ImageFont.truetype('DejaVuSans.ttf',24)
    x=0
    for name,caption,left,right in [('pfem','Peasant',160,864),('gua','Guard',152,872),
                                    ('standing','Fighter   /   Astra',92,932),('figc','Fighter   /   installed',192,1000)]:
        frame=background(Image.open(work/(name+'.png')))
        assert frame.size==(1024,1536)
        canvas.paste(frame.crop((left,0,right,1536)),(x,0))
        labels.text((x+(right-left)//2,1508),caption,font=font,fill='#dce2e6',anchor='mm')
        x+=right-left
    canvas.save(out/'lineup.png')
    # Hsiao et al., Hand Anthropometry of U.S. Firefighters, table 2, male means.
    male=np.array([70.8,75.8,83.8,79.6,65.2])
    model=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=model/model[:,2,None]
    error=float(np.abs(ratios-male/male[2]).max())
    stats['finger_ratios']=dict(sample_mm=male.tolist(),reference=(male/male[2]).tolist(),
                                hands=ratios.tolist(),max_abs_error=error)
    m=stats['landmarks_mm']
    from cameras import project
    width=abs(project(6,m['line9'])[0]-project(6,m['line9R'])[0])
    rise=max(abs(m[k][2]-m['line0'][2]) for k in ('line9','line9R'))
    deviation=0
    for side in ('','R'):
        pts=np.array([m[f'iris{i}'+side] for i in range(16)])[:,[0,2]]
        pts-=pts.mean(0)
        ring=np.vstack([pts,(pts+np.roll(pts,1,axis=0))/2])
        deviation=max(deviation,abs(np.linalg.norm(ring,axis=1)/4.25-1).max())
    stats['face_fit']=dict(width_px=width,target_px=123,rise_mm=rise,iris_error=deviation)
    assert abs(width/123-1)<.04 and rise<=1 and deviation<.04 and stats['face_fairing']['maximum_deg']<=35
    stats['blend_sha256']=hashlib.sha256((work/'bind.blend').read_bytes()).hexdigest()
    (out/'gate.json').write_text(json.dumps(stats,indent=2))
    assert max(stats['shoulder_pct'].values())<=1.5
    assert len(stats['iou'])==10 and len(stats['landmarks'])==5
    for file,x in stats['iou'].items():
        if int(file[:2]) in (0,1,2,3,4):assert x>=.90
        if file in stats['landmarks']:assert x>=.93
    assert all(len(p)>=25 and max(m['error_pct'] for m in p.values())<=2.5 for p in stats['landmarks'].values())
    assert np.max(stats['sash_mm'])<=4
    assert stats['triangles']<=12000 and stats['floor_m']==0
    assert min(stats['component_volumes_m3'])>0
    assert not any(stats[k] for k in ('inside_faces','nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                       'loose','inconsistent','zero_area','self_intersections'))
    assert len(stats['tips_after_cuts'])==10 and error<=.035
    assert abs(stats['height_m']*1000/stats['inputs']['sole_crown_height_mm'][2]-1)<.005
    stand=stats['hands']['standing']
    assert not any(stand[k] for k in ('self_hits','Shield_hits','Axe_hits'))
    for side in ('left','right'):
        r=stats['hands'][side]
        assert not any(r[k] for k in ('shaft_hits','hand_self_hits','actual_hits'))
        assert r['palm_upper_bound_mm']<.2 and min(r['wrap_deg'][1:])>=150
    print('Stage 1 checks passed')
