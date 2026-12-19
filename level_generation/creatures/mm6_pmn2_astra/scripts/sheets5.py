"""Original-resolution comparisons of the two game captures and the local desktop material renders."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont

P=Path(__file__).resolve().parents[1]
src=P/'work/s5/shots'
dest=P/'review/s5'
bg='#242932'
text='#f2e7d5'
muted='#c4cbd0'
def label(x,y,t,size=17,ink=text):
    font=ImageFont.truetype('DejaVuSans-Bold.ttf' if ink==text else 'DejaVuSans.ttf',size)
    ImageDraw.Draw(page).text((x,y),t,font=font,fill=ink)
def sheet(w,h,title,legend):
    global page
    page=Image.new('RGB',(w,h),bg)
    label(18,9,title,21)
    label(18,38,legend,16,muted)
def shot(name,x,y,width=None):
    im=Image.open(src/f'{name}.png')
    if width:
        left=(im.width-width)//2
        l,t,r,b=im.getbbox()
        assert l>left and r<left+width and t>0 and b<im.height
        im=im.crop((left,0,left+width,im.height))
    page.paste(im,(x,y),im.getchannel('A'))
def save(name):
    page.save(dest/f'{name}.png')

sheet(1456,1836,'Free Haven mage    /    colour and surface review',
      'Top row from the game at 09:00. Two lower rows rendered locally with morning sun and decoded desktop textures.')
for i,(t,x) in enumerate([('A',1260),('B',802),('C',346)]):
    for j,(folder,desc) in enumerate([('before','Original'),('after','Installed S4')]):
        px=12+i*480+j*234
        label(px,70,f'{t}    {desc}',16)
        scene=Image.open(P/f'review/ingame/{folder}/01-close.png')
        page.paste(scene.crop((x-115,390,x+115,900)),(px,95))
for i,t in enumerate('ABCD'):
    for j,a in enumerate((0,34)):
        px=13+(2*(i%2)+j)*360
        py=622+606*(i//2)
        label(px+12,py,f'{t}     /     Stage 5     /     {a}°')
        shot(f'{t}_{a}',px,py+21,348)
save('game_like')

sheet(1792,1310,'Mantle, jerkin and belt    /    desktop colour and normal maps',
      'Fixed camera, sun and exposure. Distances measured to the front of the chest. 1080 px at 52° vertical, shown at 1:1.')
for j,t in enumerate('AC'):
    for col,d in enumerate([1,2]):
        for i,k in enumerate(['before','cooked']):
            x,y=12+(2*col+i)*444,72+j*616
            label(x,y,f'{t}    /    {d} m    /    '+['Installed S4','Stage 5'][i])
            shot(f'{k}{t}_{d}',x,y+27)
save('grain')

sheet(1464,2390,'Small camera turn    /    desktop maps at 4, 6 and 8 metres',
      'Each pair moves from 0° to 1°. Same light and focal length throughout, cropped without scaling.')
for i,t in enumerate('ABCD'):
    x=12
    y=67+i*580
    for d,w in [(4,320),(6,216),(8,164)]:
        for a in range(2):
            label(x+8,y,f'{t}   /   {d} m   /   {a}°',16)
            shot(f'{t}_{d}_{a}',x,y+22+(556-round(2224/d))//2,w)
            x+=w
        x+=16
save('distance')
