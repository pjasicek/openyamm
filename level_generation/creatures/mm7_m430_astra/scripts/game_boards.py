from boards import *
from pathlib import Path
assert final
game=P/'review/stopB2/game'
def shot(run,k,width):
    root=P/'review/ingame' if run.startswith('before') else game
    im=Image.open(root/run/(k+'.png')).convert('RGB')
    return cap(im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS),run.replace('_',' ')+'    /    '+k,h=30)
for a,b in [('before','day'),('dungeon_before','dungeon')]:
    tile([[shot(g,i,1080) for g in (a,b)] for i in ('01-close','02-near','03-mid')],b)
for clip in ['death','approach','fight']:
    tile([[shot(g,f'{clip}_{i:02}',680) for g in ('before_fight','fight','dungeon_fight')] for i in (1,4,7,10,12)],'game_'+clip)
tile([[shot('lod'+str(l),s,790) for s in ('01-close','02-near','03-mid')] for l in range(4)],'game_lod')
tile([[shot(g,f'look_0{i}',980) for i in pair] for g in ['look'] for pair in [(1,2),(3,4)]],'game_look')
tile([[shot(g,i,960) for g in ['reference','reference_c']] for i in ['01-close','02-near']],'reference')
for g in game.iterdir():
    log=(g/'game.log').read_text(errors='replace')
    assert 'vsync=true' in log and 'extra-mount' not in (g/'tour.yml').read_text()
    if g.name=='shadow':assert 'model_shadow_quality=3' in log and 'shadows=true' in log
    n=len(list(g.glob('*.png')))
    assert n==(36 if 'fight' in g.name else 4 if 'look' in g.name else 3)
    print(g.name,n,flush=True)
