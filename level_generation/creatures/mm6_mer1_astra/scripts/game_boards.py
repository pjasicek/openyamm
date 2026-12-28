from boards import *
from PIL import ImageOps
def scaled(path,sz):
    return ImageOps.contain(Image.open(path).convert('RGB'),sz)
day=P/'review/ingame/before'
fight=P/'review/ingame/before_fight'
game=A/'game'
items=[]
for name in ['01-close','02-near']:
    items.extend([(caption,scaled(loc/(name+'.png'),(1024,576))) for caption,loc in
                  [('Installed',day),('Private copy',game/'day'),('Tomb',game/'tomb')]])
board('game','Merchant C, B, A  /  installed and candidate, then the candidate in the tomb',items,3)
for run in ['fight','dead','corpse','faces','lip','attack']:
    if not (game/run).exists():continue
    images=[]
    for path in sorted((game/run).glob('*.png')):
        if run=='fight' and not (fight/path.name).exists() and path.stem[-1] not in '0369':continue
        if run in ('faces','lip'):
            images.append((path.stem,Image.open(path).crop((525,325,1075,875)).convert('RGB')))
        else:images.append((path.stem,scaled(path,(536,302))))
    board('game_'+run,run+'  /  private game',images,3 if run in ['fight','faces','lip'] else 2)
for run,folder in [('fight',fight),('day',day)]:
    if not (game/run).exists():continue
    cells=[]
    for old in sorted(folder.glob('*.png')):
        if run=='fight' and int(old.stem[-2:]) not in [1,4,7,10,12]:continue
        for label,par in [('Installed',folder),('New',game/run)]:
            if (par/old.name).exists():cells.append((label+'  '+old.stem,scaled(par/old.name,(690,388))))
    board('matched_'+run,'Same game cameras   /   independent playbacks',cells,2)
items=[]
for run in ['day','lod1','lod2','lod3']:
    for path in sorted((game/run).glob('*png')):items.append((run+'   '+path.stem,scaled(path,(755,425))))
if (game/'lod1').exists():board('game_lods','Distance and forced levels   /   all tiers',items,3)
