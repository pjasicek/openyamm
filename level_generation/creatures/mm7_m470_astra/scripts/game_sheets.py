"""Same-camera game comparisons. Only crop or resize, no colour grading."""
import sys
from common import OUT,MODEL
from posed import board
from PIL import Image,ImageStat

base=OUT.parent/'ingame'
def shot(run,key,crop=None,scale=1,folder=OUT):
    if run.startswith(('old_', 'S3_')):folder=OUT.parent/'stopB'
    path=(base/run if run.startswith('before') else folder/'game'/run.removeprefix('S3_'))/(key+'.png')
    im=Image.open(path).convert('RGB')
    assert im.size==(1600,900),path
    if crop: im=im.crop(crop)
    if scale!=1:
        im=im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)
    return im

if '--grade' in sys.argv:
    for label,count in [('day',6),('dungeon',3)]:
        shots=list((OUT/'game'/label).glob('*.png'))
        assert len(shots)==count and all(x.stat().st_mtime>MODEL.stat().st_mtime for x in shots)
        cells=[]
        for key in ['01-close','02-near']:
            crop=(135,260,1465,900) if key=='01-close' else (350,235,1250,730)
            for name,folder in [('B2',OUT.parent/'stopB2'),('B3',OUT)]:
                im=shot(label,key,crop,folder=folder)
                tile=Image.new('RGB',(1330,640),(31,35,42))
                tile.paste(im,((1330-im.width)//2,(640-im.height)//2))
                cells.append((tile,f'{name}    {label}    {key[3:]}    C / B / A'))
        board('game_'+label,cells,2)
    sys.exit()

for label,left,right,n in [('before_after','before','day',3),('day','old_day','day',3),
                            ('dungeon','old_dungeon','dungeon',2)]:
    cells=[]
    for key in ['01-close','02-near','03-mid'][:n]:
        for run in ([left,right] if label=='before_after' else [left,'S3_'+right,right]):
            cells.append((shot(run,key,scale=.65),f'{run}    {key[3:]}    C / B / A'))
    board('game_'+label,cells,2 if label=='before_after' else 3)

board('game_faces',[(shot(run,f'0{i+4}-tier_{i}',(535,215,1065,800)),title+'   '+tier)
       for run,title in [('old_day','Installed'),('S3_day','STOP B'),('day','Candidate')]
       for i,tier in enumerate(['Ghast','Ghoul','Revenant'])],3)
board('game_look',[(shot('look',f'look_{i:02d}',(120,310,1480,880),.7),f'Look   {i}') for i in range(1,5)],2)
board('game_dead',[(shot('corpse',k,crop=(0,290,1600,900)),k) for k in ('01-front','02-behind','03-side')],1)
board('game_fight',[(shot(run,f'{clip}_{i:02d}',(300,65,1300,890),.75),f'{run}   {clip}  {i}')
       for clip,old,new in [('approach',7,7),('fight',2,3),('fight',3,4),('fight',4,5)]
       for run,i in [('before_fight',old),('fight',new)]],2)
board('game_death',[(shot(run,f'death_{i:02d}',(390,308,1210,844)),f'{run}   death   {i}')
       for old,new in [(1,1),(4,2),(8,6),(12,12)]
       for run,i in [('before_fight',old),('fight',new)]],2)
board('game_far',[(shot(run,key,crop),run+'    '+key) for key,crop in [
     ('02-near',(390,242,1210,732)),('03-mid',(390,242,1210,732))] for run in ['day','lod2','lod3']],3)
board('reduction_trial',[(shot(run,'01-close',(597,334,1003,812)),title+'   '+level)
      for title,prefix in [('STOP B','S3_'),('Final','')] for level in ['lod2','lod3']
      for run in [prefix+level]],2)

# Landmarks in the same 1220 x 290 strip of the 1600 x 900 game image.
# Columns are cheek, neck, crest, and suit. Samples avoid the eyes, rings and cords.
samples={
    'old_day': [[(133,95),(133,133),(134,44),(155,228)],
                [(623,94),(610,132),(607,45),(636,225)],
                [(1087,95),(1086,134),(1087,46),(1062,226)]],
    'day': [[(150,80),(142,133),(146,34),(166,218)],
            [(623,81),(611,126),(610,34),(640,219)],
            [(1071,80),(1081,129),(1076,34),(1054,213)]]}
samples['S3_day']=samples['day']
shots=sorted((OUT/'game/switch').glob('*.png'))
assert len(shots)==13
board('game_switches',[(shot('switch',shots[i].stem,(580,255,1020,695)),shots[i].stem+'   automatic') for i in
      [1,2,4,6,1,2,3,4,5,6,7,8,9,10,11,12]],4)
samples['before']=samples['old_day']
with (OUT/'game_luma.tsv').open('w') as stream:
    print('run tier region x y width height mean_luma_255 mean_HSV_s_percent',file=stream)
    for run,rows in samples.items():
        im=shot(run,'01-close')
        for tier,row in zip('CBA',rows):
            for part,(x,y),r in zip(['cheek','neck','hair','suit'],row,[3,6,6,7]):
                x+=190
                y+=350
                box=im.crop((x-r,y-r,x+r+1,y+r+1))
                luma=ImageStat.Stat(box.convert('L')).mean[0]
                sat=ImageStat.Stat(box.convert('HSV')).mean[1]/2.55
                print(run,tier,part,x,y,box.width,box.height,round(luma,2),round(sat,2),file=stream)
