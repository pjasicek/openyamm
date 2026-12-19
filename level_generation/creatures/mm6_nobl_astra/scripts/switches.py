"""One projection per switch, including the same-level sword, with all four levels in each row."""
from studio import *
out=R/'lods'
for clip,time,angle in [('Standing',0,-23),('Attack',.60,38),('Standing',0,165),('Attack',.60,-145)]:
    takes=[scene(f'export_body{i}',0,clip,time) for i in range(4)]
    assert all(len(take)==3 for take in takes)
    p=np.vstack([q[0] for q in takes[0]])
    a=np.deg2rad(angle)
    x=p[:,:2]@[cos(a),sin(a)]
    mid=.5*(x.min()+x.max())
    c=(mid*cos(a),mid*sin(a),850)
    panels=[]
    for j,height in enumerate((450,180,72)):
        ratio=height/1700.
        w=round((np.ptp(x)+110)*ratio)
        h=round(1810*ratio)
        row=[]
        for i,obj in enumerate(takes):
            im=background(view(obj,angle,w,h,c,1810,aa=4))
            row.append(im)
        panels.append(label(sheet(row,4),f'{height} px     /     {j} → {j+1}'))
    canvas=Image.new('RGB',(panels[0].width,sum(im.height for im in panels)+32),(41,46,54))
    draw=ImageDraw.Draw(canvas)
    for i in range(4):
        draw.text(((i+.5)*canvas.width/4,15),f'LOD {i}',fill='white',anchor='mm',
                  font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14))
    y=32
    for im in panels:
        canvas.paste(im,((canvas.width-im.width)//2,y))
        y+=im.height
    label(canvas,f'{clip}    /    {time:.2f} s    /    {angle}°').save(out/f'{clip}_{"front" if abs(angle)<90 else "back"}.png')
