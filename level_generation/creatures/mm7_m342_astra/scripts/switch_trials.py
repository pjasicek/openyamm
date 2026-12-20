"""Silhouette and feature trials at 450, 180 and 72 px of standing height."""
from poses import *
import json,sys
s6=sys.argv[1:]==['s6']
out=folder/('s6' if s6 else 'lods')
if s6:tri=np.load(work/'s6/surface.npz')['tri']
samples=[('Standing',0,0),('Standing',55,180),('Walk2',12,35),('Jog',20,90),('Hit',17,-25),('Fidget',84,-85),('Dead',0,15)]
report={}
for level,pixels in enumerate((450,180,72),1):
    variants=[tri]
    for j in range(3):
        q=np.load(work/f's4/trial_{level}_{j}.npz')
        variants.append(np.vstack([q['body'],q['head']]))
    tiles=[]
    results=[]
    for role,frame,angle in samples:
        v=np.load(work/(role+'_actual.npy'),mmap_mode='r')[frame]
        center=(v.min(0)+v.max(0))/2
        w=pixels
        h=int(pixels*1.07)
        scores=[]
        for j,t in enumerate(variants):
            im,_,mask=photo(v,angle,w*2,h*2,center,1704*h/pixels,mesh=t)
            im=im.resize((w,h),Image.Resampling.LANCZOS)
            mask=mask.reshape(h,2,w,2).sum((1,3))>=2
            if j:
                score=100*(mask^ref).sum()/(mask|ref).sum()
                scores.append(round(float(score),3))
            else:ref=mask
            tiles.append((im,f'{role} {len(t)}' if pixels>100 else str(len(t))))
        results.append(scores)
    grid(tiles,4,out/f'trials{level}.png')
    report[level]=dict(counts=[len(t) for t in variants],samples=samples,silhouette_pct=results,
                       mean_pct=np.mean(results,axis=0).round(3).tolist())
    print(level,report[level]['mean_pct'])
(out/'trials.json').write_text(json.dumps(report,indent=2))
