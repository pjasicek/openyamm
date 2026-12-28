"""One reusable per-clip sheet to inspect both wrists through every authored frame."""
from boards import *
for label in ['Attack','Death','Hit']:
    count=len(frames(label)[0])
    out=Image.new('RGB',(8*335,((count+7)//8)*354),bg)
    for i in range(count):
        m=pose(label,i)
        x,y=i%8*335,i//8*354
        for sign,az,mask,center in [(1,55,'L arm|Palm|Thumb|Digit1|Digit2|Digit3|Digit4','Palm'),
                                   (0,-48,'R arm|Stump|Stump splinters','Stump')]:
            crop=render(m,az,10,m[0][parts==center].mean(0),.44,320,166,mask=select(mask)|(club&bool(sign)))
            out.paste(crop,(x+sign*167,y+26))
        draw(out,x+6,y+3,f'{label}   {i:02}     /     right      +      left',14,gold)
    out.save(W/'film'/(label+'_wrists.jpg'),quality=92)
