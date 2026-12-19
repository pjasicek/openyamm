"""Lay out the lit review on a common grey ground. The two comparison scales stay fixed."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
P=Path(__file__).resolve().parents[1]
src=P/'work/s3b/lit3'
out=P/'review/s3b'
bg=(115,117,120)
def raw(key):
    return Image.open(src/(key+'.png')).convert('RGBA')
def tile(key):
    layer=raw(key)
    back=Image.new('RGB',layer.size,bg)
    back.paste(layer,mask=layer.getchannel('A'))
    return back
def sheet(name,title,rows):
    cols=len(rows[0])
    sizes=[max(row[i][0].width for row in rows) for i in range(cols)]
    heights=[max(pic.height for pic,_ in row) for row in rows]
    W,H=sum(sizes)+5*(cols-1)+24,sum(heights)+36*len(rows)+59
    page=Image.new('RGB',(W,H),(29,33,39))
    d=ImageDraw.Draw(page)
    d.text((14,12),title,font=ImageFont.truetype('DejaVuSans-Bold.ttf',19),fill='#f3e6cf')
    y=48
    for row,h in zip(rows,heights):
        x=12
        for (im,label),w in zip(row,sizes):
            d.rectangle((x,y,x+w-1,y+h-1),fill=bg)
            page.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
            d.text((x+3,y+h+5),label,font=ImageFont.truetype('DejaVuSans.ttf',15),fill='#d5d9de')
            x+=w+5
        y+=h+36
    page.save(out/(name+'.png'))
    print(name,page.size)
def line(pairs):
    return [(tile(key),text) for key,text in pairs]
def size(im,h):
    return im.resize((round(im.width*h/im.height),h),Image.Resampling.LANCZOS)
def native(layer):
    cut=layer.crop(layer.getchannel('A').getbbox())
    if cut.height!=257:cut=size(cut,257)
    assert cut.width<=192
    back=Image.new('RGB',(192,281),bg)
    back.paste(cut,((192-cut.width)//2,12),cut.getchannel('A'))
    return back
for a,tone in zip('abcd',['801    /    Crimson','802    /    Green','803    /    Steel blue','Violet']):
    sheet(f'tier_{a}',f'Mage    /    {a.upper()}    ·    {tone}',[line([(a+'_'+k,x) for k,x in
          zip(['front','turn','side','back'],['Front','34°','Profile','Rear'])])])
pairs=[]
for i in range(6,11):
    layer=Image.open(next((P/'references_hd').glob(f'{i:02}*.png')))
    back=Image.new('RGB',layer.size,(128,)*3)
    back.paste(layer,mask=layer.getchannel('A').point(lambda x:255 if x>=128 else 0))
    key=f'head_{i:02}'
    row=[(size(back,724),f'Master {i:02}'),(size(tile(key),724),'Mage    /    matching camera')]
    pairs.append(row)
    for j,(im,_) in enumerate(row):im.save(src/f'compare{i}_{j}.png')
sheet('head_pairs','Face, beard and nape    /    colour masters and lit materials',pairs)
for distance in [2,4]:
    angles=[0,35,90,135,180,225]
    sheet(f'head_{distance}m',f'Party eye    /    {distance} m    ·    1.761 m eye height    ·    same lens',
          [line([(f'eye_{distance}_{a}',f'{a}°') for a in row]) for row in [angles[:3],angles[3:]]])
sheet('hands','Hands    /    Standing',[line([('hand_R','Right    ·    ash grip'),('hand_L','Left    ·    at rest')])])
sheet('mantle','Mantle    /    folded edge and lining',[line([('hem','Rear    ·    hem'),('lining','From below    ·    63°')]),
       line([('neck','Collar and throat'),('inside','Isolated mantle    ·    lining from below')])])
sheet('staff','Ash    /    shaft and worn crown',[line([('staff','Whole staff'),('club','Club    ·    oblique')])])
sheet('company','Standing    /    same scale, camera and studio light',[line([('pfem','Peasant woman'),('gua','Guard'),
      ('pman','Peasant man'),('a_front','Mage    ·    A')])])
sheet('actions','Attack and Dead    /    staff attached',[line([('Attack','Attack    ·    release at 0.980 s'),('Dead','Dead    ·    held pose')])])
for name in ['elbow','belt','boots','Attack','Dead']:
    tile(name).save(out/(name+'.png'))
samples=[]
for i,k in enumerate('abc'):
    im=Image.open(P.parent/f'mm6_pmn2/native_variants/pmn2sta0_{801+i}.png')
    assert im.getchannel('A').getbbox()[3]-im.getchannel('A').getbbox()[1]==257
    samples.extend([(native(im),f'Native {801+i}'),(native(raw(k+'_front')),f'Mage {k.upper()}')])
samples.append((native(raw('d_front')),'D    ·    no sprite'))
sheet('native','Standing    /    native height of 257 px',[samples])
pairs=[]
for m in [4,6,8]:
    row=[]
    for degree in [0,1]:
        im=tile(f'mip_{m}_{degree}')
        b=raw(f'mip_{m}_{degree}').getbbox()
        assert 0<b[0]<b[2]<im.width
        x=(b[0]+b[2])//2
        y=(b[1]+b[3])//2
        row.append((im.crop((x-159,y-281,x+159,y+281)),f'{m} m   ·   {degree}°'))
    pairs.extend(row)
sheet('distance','Wool    /    neighbouring views    ·    52° vertical    ·    1080 px, cropped at 1∶1',[pairs])
