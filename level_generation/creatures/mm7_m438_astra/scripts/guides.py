"""Calibrated paint views. Orthographic tile coordinates remain in bind space for reprojection."""
from view import *
from audit import head,arms,club,select
bind=np.vstack((a['POSITION'],b['POSITION']))@C.T
normals=np.vstack((a['NORMAL'],b['NORMAL']))@C.T
sleeve=arms|(parts=='Torso')
lower=select('Seat|L trouser|R trouser|Knot|Rope|Knee|Shreds|Shins|Ankle|L heel|R heel|L toes|R toes|L foot|R foot')
sets={}
def row(sheet,mask,c,span,views):
    for az,el in views:
        sets.setdefault(sheet,[]).append((mask,np.array(c),span,az,el))
around=[(0,0),(-90,0),(90,0),(180,0)]
row('portrait',~club,(0,-.02,1.611),.323,around)
row('chest',~club,(0,0,1.278),1.01,[(0,0),(180,0)])
row('chest',~club&~arms,(0,0,1.244),.564,[(-87,0),(84,0)])
row('cloth',lower,(0,0,.535),1.114,around)
row('hand',club,(0,-.049,-.015),.58,[(90,76),(-90,-63)])
row('hand',arms,(.45,0,.89),.30,[(10,-14),(130,17)])
row('oblique',~club,(0,0,1.32),1.01,[(38,55),(-145,-49)])
row('oblique',club,(0,-.049,-.015),.58,[(90,-9),(-90,12)])
if __name__=='__main__':
    for name,tiles in sets.items():
        if len(sys.argv)>1 and name not in sys.argv[1:]:continue
        w=768
        im=Image.new('RGB',(2*w,2*w),bg)
        for k,(mask,c,span,az,el) in enumerate(tiles):
            im.paste(render((bind,normals),az,el,c,span,w,w,mask=mask,aa=2,mode='guide'),((k%2)*w,k//2*w))
        im.save(W/(name+'_guide.png'))
