"""Silhouette, paired master overlays, feature lines and landmarks at the native reference resolution."""
from photos import *
from landmarks import picks,project_marks
import json

def feature(i,ref,clay,values):
    lines=['brow_endR browR brow_midR brow_lowerR brow_innerR','brow_mid brow',
           'innerR lid_topR outerR lid_lowR innerR','inner lid_top outer lid_low inner',
           'radix root dorsum supratip nose columella','alarR wingR nostrilR columella nostril alar',
           'cornerR cupidR upper cupid corner','cornerR seam corner','cornerR lower corner',
           'opening cheekline','upperL lowerL','upperR lowerR']
    im=Image.blend(background(ref),background(clay),.28)
    pen=ImageDraw.Draw(im)
    for k,j in values.items():
        pen.line([j['pick'],j['model']],fill='#fffef6',width=2)
    for index,col in [('pick','#ff9d38'),('model','#32eff3')]:
        for chain in lines:
            pts=[values[k][index] for k in chain.split() if k in values]
            if len(pts)>1:pen.line(pts,fill=col,width=3)
        for k,j in values.items():
            x,y=j[index]
            pen.ellipse([x-5,y-5,x+5,y+5],fill=col,outline='#14252a',width=2)
    font=ImageFont.truetype('DejaVuSans.ttf',22)
    pen.text((35,40),'HD master',font=font,fill='#ffb563')
    pen.text((35,75),'M406',font=font,fill='#32eff3')
    im.resize((910,910),Image.Resampling.LANCZOS).save(R/f'features_{i:02}.png')

report={}
for i in [0,1,2,3,4,6,7,8,9,10]:
    ref,clay,project,name,a,b=capture(i)
    size=(1000,1000) if i>=6 else (600,900)
    im=background(clay)
    overlay=Image.blend(im,background(ref),.5)
    for k,pic in [('clay',im),('overlay',overlay)]:
        pic.resize(size,Image.Resampling.LANCZOS).save(R/f'{k}_{i:02}.png')
    result={'iou':float((a&b).sum()/(a|b).sum()),'height':int(np.ptp(np.nonzero(a)[0])+1)}
    if i in picks:
        xy=project_marks(stats['landmarks_mm'],project)
        vals={k:dict(pick=p,model=tuple(xy[k]),px=float(np.linalg.norm(xy[k]-p))) for k,p in picks[i].items()}
        result.update(count=len(vals),max_pct=100*max(v['px'] for v in vals.values())/result['height'],
                      mean_pct=100*np.mean([v['px'] for v in vals.values()])/result['height'])
        feature(i,ref,clay,vals)
    print(name,result,flush=True)
    if i in picks:result['marks']=vals
    report[i]=result
(W/'views.json').write_text(json.dumps(report,indent=2))
assert all(report[i]['iou']>=.90 for i in [1,2,3,4])
assert all(report[i]['iou']>=.93 and report[i]['count']>=30 and report[i]['max_pct']<=2.5 for i in picks)
