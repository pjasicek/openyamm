from actor import *
for c,i in [('Standing',0),('Fidget',54),('Attack',19),('Attack',24),('Death',17),('Dead',0),('Jog',10),('Hit',6)]:
    t,W=g.world(c)
    V=vertices(W,i)
    print(c,i,'floor at',tagsV[V[:,2].argmin()],V[:,2].min().round(4))
    if c=='Dead':
        for name in set(tagsV):
            sub=V[tagsV==name]
            print(name,np.round([sub[:,2].min(),sub[:,2].max()],3))
    if c=='Standing':
        rows=[]
    at=center(W,i,'B_Spine2')
    if c in ['Death','Dead']: at=[0,.58,.21]
    rows.append([drawing(W,i,az,el,at,1.31 if c not in ['Dead','Death'] else 2,355) for az,el in [(0,0),(-90,0),(90,0),(173,5),(0,72)]])
fast.save(rows,P/'work/tmp/focus.png')
t,W=g.world('Standing')
fast.save([[drawing(W,0,az,0,[0,-.015,1.582],.46,460) for az in (0,-44,-90,180)],
    [drawing(W,0,az,10,center(W,0,'B_'+s+'_Hand'),.31,460) for s in 'LR' for az in (0,-79 if s=='R' else 79)]],P/'work/tmp/face.png')


# Keep the fabric cuts at the same scale between inspection passes.
import seams


import before
