"""Standing comparison and moving hand details from the final textured GLB."""
from level_view import *
from bind import keys,sides,stage6
from PIL import ImageOps

stage='s6' if stage6 else 's5'
dest=out/stage
maps=colors(0)
model=Model(glb)
title=ImageFont.truetype('DejaVuSans-Bold.ttf',23)
detail=ImageFont.truetype('DejaVuSans.ttf',18)
paper='#151f29'
ink='#f2f0de'

def label(board,x,y,text,font=title):
    ImageDraw.Draw(board).text((x,y),text,fill=ink,font=font,anchor='lm')

def compare():
    sprite=Image.open(out/'inputs/native_standing.png').convert('RGB').crop((1760,144,2080,798))
    page=Image.new('RGB',(1740,1780),paper)
    for row,(side,word) in enumerate([('R','Right'),('L','Left')]):
        y=890*row
        label(page,22,y+34,word+' side')
        label(page,395,y+34,'Previous model')
        label(page,1075,y+34,'Astra   /   Standing')
        original=ImageOps.mirror(sprite) if row else sprite
        page.paste(original,(23,y+151))
        label(page,23,y+839,'m372sa2'+('   /   mirrored' if row else ''),detail)
        for j,k in enumerate(['old','new']):
            image=Image.open(work/f'{stage}/{k}_{side}.png').convert('RGB')
            page.paste(image.crop((80,0,720,810)),(395+j*680,y+64))
    page.save(dest/'side_compare.png')

def four():
    page=Image.new('RGB',(2072,2060),paper)
    swings=json.loads((out/'s2/gates.json').read_text())['Walk2']['swing_views']
    def spread(f):
        wrist=model.world(model.sample('Walk2',int(f)/60))[model.joints,:3,3]@axes.T
        return abs(wrist[keys.index('L Hand'),1]-wrist[keys.index('R Hand'),1])
    time=int(max(swings,key=spread))/60
    for row,(clip,t) in enumerate([('Standing',0),('Walk2',time)]):
        for j,(angle,word) in enumerate([(0,'Front'),(180,'Back'),(-90,'Right'),(90,'Left')]):
            x=8+516*j
            y=row*1030
            label(page,x+12,y+36,f'{clip}    {t:.2f} s    /    {word}')
            pic=render(0,maps,angle,508,956,.49,855,3800,clip,t)
            page.paste(pic,(x,y+65))
    page.save(dest/'sleeve_four.png')

def hands():
    page=Image.new('RGB',(2036,8*395+56),paper)
    label(page,18,30,'Hands at 1 m    /    Right and left at each sample    /    AA')
    for row,k in enumerate(['Standing','Walk2','Walking','Jog','Hit','Fidget','Death','Dead']):
        duration=model.clip_times(k)[-1]
        phases={'Hit':[.10,.33,.72],'Fidget':[.08,.38,.72],'Death':[.13,.43,.89]}.get(k,[0,.33,.67])
        for col,phase in enumerate(phases):
            t=phase*duration
            g=geometry(0,k,t)
            world=model.world(model.sample(k,t))
            joints=world[model.joints,:3,3]@axes.T*1000
            for j,(d,s) in enumerate(reversed(sides)):
                def pos(part):return joints[keys.index(d+' '+part)]
                wrist=pos('Hand')
                center=wrist*.39+pos('Middle2')*.61
                # Choose a side showing the fingers spread across the image as the hand turns.
                across=unit(pos('Index1')-pos('Pinky1'))
                normal=unit(np.cross(across,pos('Middle2')-wrist))
                angle=np.degrees(np.arctan2(normal[0],-normal[1]))
                if s*np.sin(np.radians(angle))<0:angle+=180
                angle=(angle+180)%360-180
                if k in ('Standing','Walk2','Walking','Jog'):angle=s*77
                if k=='Fidget':angle=s*64
                if k=='Death' and col==2 or k=='Dead':angle=s*109
                img=View(323,338,1.08,1000,center,angle,**g).render(maps)
                x=12+676*col+329*j
                y=58+395*row
                label(page,x+4,y+22,f'{k}   {t:.2f} s    /    {d}',detail)
                page.paste(img,(x,y+44))
    page.save(dest/'hands_clips.png')

if __name__=='__main__':
    compare()
    four()
    hands()
