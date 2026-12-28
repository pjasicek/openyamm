"""Game frames only. Keep the two original capture folders intact."""
from boards import *
from PIL import ImageOps
G=OUT/'game'
baseline=P/'review/ingame'
def frame(folder,name,width):
    im=Image.open(folder/name).convert('RGB')
    return ImageOps.contain(im,(width,round(width*9/16)),Image.Resampling.LANCZOS)
def compare(title,tag,dirs,names,sub,w):
    h=round(w*9/16)
    im=board(len(names)*w,len(dirs)*h,title,sub)
    for k,d in enumerate(dirs):
        for j,s in enumerate(names):
            shot=frame(d,s+'.png',w-2)
            tile(im,shot,j*w,72+k*h)
    save(im,tag)
if OUT.name=='stopB3':
    previous=OUT.parent/'stopB2/game'
    compare('440    /    Ravenshore    ·    three tiers','day',
            [previous/'old_day',previous/'day',G/'day'],['01-close','02-near','03-mid'],
            'Installed    /    STOP B2    /    STOP B3     ·     beach, size 1.6    ·    red, blue, green',975)
    compare('440    /    Tomb    ·    three tiers','dungeon',
            [previous/'old_dark',previous/'dark',G/'dark'],['01-close','02-near'],
            'Installed    /    STOP B2    /    STOP B3    ·    6t5.blv, interior light, unaltered exposure',1280)
    sys.exit(0)
compare('440    /    Ravenshore    ·    three tiers','day',
        [baseline/'before',G/'old_day',OUT.parent/'stopB/game/day',G/'day'],['01-close','02-near','03-mid'],
        'Before    /    installed    /    STOP B    /    STOP B2       ·       beach, size 1.6    ·    red, blue, green',975)
compare('440    /    Tomb    ·    three tiers','dungeon',
        [G/'old_dark',OUT.parent/'stopB/game/dark',G/'dark'],['01-close','02-near'],
        'Installed    /    STOP B    /    STOP B2    ·    6t5.blv, interior light, unaltered exposure',1280)
compare('440    /    Live combat','fight',
        [baseline/'before_fight',G/'fight'],['death_01','approach_01','approach_05','fight_02','fight_09'],
        'Original before run    /    Astra    ·    same events, live timing varies',602)
if (G/'rest/rest_14.png').exists():
    compare('440    /    Landing and rest','landing',[G/'old_rest',G/'rest'],
            [f'rest_{i:02d}' for i in [0,2,4,6,14]],'Installed and Astra    ·    corpses retained, time scale 0.36, all three tiers',632)
im=board(6*576,9*324,'440    /    Live fight    ·    Astra',
         'Fall, approach and combat at the shore    ·    compare to the installed actors in fight.jpg')
for i,name in enumerate([f'{tag}_{i+1:02d}.png' for tag,num in [('death',12),('approach',12),('fight',30)] for i in range(num)]):
    tile(im,frame(G/'fight',name,574),(i%6)*576,72+i//6*324)
save(im,'game_sequence')
