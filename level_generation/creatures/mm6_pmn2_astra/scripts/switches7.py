"""Lay out house captures at the tested sizes and with nearest-neighbour enlargement."""
from pathlib import Path
import csv
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]
src=P/'work/s7/shots'
dest=P/'review/s7'
def font(n,bold=True):
    return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
bg='#111d28';tile='#414e59';old='#2a4157';new='#1c5452'
widths=[450,180,72]
labels=['Standing00','Walking23','Jog28','Attack45','Attack89','Cast80','Hit20','Death50','Dead00']
titles=['Standing','Walking 0.23','Jog 0.28','Attack 0.45','Attack 0.89','Cast 0.80','Hit 0.20','Death 0.50','Dead']
with (dest/'scores.tsv').open() as scores:
    rows=list(csv.DictReader(scores,delimiter='\t'))
    assert len(rows)==3*(3*len(labels)+2)
    for row in rows:
        l=int(row['lod'])
        assert int(row['switch_px'])==widths[l-1]
        assert float(row['outline_pct'])<=[5,6,13][l-1] and float(row['colour_diff'])<=[15,16,19.5][l-1],row
def read(model,case,l,view):
    n=widths[l-1]
    with Image.open(src/f'{model}_{case}'/f'lod{l}_{view}.png') as im:
        return im.convert('RGBA').resize((n,n),Image.Resampling.LANCZOS)
def put(im,x,y,zoom=1):
    if zoom!=1:im=im.resize((im.width*zoom,im.height*zoom),Image.Resampling.NEAREST)
    sheet.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)
def start(width,height,title,description):
    global sheet,d
    sheet=Image.new('RGB',(width,height),bg)
    d=ImageDraw.Draw(sheet)
    d.text((24,14),'FREE HAVEN    /    MAGE     •     07     /     '+title,font=font(31))
    d.text((26,61),description,font=font(22,False),fill='#bccdd7')
def band(x,y,w,h,label,color=old,n=23):
    d.rectangle((x,y,x+w-5,y+h-5),fill=color)
    d.text((x+w/2,y+h/2-2),label,anchor='mm',font=font(n))
def compare(l,case,view,prop=False):
    versions=['OldStaff','Staff'] if prop else ['Installed','A']
    pair=[read(m,case,l,view) for m in versions]
    bounds=[im.getchannel('A').getbbox() for im in pair]
    lo=min(b[0] for b in bounds);hi=max(b[2] for b in bounds)
    return [im.crop((lo,0,hi,im.height)) for im in pair]
start(3300,2680,'Switch sizes','Installed and reduced pairs at 1× and 3×. The staff is shown separately. Both mage candidates share these levels. Each enlargement repeats the exact switch pixels.')
y=112
for l,(before,after,staff_old,staff_new) in enumerate([(7072,4500,384,250),(3836,1900,160,100),(2516,1000,94,54)],1):
    size=widths[l-1]
    h=size*3+13
    band(12,y,3278,52,f'LOD {l}     /     {size} px           •           Standing     /     front           •           Staff     /     side',n=26)
    y+=52
    x=12
    for prop,zoom,cell in [(False,1,345),(False,3,945),(True,1,139),(True,3,210)]:
        pair=compare(l,'Standing00','side' if prop else 'front',prop)
        for j,im in enumerate(pair):
            count=([staff_old,staff_new] if prop else [before,after])[j]
            text=('New' if j else 'Old')+f' {count:,}  ·  {zoom}×'
            band(x,y,cell,42,text,new if j else old,14 if cell<150 else 18)
            d.rectangle((x,y+42,x+cell-5,y+42+h-4),fill=tile)
            assert im.width*zoom<cell-4
            put(im,x+cell/2,y+42+h/2,zoom)
            x+=cell
    y+=42+h+14
sheet.crop((0,0,sheet.width,y)).save(dest/'lods.png')
start(3240,4450,'Pose checks','Every pair shows the installed level on the left and the candidate on the right. LOD0 compares the two options. The far pairs are enlarged from the original switch pixels.')
y=109
x=199
sizes=[(460,1),(460,1),(370,2),(226,3)]
for l,(cell,zoom) in enumerate(sizes):
    band(x,y,2*cell,46,['LOD0    /    A → B','LOD1    /    450 px','LOD2    /    180 px × 2','LOD3    /    72 px × 3'][l],new)
    x+=cell*2
for i,case in enumerate(labels):
    y=160+i*470
    view=['front','q34','front','q34','front','front','front','side','q34'][i]
    band(8,y,187,462,titles[i],old,21)
    x=199
    for l,(cell,zoom) in enumerate(sizes):
        for j,m in enumerate(['Installed','A' if l else 'B']):
            im=Image.open(src/f'{m}_{case}'/f'lod{l}_{view}.png').convert('RGBA')
            n=widths[max(l-1,0)]
            im=im.resize((n,n),Image.Resampling.LANCZOS)
            box=im.getchannel('A').getbbox()
            im=im.crop((box[0],0,box[2],im.height))
            d.rectangle((x,y,x+cell-5,y+458),fill=tile)
            assert im.width*zoom<=cell-7
            put(im,x+cell/2,y+229,zoom)
            x+=cell
sheet.crop((0,0,sheet.width,y+472)).save(dest/'poses.png')
