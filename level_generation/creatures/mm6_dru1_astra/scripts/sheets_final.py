"""Print-scale review sheets with unaltered render pixels. Scale only the references for comparison."""
from tiers import *
from PIL import ImageOps
lit=w/'lit3c'
back=(40,45,52)
gold=(230,190,126)
def flatten(im):
    pic=Image.new('RGB',im.size,back)
    pic.paste(im,mask=im.getchannel('A'))
    return pic
def shot(stem):
    return flatten(Image.open(lit/(stem+'.png')).convert('RGBA'))
def title(pic,at,label,size=23,fill=gold):
    ImageDraw.Draw(pic).text(at,label,font=ImageFont.truetype('DejaVuSans.ttf',size),fill=fill)
def strip(images,labels):
    width=sum(x.width for x in images)+12*(len(images)-1)
    result=Image.new('RGB',(width,54+max(x.height for x in images)),back)
    x=0
    for im,l in zip(images,labels,strict=True):
        title(result,(x+16,12),l)
        result.paste(im,(x,54))
        x+=im.width+12
    return result
for name,box in dict(boots=(294,976,730,1494),panel=(344,492,680,909)).items():
    which=2 if name=='cloak_back' else 1
    ref=flatten(Image.open(next((P/'references_hd').glob(f'0{which}*'))).convert('RGBA')).crop(box)
    full=shot(name)
    ref=ref.resize((round(ref.width*full.height/ref.height),full.height),Image.Resampling.LANCZOS)
    others=[shot('palm')] if name=='hands' else []
    strip([ref,full,*others],[f'0{which}   /   MASTER','A   /   '+name.upper().replace('_',' ')]+['PALM']*len(others)).save(folder/f'{name}.png')
shot('shoulder').save(folder/'shoulder.png')
previews=[]
for tier,pal,name in zip('abc',ids,names):
    sprite=flatten(Image.open(native/f'dru1sta0_{pal}.png').convert('RGBA')).resize((372,588),Image.Resampling.NEAREST)
    original=Image.new('RGB',(372,600),back)
    original.paste(sprite,(0,6))
    previews.append(strip([original,shot(f'{tier}_0').resize((304,600),Image.Resampling.LANCZOS)],
                          [f'{tier.upper()}    /    {pal}',name]))
result=Image.new('RGB',(sum(im.width for im in previews),previews[0].height),back)
for i,pic in enumerate(previews):result.paste(pic,(pic.width*i,0))
result.save(folder/'sprites.png')

def stack(rows,cols,name):
    a,b=rows[0].size
    result=Image.new('RGB',(a*cols,b*(len(rows)//cols)),back)
    for i,im in enumerate(rows):
        assert im.size==(a,b)
        result.paste(im,(i%cols*a,i//cols*b))
    result.save(folder/(name+'.png'))

stack([strip([shot(f'bust{a}') for a in angles],[f'A    /    {a}°' for a in angles])
       for angles in [(0,25,80),(180,-80,-25)]],1,'busts')
rows=[]
for i,angle,cx,cy in [(6,0,628,502),(7,25,518,512),(8,60,485,496),(8,90,501,496)]:
    master=flatten(Image.open(next((P/'references_hd').glob(f'{i:02}*'))).convert('RGBA'))
    ref=master.crop((cx-292,cy-290,cx+292,cy+290)).resize((1250,1240),Image.Resampling.LANCZOS)
    rows.append(strip([ref,shot(f'face{angle}')],[f'{i:02}    /    MASTER',f'A    /    {angle}°    /    1.45 m']))
stack(rows,1,'face')
