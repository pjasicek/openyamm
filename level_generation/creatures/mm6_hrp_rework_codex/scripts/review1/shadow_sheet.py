"""Show the same far camera at native size and 4x, with the live colour and cascade choices."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from trace_scores import captures, review

font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
roles = ['Standing', 'Attack', 'Dead']
profiles = [(0, 'Shadows off'), (1, 'Low'), (3, 'High')]
sheet = Image.new('RGB', (4*240, 3*285), (28, 32, 38))
draw = ImageDraw.Draw(sheet)
for i, role in enumerate(roles):
    cells = []
    for q, profile in profiles:
        folder = review/'game'/f'after-556-q{q}-final-shadow-pair'
        frame = role+'-L3'
        layers = dict(captures(folder))[frame]
        c = layers[-1]
        assert c['selected'] == 3
        im = Image.open(folder/(frame+'.png')).convert('RGB')
        w,h = im.size
        assert (w,h) == (1664,900)
        if not cells:
            d = c['center_y']-c['camera_y']
            x = round(w/2+c['focal']*(c['center_x']-c['camera_x'])/d)
            y = round(h/2-c['focal']*(c['center_z']-c['camera_z'])/d)
            box = (x-29,y-29,x+29,y+29)
        crop = im.crop(box)
        levels = '/'.join(str(v['selected']) for k,v in sorted(layers.items()) if k>=0)
        cells.append((crop,profile,f"{c['diameter_px']:.1f}px  C3"+(f'  shadows {levels}' if levels else '')))
    high=np.array(cells[2][0],dtype=int)
    off=np.array(cells[0][0],dtype=int)
    difference=Image.fromarray(np.minimum(255,3*np.abs(high-off)).astype('uint8'))
    cells.append((difference,'High / off difference ×3','Includes scene motion'))
    for j,(im,profile,label) in enumerate(cells):
        x,y=j*240,i*285
        draw.text((x+4,y+2),f'{role} · {profile}',font=font)
        draw.text((x+4,y+23),label,font=font)
        sheet.paste(im.resize((232,232),Image.Resampling.NEAREST),(x+4,y+47))
sheet.save(review/'far-shadow-pair.png',optimize=True)
