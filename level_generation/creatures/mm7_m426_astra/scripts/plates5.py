"""Pictures from the reopened pair, including the 5 m toe silhouettes."""
from sheets4 import *
def portraits5():
    panel('heads',[(render3(posed(),a,(465,448),382,[0,-17,1550],ss=2),f'Standing  {a}°')
                   for a in [0,-35,35,-80,80,180]],3)
    panel('ears',[(render3(parts('neutral'),a,(520,432),220,np.array([0,0,1510.])+
                   camera(a).T@[(-14 if a<0 else 14) if abs(a)<45 else 0,0,0],ss=2),str(a)+'°')
                   for a in [90,-90,-34,34]],2)
    panel('chest',[(render3(posed(tier=i),a,(504,445),365,[0,-70,1240],ss=2),f'{"ABC"[i]}    {a}°')
                    for i in [1,0] for a in [0,-35,35]],3)
def tiers5():
    panel('tiers',[(render3(posed(tier=i,level=l),0,(342,629),1790,[0,0,858],ss=2),
                    f'{"ABC"[i]}     LOD {l}') for i in range(3) for l in range(4)],4)
def feet5():
    items=[]
    for l in range(4):
        b=list(posed(level=l))
        for size in (300,900):
            w,y=round(720*size/1727),round(210*size/1727)
            pic=render3(b,0,(w,y),1727*y/size,[0,-98,40],tilt=16,ss=1 if size==300 else 2)
            pic=pic.resize((w*1800//size,y*1800//size),Image.Resampling.NEAREST)
            items.append((pic,f'LOD {l}     {size} px'))
    panel('feet',items,2)
if __name__=='__main__':
    for job in sys.argv[1:] or ['feet5','portraits5','tiers5','switches']:globals()[job]()
