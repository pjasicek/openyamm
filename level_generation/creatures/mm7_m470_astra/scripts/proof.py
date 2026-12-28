"""Direct STOP B/B2 detail and all LOD pairs at the renderer's two switching limits."""
from levels import *
old=W/'before_b2/mm7_m470.glb'
def comparisons():
    cells=[]
    for title,at,size,angle,el in [
            ('Mouth',[0,1.56,.04],.37,-12,1),('Mane',[0,1.5,-.05],.51,154,6),
            ('Cuff',[.34,1.02,0],.356,91,4),('Boot',[.15,.29,0],.616,88,2),
            ('Knee',[.123,.43,.075],.65,0,2),('Toes',[.167,.067,.077],.35,-31,21)]:
        for i in range(4):
            cells.append((pic(i,'Standing',0,0,angle,el,at,size,372),f'{title}   LOD{i}'))
    board('details',cells,4)
    cells=[]
    for name,at,size,az,el in [('Eye',[0,1.575,.045],.276,-24,0),
                            ('Neck',[0,1.317,.05],.46,-5,3),
                            ('Wrist',[.341,.855,.043],.32,-38,30),
                            ('V',[0,.827,.069],.417,-37,9),
                            ('Thigh',[0,.675,.075],.77,0,3),
                            ('Heel',[.152,.107,.04],.328,145,3)]:
        for label,path in [('B',old),('B2',MODEL)]:
            use(path)
            cells.append((pic(0,'Standing',0,0,az,el,at,size,427,1),label+'    '+name))
    board('paint',cells,4)
def switches():
    lo,hi=texture.file.bounds(texture.file.frame('Standing',0))
    diameter=np.linalg.norm(hi-lo)
    center=(lo+hi)/2
    focal=450*np.sqrt(3)
    print('Standing',lo,hi,'D',diameter,'focal',focal)
    cells=[]
    pairs=[]
    with (OUT/'switches.tsv').open('w') as stream:
        print('direction threshold_px distance_m distance_world draw_level silhouette_px',file=stream)
        for label,thresholds in [('Out',[451,449,179,71]),('In',[551,221,89,87])]:
            for l,t in enumerate(thresholds):
                d=(.5+focal/t)*diameter
                assert abs(focal*diameter/(d-.5*diameter)-t)<1e-4
                im=pic(l,'Standing',0,0,0,0,center,512*d/focal,512,d,ss=3)
                y=np.where(np.max(abs(np.asarray(im,dtype=int)-[89,95,103]),axis=2)>5)[0]
                h=int(np.ptp(y)+1)
                print(label,t,round(d,5),round(d*114.5,2),l,h,file=stream)
                cells.append((im,f'{label}   LOD{l}    {t} px    {d:.2f} m    {h} px drawn'))
        for label,limits in [('Out',[450,180,72]),('In',[550,220,88])]:
            for t in limits:
                d=(.5+focal/t)*diameter
                for level in range(4):
                    im=pic(level,'Standing',0,0,0,0,center,512*d/focal,512,d,ss=3)
                    pairs.append((im,f'{label}    {t}px    LOD{level}    {d:.2f} m'))
    board('switches',cells,4)
    board('limits',pairs,4)
if __name__=='__main__':
    switches()
    comparisons()
