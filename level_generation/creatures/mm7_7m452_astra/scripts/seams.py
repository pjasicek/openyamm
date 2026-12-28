from actor import *
from PIL import Image
for c,frames in [('Jog',[4,5,6,9,16]),('Death',[11,15,16,19,24]),('Walking',[11,12,16,28,30]),('Attack',[16,18,24,28,33])]:
    _,W=g.world(c)
    vs=np.flatnonzero(np.isin(tagsV,['Hem','Panels']))
    tr=F[tags=='Hose']
    for i in frames:
        V=vertices(W,i)
        M=W['B_Pelvis'][i]
        x=(V@C-M[:3,3])@M[:3,:3]
        d,q=fast.nearest(x[vs],x,tr,.09)
        row=[]
        for n in ('Front','SkirtBack','SkirtL','SkirtR'):
            sel=(body.J[vs]==names.index(n)).any(1)
            if not np.any(sel):continue
            worst=np.where(sel,d,1).argmin()
            ix=vs[worst]
            if d[worst]<-.0001:
                orig=body.V[ix]@C.T
                row.append('%s %.1f %s %s => %s vs %s'%(n,1000*d[worst],tagsV[ix],np.round(orig,2),np.round(x[ix],2),owner[tr[q[worst],0]]))
        if row:print(c,i,*row)
def pictures():
    take=[('Jog',5),('Jog',16),('Walking',12),('Death',16),('Attack',18),('Fidget',54)]
    rows=[]
    for c,i in take:
        _,W=g.world(c)
        at=center(W,i,'B_Pelvis')
        if c=='Fidget':at=at+[0,-.17,.23]
        rows.append([drawing(W,i,a,b,at,1.10 if c=='Fidget' else .83,298) for a,b in [(0,0),(-48,0),(90,0),(155,0),(0,52)]])
    fast.save(rows,P/'work/tmp/joints.png')
pictures()
