"""Paired images of the archived stage 2b and the reopened preview. Both use the same clay lighting."""
from strips import *
archive=P/'review/before_3'
old=np.load(archive/'surface.npz')
stick=np.load(archive/'wand.npz')
def before(name,j):
    q=np.load(archive/(name+'.npz'))
    v=q['v'][j]
    f=old['tri']
    n=normals(v,f)
    mask=np.isin(old['tag'],['Face','Lip','Eye','Brow','Ear','Pupil','Iris','Lash'])
    n[mask]=old['normals'][mask]@q['r'][j,index('Head')].T
    return (np.vstack([v,q['staff'][j]]),np.vstack([f,len(v)+stick['tri']]),
            np.vstack([n,stick['normals']@q['r'][j,-4].T]),np.r_[old['tone'],stick['tone']])
items=[]
def pair(label,name,frame,view,center,scale,pitch=0,detail=None):
    for prior in (True,False):
        j=frame if isinstance(frame,int) else frame[int(not prior)]
        obj=before(name,j) if prior else body(name,j)
        point=center if isinstance(center,list) else center(obj)
        im=draw(*obj,camera(view,pitch),point,556,512,scale,4000)[0]
        if name=='Death' and j>0:
            im=draw(*obj,camera(view),[0,140,1500],556,512,.30,5000,(0,-320),2)[0]
        items.append((im,f'{"Before" if prior else "After"}   {label}   {name}  {j/60:.3f} s'))
def head(obj):return obj[0][sec['neck'][2]].mean(0)
pair('01   Carriage','Standing',0,0,[0,-85,1230],.46)
pair('01   Stroke','Fidget',76,0,[0,-85,1230],.46)
for clip in ['Attack','Cast','Hit','Death']:
    pair('02   Entry',clip,0,66,[0,-145,1190],.45)
pair('03   Hem','Death',34,0,[0,100,360],.32)
pair('04   Brows and temples','Standing',0,0,lambda obj:head(obj)+[44,0,167],1.66,3)
for a in [62,-52]:
    pair('05   Grip','Attack',40,a,lambda obj:obj[0][3402]+[0,0,8],2.20,13)
board('fixes',items,2)
