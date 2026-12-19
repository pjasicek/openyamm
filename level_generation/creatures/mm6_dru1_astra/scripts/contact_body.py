"""Print-scale review sheets with unaltered render pixels. Scale only the references for comparison."""
from tiers import *
from PIL import ImageOps
lit=w/'lit_body'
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
for name,box in dict(chest=(277,235,747,540),belt=(365,443,661,622),hands=(728,606,880,824),
                     boots=(294,976,730,1494),panel=(344,492,680,909),cloak_back=(153,0,871,1524)).items():
    which=2 if name=='cloak_back' else 1
    ref=flatten(Image.open(next((P/'references_hd').glob(f'0{which}*'))).convert('RGBA')).crop(box)
    full=shot(name)
    ref=ref.resize((round(ref.width*full.height/ref.height),full.height),Image.Resampling.LANCZOS)
    others=[shot('palm')] if name=='hands' else []
    strip([ref,full,*others],[f'0{which}   /   MASTER','A   /   '+name.upper().replace('_',' ')]+['PALM']*len(others)).save(folder/f'{name}.png')
shot('gold_2m').save(folder/'gold_2m.png')
previews=[]
for tier,pal,name in zip('abc',ids,names):
    rows=[]
    for j in [0,180]:
        angles=range(j,j+180,45)
        rows.append(strip([shot(f'{tier}_{a}') for a in angles],[f'{tier.upper()}    /    {a}°' for a in angles]))
    table=Image.new('RGB',(rows[0].width,2*rows[0].height),back)
    for j,row in enumerate(rows):table.paste(row,(0,j*row.height))
    table.save(folder/f'turntable_{tier.upper()}.png')
    sprite=flatten(Image.open(native/f'dru1sta0_{pal}.png').convert('RGBA')).resize((372,588),Image.Resampling.NEAREST)
    original=Image.new('RGB',(372,600),back)
    original.paste(sprite,(0,6))
    previews.append(strip([original,shot(f'{tier}_0').resize((304,600),Image.Resampling.LANCZOS)],
                          [f'{tier.upper()}    /    {pal}',name]))
result=Image.new('RGB',(sum(im.width for im in previews),previews[0].height),back)
for i,pic in enumerate(previews):result.paste(pic,(pic.width*i,0))
result.save(folder/'sprites.png')
