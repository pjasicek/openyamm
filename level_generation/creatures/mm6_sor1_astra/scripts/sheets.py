"""Lay out the evaluated Blender frames without changing their aspect or relative scale."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
review=P/'review'
bg=(111,111,111)
def grey(im):
    return Image.composite(im.convert('L').convert('RGB'),Image.new('RGB',im.size,bg),im.getchannel('A'))
def get(name):
    return grey(Image.open(work/(name+'.png')))
def font(n,bold=False):
    return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def board(name,title,cells,columns,size,footer=''):
    w,h=size
    rows=(len(cells)+columns-1)//columns
    gutter=8
    canvas=Image.new('RGB',((w+gutter)*columns+gutter,66+(h+44)*rows+(42 if footer else 4)),(29,33,38))
    draw=ImageDraw.Draw(canvas)
    draw.text((18,14),'SOR1   /   01      '+title,font=font(24,True),fill=(234,226,207))
    for j,(label,im) in enumerate(cells):
        if isinstance(im,str):im=get(im)
        im=ImageOps.pad(im,(w,h),method=Image.Resampling.LANCZOS,color=bg)
        x=gutter+(j%columns)*(w+gutter)
        y=62+j//columns*(h+44)
        canvas.paste(im,(x,y))
        draw.text((x+7,y+h+7),label,fill=(223,226,229),font=font(17))
    if footer:draw.text((18,canvas.height-37),footer,font=font(17),fill=(175,197,208))
    canvas.save(review/(name+'.png'))

def edge_overlay(ref,clay):
    im=ref.convert('L').filter(ImageFilter.GaussianBlur(2.6))
    edges=np.asarray(im.filter(ImageFilter.FIND_EDGES))
    return Image.composite(Image.new('RGB',ref.size,(247,176,77)),clay,
                           Image.fromarray((edges>6).astype('uint8')*173))

def panels():
    for style,poses in [('open',['back','palm','side','little']),('fist',['thumb','palm','knuckles','back'])]:
        board('hands_'+style,'OPEN HANDS' if style=='open' else 'GRIP   /   27.6 mm shaft',
              [(side.title()+'   /   '+pose,style+'_'+pose+'_'+side) for side in ['left','right'] for pose in poses],4,(460,460))
    board('staff','TURNED STAFF',[(label,'staff_'+key) for label,key in
          [('Four tines and stone','top'),('Grip and lower binding','grip'),('Ring foot and cap','foot')]],3,(360,560))
    for a,b in [('hang','carry'),('cast','high')]:
        board('shoulder_'+a,'SHOULDER RANGE   /   '+a.upper()+'   +   '+b.upper(),
              [(name.title()+'   /   '+label,name+str(j)) for name in [a,b]
               for j,label in enumerate(['front','back','side','three-quarter'])],4,(570,570))
    for j,poses in enumerate([[(-60,0),(60,0),(0,-35),(0,35)],[(60,-35),(60,35),(-60,-35),(-60,35)]]):
        board('neck'+str(j+1),'COLLAR   /   '+['TURN AND TILT','COMBINED EXTREMES'][j],
              [(f'{yaw:+}° turn    {pitch:+}° tilt    {label}',f'n{yaw}_{pitch}_{k}') for yaw,pitch in poses
               for k,label in enumerate(['front','side'])],4,(480,480))
    board('legs','LEGS AND ROBE',[(label+'   /   '+a,name+key) for name,label in
          [('lift','45° lift'),('stride','Stride'),('kneel','Kneel')] for key,a in
          [('0','front'),('1','profile'),('2','rear'),('_cut','robe removed')]],4,(493,493))
    cells=[]
    for j in range(5):
        im=Image.open(P.parent/f'mm6_sor1/native/sor1sta{j}.png').convert('RGBA')
        im=im.crop(im.getchannel('A').getbbox())
        sprite=Image.new('RGB',im.size,bg)
        sprite.paste(im,(0,0),im)
        sprite=ImageOps.pad(sprite,(540,828),method=Image.Resampling.NEAREST,color=bg)
        cells.append((f'sor1sta{j}',sprite))
    board('standing','STANDING   /   SPRITE AND FIT STUDY',cells+[(f'{45*j}°','standing'+str(j)) for j in range(5)],5,(375,575))
    board('lineup','GAME SCALE   /   STANDING',[(label,'row_'+key) for label,key in [
        ('Woman    106.6034','pfem'),('Guard    107.27','gua'),('Peasant    101.200','pman_v2'),
        ('Cleric    110','cle'),('Mage    99.944','pmn2'),('Fighter    126.028','figc'),
        ('Installed    106.121','sor1'),('Astra    106.121','astra')]],8,(313,572),
        'Installed LOD0 at the first Standing sample   /   Astra in the temporary carry   /   common ground line')
    board('close','PERSPECTIVE   /   SAME LENS',[(label+'   /   '+str(d)+' m',f'near_{key}_{d}')
          for d in [1,1.5] for key,label in [('cle','Cleric'),('astra','Sorcerer'),('pmn2','Mage')]],3,(590,590))
