"""Review crops from hash-verified captures of the mounted actors. Original PNGs stay beside each tour."""
from common import P,save,sha
from sheets import sheet
from PIL import Image,ImageDraw,ImageFont
import json

game=P/'review/game'
def capture(version,site,name,quality=3):
    folder=game/f'{version}-{site}-q{quality}'
    receipt=json.loads((folder/'capture-receipt.json').read_text())
    cook=json.loads((P/f'review/{version}/cook.json').read_text())
    path=folder/(name+'.png')
    assert receipt['actual_ids']==[481,482,483] and receipt['cook']==cook['runtime_sha256']
    assert receipt['shots'][path.name]==sha(path)
    return path

place=capture('after','field','flight')
source=Image.open(place)
assert source.size==(1280,720)
plate=Image.new('RGB',(960,382),'#22282b')
d=ImageDraw.Draw(plate)
def font(size):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size)
d.text((20,13),'New Sorpigal  ·  all three native MM6 actors in one frame',font=font(23),fill='white')
box=(312,422,968,600)
plate.paste(source.crop(box).resize((960,260),Image.Resampling.LANCZOS),(0,59))
for i,(id,name,tier) in enumerate([(481,'Bat','A'),(482,'Giant Bat','B'),(483,'Vampire Bat','C')]):
    d.text((24+i*314,333),f'{id}   {name}   ·   {tier}',font=font(21),fill='white')
plate.save(game/'three-variants.jpg',quality=94)
save(game/'three-variants.json',dict(original=str(place),sha256=sha(place),crop=box,receipt=str(place.parent/'capture-receipt.json')))
for site in ('temple','ceiling','field'):
    rows=[(label+' · '+ver,capture(ver,site,f)) for f,label in [('flight','Fly'),('strike','Bite'),('hit','Recoil'),('belly','Dead at floor'),('fall','Lethal hit'),('landing','Landing'),('rest','Settling'),('corpse','After sink')] for ver in ['before','after']]
    sheet(rows,game/(site+'-comparison.jpg'),540,304,2,site+' · same native camera, light settings and three table rows')
rows=[(f'{side} · {dist} units · shadow {q}',capture('after','field',f'distance-{dist}-{side}',q))
      for dist in [480,990,2100] for side in ['left','right'] for q in [1,3]]
sheet(rows,game/'distance-shadows.jpg',420,237,4,'New Sorpigal · automatic colour LOD · low and high shadow quality')
