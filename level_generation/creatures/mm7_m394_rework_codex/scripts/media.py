"""Make the handoff sheets from the browser and the game's own capture output."""
from pathlib import Path
import json
import re
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from common import P,REPO,save

review=P/'review'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def face(size): return ImageFont.truetype(font,size)
def sheet(w,h):
    canvas=Image.new('RGB',(w,h),(36,40,44))
    return canvas,ImageDraw.Draw(canvas)
def paste(canvas,pic,x,y,w,h):
    img=pic if isinstance(pic,Image.Image) else Image.open(pic)
    img=img.convert('RGB')
    img.thumbnail((w,h),Image.Resampling.LANCZOS)
    canvas.paste(img,(round(x+(w-img.width)/2),round(y+(h-img.height)/2)))

tiers=['Giant Shark','Piranha Shark','Dragon Shark']
a=review/'shots'
poses=['standing_three-quarter','walking_side','attack_melee_three-quarter','hit_three-quarter']
canvas,d=sheet(1500,1032)
d.text((24,12),'MM7 Sea Monster    /    installed and pilot',font=face(27),fill='white')
for j,label in enumerate(['Hover','Swim','Bite at 0.593 s','Recoil']):
    d.text((14+375*j,57),label,font=face(19),fill='white')
for i,name in enumerate(tiers):
    y=94+309*i
    d.text((15,y),name,font=face(18),fill='#d5dee0')
    for j,key in enumerate(poses):
        pic=Image.open(next(a.glob(f'm394_{chr(97+i)}_{key}_*.png')))
        w,h=pic.size
        # Both views share their camera. Remove only the unused space above and below the water plane.
        pic=pic.crop((0,int(.21*h),w,int(.82*h)))
        paste(canvas,pic,375*j,y+35,372,222)
        d.text((375*j+14,y+250),'Installed',font=face(14),fill='#c7d2d3')
        d.text((375*j+201,y+250),'Pilot',font=face(14),fill='#c7d2d3')
canvas.save(review/'viewer-comparison.jpg',quality=94)
native=Image.open(review/'native-profiles.png')
canvas,d=sheet(1350,726)
for x,t in [(12,'MM7 native profile'),(355,'Fitted shark'),(895,'Gill detail')]:
    d.text((x,13),t,font=face(24),fill='white')
for i,name in enumerate(tiers):
    y=65+i*216
    d.text((15,y),name,font=face(17),fill='#d5dee0')
    profile=native.crop((12,i*140+12,287,i*140+116)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    paste(canvas,profile,3,y+22,309,178)
    for x,w,pattern in [(335,526,'walking_side'),(874,458,'standing_gills')]:
        pic=Image.open(next(a.glob(f'm394_{chr(97+i)}_{pattern}_*.png')))
        width,height=pic.size
        pic=pic.crop((width//2,int(height*.25),width,int(height*.76)))
        paste(canvas,pic,x,y+19,w,190)
canvas.save(review/'native-and-model.jpg',quality=95)
for label,shots in [('shoals-poses',['standing','walking','attack','hit','death','dead']),
                    ('shoals-lods',['lod0','lod1','lod2','lod3'])]:
    canvas,d=sheet(1440,60+277*len(shots))
    d.text((24,10),'The Shoals    /    installed',font=face(26),fill='white')
    d.text((750,10),'Pilot',font=face(26),fill='white')
    for x in (24,750):
        d.text((x,42),'394  Giant Shark    /    395  Piranha Shark    /    396  Dragon Shark',
               font=face(14),fill='#d5dee0')
    for i,shot in enumerate(shots):
        y=60+277*i
        for j,side in enumerate(['before','after']):
            im=Image.open(review/f'game/{side}/poses/{shot}.png')
            w,h=im.size
            im=im.crop((int(w*.04),int(h*.34),int(w*.96),int(h*.85)))
            paste(canvas,im,j*720,y,717,245)
        d.text((16,y+245),shot.upper() if shot.startswith('lod') else shot.capitalize(),font=face(16),fill='#d5dee0')
    canvas.save(review/f'{label}.jpg',quality=94)
motion={}
inputs=[]
for side in ('before','after'):
    folder=review/f'game/{side}/pursuit'
    clip=folder/'swim.mp4'
    inputs.extend(['-i',str(clip)])
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=duration,nb_frames,avg_frame_rate,width,height','-of','json',clip]))['streams'][0]
    assert data['avg_frame_rate']=='30/1' and int(data['nb_frames'])>=30
    log=(folder/'engine.log').read_text()
    coords={}
    for phase in ('START','END'):
        coords[phase]={int(n):np.array([float(x),float(y),float(z)]) for n,x,y,z in
            re.findall(rf'^A18 {phase}\s+(\d+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)',log,re.M)}
        assert set(coords[phase])=={394,395,396}
    travel={n:round(float(np.linalg.norm(coords['END'][n]-coords['START'][n])),2) for n in coords['START']}
    assert min(travel.values())>100
    motion[side]=dict(stream=data,travel_units=travel,feet_z={k:{n:float(v[2]) for n,v in rows.items()} for k,rows in coords.items()})
save(review/'game/motion.json',motion)
filt=("[0:v]scale=864:486,drawtext=text='Installed':fontsize=21:fontcolor=white:x=14:y=12:box=1:boxcolor=black@0.55[a];"
      "[1:v]scale=864:486,drawtext=text='Pilot':fontsize=21:fontcolor=white:x=14:y=12:box=1:boxcolor=black@0.55[b];"
      "[a][b]hstack=inputs=2:shortest=1")
subprocess.run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex_threads','2','-filter_complex',filt,'-threads','3',
                '-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',review/'shoals.mp4'],check=True)
