"""One metre from the centre of each study, using the final split normals."""
from review import *

(out/'s3').mkdir(exist_ok=True)
for part,sides in [('head',[0]),('hands',[1,-1])]:
    pics=[];labels=[]
    for side in sides:
        keep=np.ones(len(T),bool)
        centre=[0,5,1570]
        scale=2.1
        label='Head'
        if side:
            keep=np.isin(tags,['Nail','Hand','Arm'])&(side*V[T[:,0],0]>0)
            centre=[side*308,45,909]
            scale=3.12
            label=('Left' if side>0 else 'Right')+' hand   /   sleeve hidden'
        for a in [0,42,90]:
            axes=camera(a*(side or 1))
            pics.append(draw(V,T[keep],N[keep],tone[keep],axes,centre,650,650,scale,1000)[0])
            labels.append(f'{label}    /    {a}°    /    1.0 m')
    assert len(pics)==3*len(sides)
    sheet('s3/clay_'+part,pics,3,labels)
