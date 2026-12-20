"""Colour proof from the embedded material variants, including actual switch-size pixels."""
from level_view import *
from colour_sheets import canvas,label,enlarge,reduce
import yaml

def line_up():
    rows=yaml.safe_load((out/'binding_proposal.yml').read_text())['actors']
    board=canvas(9*266+28,680)
    label(board,22,17,'M372    /    Nine MM7 bindings in Standing',25)
    for i,row in enumerate(rows[:9]):
        k=looks.index(row['skin'])
        x=16+i*266
        label(board,x,70,f"{376+i}    /    {row['descriptor'].split('Female')[-1]}",18)
        label(board,x,96,f"{looks[k]}    ·    Palette {373+k}",16)
        pic=render(0,colors(0,k),width=780,height=1620,scale=.884)
        board.paste(reduce(pic,260,540),(x,124))
    board.save(r4/'nine_front.png')

def compare():
    board=canvas(2240,2020)
    label(board,24,16,'M372    /    Front and 35°    /    Standing at each screen height',26)
    label(board,24,57,'Face crops come from the same pixels as the figures. Each group starts with LOD0.',18)
    rims=canvas(4*397+24,1490)
    label(rims,18,16,'M372    /    Back, cuff return and hem',26)
    for l in range(4):
        maps=colors(l)
        x=16+l*397
        label(rims,x,65,f"LOD{l}    /    {len(geometry(l)['T']):,} triangles")
        for j,(scale,center,height,angle) in enumerate([(.445,850,810,180),(.47,895,320,130),(.44,194,225,0)]):
            im=render(l,maps,angle,780,height*2,scale*2,center,5000)
            rims.paste(reduce(im,390,height),(x,[100,920,1250][j]))
        for side,angle in enumerate([0,35]):
            # 4x supersampling. Measure the actual projected height, then downsample the entire image.
            v=geometry(l)['pose']-[0,0,850]
            q=v@camera(angle).T
            z=q[:,1]*3000/(3000-q[:,2])
            scale=1800/np.ptp(z)
            im=render(l,maps,angle,1040,1984,scale)
            x=16+side*1110+l*275
            for y,h,factor in [(112,450,3),(895,300,4),(1500,180,7)]:
                label(board,x,y,f"LOD{l}   /   {h} px   /   {angle}°",18)
                width=round(260*h/450)
                pic=reduce(im,width,round(496*h/450))
                board.paste(pic,(x+(260-width)//2,y+34))
                cy=round(h*.127)
                rx=round(.089*h)
                cx=width//2-round(h*.025*side)
                crop=pic.crop((cx-rx,cy-rx,cx+rx,cy+rx))
                crop=enlarge(crop,factor)
                board.paste(crop,(x+(260-crop.width)//2,y+46+pic.height))
    board.save(r4/'lods.png')
    rims.save(r4/'rims.png')

if __name__=='__main__':
    compare()
    line_up()
