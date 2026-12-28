"""Front and side movement checks on each reduced colour mesh."""
from film import frames, basis, sheet, OUT, FINAL
from studio import photo
import numpy as np

assert FINAL
poses={c:frames(c)[0] for c in ('Running','Death','Attack')}
widest=int(np.ptp(poses['Attack'][:,:,0],axis=1).argmax())
for level in (1,2,3):
    cells=[]
    labels=[]
    for clip,keys,tier in [('Running',[0,4,8,11,15,19],1),
                           ('Attack',[10,17,21,33,widest,47],0),
                           ('Death',[6,12,16,19,23,36],2)]:
        for angle in (0,90):
            for k in keys:
                v=poses[clip][k]
                q=v@basis(angle).T
                centre=(q.min(0)+q.max(0))@basis(angle)*.5
                span=max(np.ptp(q[:,1]),np.ptp(q[:,0]))*1.065
                cells.append(photo(v,angle,332,332,centre,span,tier=tier,lod=level))
                labels.append(f'LOD{level}  {clip}  {k}')
    sheet(cells,6,labels).save(OUT/f'motion_{level}.png')
