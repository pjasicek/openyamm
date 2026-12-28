"""Game contact sheets. Pixel for pixel, original camera. Keep individual captures with tours."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
review=Path(__file__).resolve().parents[1]/'review'
def sheet(name,rows):
    bands=[]
    for title,keys,top,height,width in rows:
        band=Image.new('RGB',(len(keys)*width,height+24),(37,38,43))
        ImageDraw.Draw(band).text((12,5),title,fill=(245,237,221))
        for i,k in enumerate(keys):
            with Image.open(review/'ingame'/(k+'.png')) as im:
                assert im.size==(1600,900) and top+height<=im.height
                if title.startswith("Forced"):
                    band.paste(im.crop((524,top,1036,top+height)),(width*i+(width-512)//2,24))
                else:
                    band.paste(im.crop((800-width//2,top,800+width//2,top+height)),(width*i,24))
        bands.append(band)
    assert len(set(b.width for b in bands))==1
    out=Image.new('RGB',(bands[0].width,sum(b.height for b in bands)))
    y=0
    for b in bands:
        out.paste(b,(0,y))
        y+=b.height
    out.save(review/'b'/('game'+name+'.jpg'),quality=96,subsampling=0)
sheet('Group',[(title,[key+'/01-close'],y,530,1600) for title,key,y in [
    ('Ravenshore   /   previous','old',210),('Ravenshore   /   candidate     C   B   A','group',210),
    ('Emerald Island   /   m406 reference','bar',315)]])
sheet('Walk',[('Walk2   /   '+title,[k+'/clip_03'],316,466,1232) for title,k in [('previous','oldwalk'),('candidate','walk')]])
sheet('Range',[(title+'      previous  /  candidate',[a+'/'+k,b+'/'+k],t,h,950) for title,a,b,k,t,h in [
    ('Near','old','group','02-near',332,380),('Mid','old','group','03-mid',304,300),
    ('Forced LOD2','old2','far2','01-close',214,530),('Forced LOD3','old3','far3','01-close',214,530)]])
def fight(name,pairs):
    sheet(name,[(title+'      previous  /  candidate',['oldfight/'+a,'fight/'+b],y,458,706)
          for title,a,b,y in pairs])
fight('Shot',[('Raise','shot_03','shot_03',260),('On target','shot_05','shot_05',260),
              ('After release','shot_06','shot_06',260),('Hit','hit_01','hit_01',260)])
fight('Fall',[('Stagger','death_02','death_02',258),('Fall','death_05','death_03',258),
              ('On the ground','corpse_01','corpse_01',298)])
fight('Fight',[('Closing','approach_01','approach_01',240),('Step','approach_03','approach_03',240),
               ('Raise','fight_03','fight_03',260),('Attack','fight_04','fight_04',260)])

# Match the middle dwarf in the two in-game views to the native B standing bitmap.
from native import sprite
for suffix,old,new,top in [('First','old','group',241),('Shade','oldshade','shade',241),('Dungeon','olddungeon','dungeon',201)]:
    panel=Image.new('RGB',(4*462,520),(84,82,82))
    pen=ImageDraw.Draw(panel)
    for i,(title,key) in enumerate([('Installed',old),('Candidate',new),('Native',None),('Forced LOD1','far1' if new=='group' else new+'1')]):
        pen.text((462*i+12,6),title+'    /    B',fill=(245,237,221))
        if key:
            with Image.open(review/'ingame'/key/'01-close.png') as im:
                assert im.size==(1600,900)
                panel.paste(im.crop((524,top,986,top+496)),(462*i,24))
        else:
            im=sprite('sa0',1)
            im=im.resize((round(446*im.width/im.height),446),Image.Resampling.NEAREST)
            panel.paste(im,(1155-im.width//2,41),im)
    panel.save(review/'b'/('game'+suffix+'.jpg'),quality=97,subsampling=0)

with (review/'b/light.log').open('w') as log:
    print('Middle B, RGB screenshot luma (.2126, .7152, .0722). min / median / p95 / max. Right, bottom exclusive.',file=log)
    for name in ['group','far1','shade','shade1','dungeon','dungeon1']:
        with Image.open(review/'ingame'/name/'01-close.png') as im:
            assert im.size==(1600,900)
            dy=-40 if name.startswith('dungeon') else 0
            for part,(x,y,u,v) in [('helmet',(770,298,792,320)),('chest',(843,457,862,483)),('apron',(790,546,810,565))]:
                rect=x,y+dy,u,v+dy
                grey=np.array(im.crop(rect).convert('RGB'))@[.2126,.7152,.0722]
                print(name,part,rect,np.percentile(grey,[0,50,95,100]).round(1),file=log)
