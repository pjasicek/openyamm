"""Close inspection under the studio light. Frame each shot on the deformed patch."""
from studio import *
def detail(tag,clip='Standing',k=0,az=0,el=0,size=.4,off=0):
    points=vertices(world(clip),k)
    p=points[tagsV==tag]
    at=.5*(p.max(0)+p.min(0))+off
    return view(clip,k,h=432,az=az,el=el,at=at,size=size)
sheet([[label(detail('Palm'+s,c,k,az,el,.31),f'{s}   {c}  {k}') for s,c,k,az,el in row] for row in [
    [('R','Death',8,40,20),('R','Hit',5,0,20),('L','Death',8,-35,-5),('L','Death',13,0,7)],
    [('R','Standing',0,35,27),('L','Standing',0,-55,-33),('R','Attack',23,30,-12),('L','Attack',24,-40,24)]]],'release')
h=world('Standing')
p=prop(h,0)
at=p[p[:,0]<p[:,0].min()+.43].mean(0)
sheet([[detail('Doublet',size=.53,off=[0,0,.085]),detail('Doublet',az=170,size=.53,off=[0,0,.085]),
        detail('Buckle',size=.4,el=-10),detail('Lock',size=.31,az=-148,el=21)],
       [detail('CuffR',az=-60,size=.37),detail('Hose',az=145,size=.54,off=[0,0,-.045]),
        detail('Boot',az=-80,size=.56,off=[-.178,-.06,-.035]),view(h=432,at=at,size=.57)]],'materials')
