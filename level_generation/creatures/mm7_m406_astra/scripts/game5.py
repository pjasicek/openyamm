"""Pair the private game captures with the corresponding installed tours at integer 2x scale."""
from photos import *
import yaml
out=R/'s5'
runs=R/'ingame'
pre=sys.argv[1] if len(sys.argv)>1 else 's5final'
def pair(which):
    baseline={'':'after_eyes','_look':'after_eyes_look','_fight':'s5installed_fight'}[which]
    dirs=(runs/baseline,runs/(pre+which))
    tours=[yaml.safe_load((d/'tour.yml').read_text()) for d in dirs]
    for tour in tours:tour.pop('output_dir')
    assert tours[0]==tours[1]
    return dirs
def tile(path,box,scale,label):
    with Image.open(path) as src:
        assert src.size==(1600,900)
        c=src.crop(box).convert('RGB')
    w,h=round(c.width*scale),round(c.height*scale)
    im=Image.new('RGB',(w,h+28),(32,39,48))
    im.paste(c.resize((w,h),Image.Resampling.NEAREST if scale>1 else Image.Resampling.LANCZOS),(0,28))
    ImageDraw.Draw(im).text((9,4),label,fill='white',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14))
    return im
def compare(name,which,rows):
    dirs=pair(which)
    items=[]
    for shot,box in rows:
        for i,d in enumerate(dirs):
            label='Installed   11,688' if not i else 'Private   10,560'
            items.append(tile(d/(shot+'.png'),box,2,label+'     /     '+shot+'     /     2×'))
    sheet(items,2).save(out/f'game_{name}_2x.png')
dirs=pair('_fight')
for k,d in enumerate(dirs):
    shots=sorted(d.glob('*.png'))
    assert len(shots)==36
    sheet([tile(f,(310,160,1290,840),.22,f.stem) for f in shots],6).save(out/('tour_private.png' if k else 'tour_installed.png'))
compare('close','',[('01-close',(x-160,302,x+160,674)) for x in (318,802,1285)])
compare('greaves','',[('01-close',(225,585,455,895)),('01-close',(1090,585,1320,895))])
compare('look','_look',[(f'look_{k:02}',(666,393,936,637)) for k in range(1,5)])
compare('fight','_fight',[('approach_08',(500,290,1080,728)),('fight_06',(500,233,1080,671)),('fight_11',(500,280,1080,718))])
