"""Shadow geometry at the two largest remaining depth discrepancies, using Sprint's 120 Hz time base."""
from levels import *
cells=[]
for mesh,frame,n in [(6,30,96),(7,33,64)]:
    v=points(mesh,'Sprint',frame/4)
    f=geometry(mesh,0)[0]
    convert=lambda p: A(p)[...,[0,2,1]]*[1,-1,1]
    center=(v.min(0)+v.max(0))/2
    for az,el in [(a,e) for e in (-25,15) for a in range(0,360,60)]+[(0,-60),(0,60)]:
        tile=Image.new('RGB',(275,394),(50,56,62))
        for size,y in [(n,4+(104-n)//2),(275,119)]:
            pix=fast.draw(convert(v),f,np.full((len(f),3),.69),az,el,convert(center),2.23,size)
            tile.paste(Image.fromarray((pix*255).astype('u1')),((275-size)//2,y))
        cells.append((tile,f'S{mesh-4}  f{frame}   {az}° / {el}°   {n}px'))
board('shadow_sprint',cells,7)
