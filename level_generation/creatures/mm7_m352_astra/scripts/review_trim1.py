"""LOD switch comparisons. Render at the requested native heights before nearest enlargement."""
from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from review5 import level,texture,model,g,Glb,render,looks

w=P/'work/trim'
cut=Glb(w/'trim.glb')
sets=[(g,0),(g,1),(cut,1)]

def pose(clip,frame):
    matrices=model.world(model.sample(clip,frame/30))[model.joints]@model.inverse_binds
    result=[]
    for src,i in sets:
        mesh,images,_=level(i,src,matrices)
        normals=[texture(src.json['materials'][p['material']]['normalTexture'],src)
                 for p in src.json['meshes'][i]['primitives']]
        result.append((mesh,images,normals))
    return result

def render_row(parts,angle,height,look,width,ss=3):
    xyz=parts[0][0][0]
    axis=np.array([np.cos(np.radians(angle)),np.sin(np.radians(angle)),0])
    x=xyz@axis
    centre=axis*((x.max()+x.min())*.5)+[0,0,(xyz[:,2].max()+xyz[:,2].min())*.5]
    span=np.ptp(xyz[:,2])*(height+height//15)/height
    assert np.ptp(x)*height/np.ptp(xyz[:,2])<width-3
    return [render(mesh,images,angle,centre,span,width,height+height//15,look,ss=ss,normal_maps=normal)
            for mesh,images,normal in parts]

views=[('Front',0),('Three-quarter',-40),('Side',90),('Back',180)]
actions=[('Walking',8,-45),('Jog',3,-30),('Hit',7,-60),('Death',12,60)]
colours=[looks[i] for i in [0,4,6]]
columns=['LOD0    ·    12,000','LOD1 now    ·    4,626','LOD1 trimmed    ·    3,536']
def sheet():
    # The 450, 300 and 180 pixel panels share framing. Integer scaling keeps each sample visible.
    width=240
    stride=3*(width*2+4)+18
    page=Image.new('RGB',(3*stride+6,16*1056+120),(22,28,35))
    draw=ImageDraw.Draw(page)
    def label(x,y,msg,size=26,colour=(226,233,238)):
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
        draw.text((x,y),msg,font=font,fill=colour)
    label(26,22,'M352    /    LOD1 switch    ·    Installed B and trimmed candidate',43)
    label(26,76,'Native body heights enlarged with nearest sampling     /     450 px × 2      300 px × 3      180 px × 5',24)
    def panel(row,col,title,images,px):
        x,y=14+stride*col,120+row*1056
        zoom=900//px
        assert zoom*px==900
        label(x+8,y+5,title+f'    /    {px} px × {zoom}',31,(139,224,210))
        for i,pic in enumerate(images):
            xx=x+(width*2+4)*i
            label(xx+9,y+49,columns[i],23)
            native=pic.resize((width*2//zoom,960//zoom),Image.Resampling.LANCZOS)
            page.paste(native.resize((width*2,960),Image.Resampling.NEAREST),(xx,y+82))
    bind=pose('Standing',0)
    for k,look in enumerate(colours):
        for j,(title,angle) in enumerate(views):
            pictures=render_row(bind,angle,1350,look,720,ss=1)
            for i,px in enumerate([450,300,180]):
                panel(k*4+j,i,look+'    /    '+title,pictures,px)
        print(look,flush=True)
    for j,(clip,frame,angle) in enumerate(actions):
        sample=pose(clip,frame)
        for k,look in enumerate(colours):
            pictures=render_row(sample,angle,1350,look,720,ss=1)
            panel(12+j,k,f'{look}    /    {clip}    /    frame {frame}    /    {angle:+d}°',pictures,450)
        print(clip,flush=True)
    page.save(w/'lod1_trim.png',compress_level=4)

if __name__=='__main__':sheet()
