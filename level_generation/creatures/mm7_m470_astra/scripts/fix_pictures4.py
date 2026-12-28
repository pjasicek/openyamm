"""Before and after of the faults of the first final review: fix_pictures4.py <before|after> (MODEL chooses the clay)."""
from grey import *
tag=__import__('sys').argv[1]; D=P/'review/claude/fixes'
V_={'jaw':[('Standing',0,0,0,(0,1.55,.06),.40),('Standing',0,-90,0,(0,1.55,.02),.44)],'trunk':[('Standing',0,0,0,(0,.88,0),1.9)],'arm':[('Standing',0,0,0,(-.30,1.18,0),.66),('Standing',0,-60,5,(-.30,1.18,0),.66)],
 'ears':[('Standing',0,0,0,(0,1.62,0),.42)],'mane3':[('Standing',0,180,0,(0,1.52,-.05),.62),('Standing',0,-125,8,(0,1.52,-.05),.62)],'top':[('Standing',0,-35,5,(0,1.28,.05),.62),('Standing',0,145,5,(0,1.28,-.05),.62)],
 'rings':[('Standing',0,0,0,(-.14,.55,0),.62)],'resthand':[('Standing',0,-90,0,(-.38,.87,0),.36),('Standing',0,-20,5,(-.38,.87,0),.36)],'nose':[('Standing',0,-15,0,(0,1.55,.13),.14)],
 'hithand':[('Attack',19,-90,0,(0,1.15,.75),1.0)],'through':[('Attack',25,-90,3,(0,1.0,.3),2.2),('Attack',31,-90,3,(0,1.0,.3),2.2)],'walktoe':[('Walking',i,-90,0,(0,.25,-.25),.95) for i in (14,16,18,20)],
 'legs':[('Standing',0,0,0,(0,.50,0),1.05)],'wristedge':[('Standing',0,0,5,(.37,.95,0),.22),('Standing',0,90,5,(.37,.95,0),.22)],
 'hit':[('Hit',5,-90,0,(0,.92,0),2.0)],'hairrun':[('Running',20,-90,5,None,.9),('Attack',11,180,8,None,.9),('Hit',5,-120,8,None,.9)],'corpsemane':[('Dead',0,90,3,None,.8)]}
for k,v in V_.items():
    ims=[]
    for c,i,a,e,at,size in v:
        t,w=g.world(c); at=at if at else w['B_Head'][i][:3,3]-A([0,.05,0]); ims.append(np.array(draw(skin(w,i),a,e,at,size,560)))
    Image.fromarray(np.concatenate(ims,1)).save(D/f'{k}_{tag}.jpg',quality=88)
