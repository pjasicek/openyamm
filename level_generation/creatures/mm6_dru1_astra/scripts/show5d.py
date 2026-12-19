"""Close-ups and the same face and distance comparisons as round 5c."""
from view5d import *
from show5c import head_rows,labels

def spots():
    rows=[]
    for label,x,z,span in [('Chin-height wave',-74,1465,110),('Torc-height wave',-72,1366,112),
                         ('Chin and throat',0,1448,124),('Old band',0,1579,136),('Inner brow',12,1564,68)]:
        center=(x,-65,z)
        paint=[swatches(key,scale=600/span,size=(600,600),center=center)[0] for key in ('old','new')]
        lit=[render(p,0,np.array(center)/1000,span/1000,(600,600),aa=1)[0] for p in (v5,result)]
        rows.append(((label+'    /    v5 paint','5d paint','v5 side light','5d side light'),join(paint+lit,4)))
    sheet('spots','Five repairs','600 px per crop    ·    flat desktop paint at left    ·    source with cast shadows at right    ·    Standing',rows)

def levels():
    rows=[]
    for l,d in enumerate([5,10,20],1):
        pics=[]
        for p in (v5,result,pfem):
            span=200*2*d*np.tan(np.pi/6)/1440
            pic=render(p,0,(0,0,1.35),span,(200,200),l,game=True,aa=2)[0]
            pics.extend([pic.resize((600,600),Image.Resampling.NEAREST),
                         render(p,40,(0,-.04,1.51),.31,(600,600),l,game=True,aa=1)[0]])
        rows.append(((f'{d} m    /    LOD{l}    /    v5','v5    /    enlarged detail','5d','5d    /    enlarged detail','Peasant','Peasant    /    enlarged detail'),join(pics,6)))
    sheet('levels','Distance and topology','Front    ·    1440 lines, 60° vertical field, orthographic angular scale, pixels enlarged 3×    /    40° detail    ·    same mesh at fixed scale',rows)


if __name__=='__main__':
    spots()
    labels.update({v5:'v5',result:'5d'})
    sheet('faces','Expression and likeness',
          'Master    /    v5    /    5d    /    New Sorpigal    ·    184 mm field    ·    side light above, soft front light below',
          [row for game in (False,True) for row in head_rows([v5,result,pfem],[0,40],game,False)])
    levels()
