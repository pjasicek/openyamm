"""Private game readback and comparisons with the installed merchant and texture reference."""
from boards import *
from PIL import ImageOps
ingame=P/'review/ingame'
ref=P.parent/'mm7_m406_astra/review/ingame'
game=A/'game'
rows=[]
for file,old,run,bar in [
        ('01-close',ingame/'before','day','after_s6'),
        ('02-near',ingame/'before','day','after_s6'),
        ('fight_06',ingame/'before_fight','fight','after_s6_fight'),
        ('02-near',game/'installed2','lod2','after_lod2'),
        ('02-near',game/'installed3','lod3','after_lod3')]:
    for label,folder in [('Installed MM6',old),('S5',game/run),('MM7 reference',ref/bar)]:
        path=folder/(file+'.png')
        rows.append((f'{label}   /   {run}   {file}',ImageOps.fit(Image.open(path).convert('RGB'),(833,469))))
board('lineup','In the game    /    installed, candidate and MM7 texture reference    /    separate runs',rows,3)
rows=[]
for level in '123':
    for run in ['installed','lod']:
        path=game/(run+level)/'01-close.png'
        rows.append((f'{run} {level}',ImageOps.fit(Image.open(path).convert('RGB'),(983,553))))
board('forced','Forced LODs 1 to 3   /   installed left, S5 right',rows,2)
with (A/'runs.tsv').open('w') as stream:
    print('run','pictures','minimum_timestamp','shadow_quality_3','shadows_on','forced_level',sep='\t',file=stream)
    for run,count in dict(day=3,faces=3,tomb=3,attack=20,fight=54,dead=10,corpse=4,shadow=3,
                          lod1=3,lod2=3,lod3=3,installed1=3,installed2=3,installed3=3).items():
        folder=game/run
        log=(folder/'game.log').read_text(errors='replace')
        images=list(folder.glob('*.png'))
        assert len(images)==count and 'model_shadow_quality=3' in log
        shadow='shadows=true' in log
        if run=='shadow':assert shadow
        stamp=min(im.stat().st_mtime for im in images)
        if not run.startswith('installed'):assert stamp>(P/'ready/mm6_mer1.glb').stat().st_mtime
        force=int(run[-1]) if run[-1].isdigit() else -1
        assert f' lod={force} ' in log or force<0
        print(run,len(images),stamp,True,shadow,force,sep='\t',file=stream)
