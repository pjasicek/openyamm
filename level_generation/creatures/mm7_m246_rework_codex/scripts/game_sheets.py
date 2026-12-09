"""Small inspection sheets linking full-resolution captures and native-time video files."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from io import BytesIO
import subprocess
p=Path(__file__).resolve().parents[1]/'review'
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15)
def tile(sheet,img,x,y,w,h,title):
    img.thumbnail((w,h-24));sheet.paste(img,(x+(w-img.width)//2,y+22))
    ImageDraw.Draw(sheet).text((x+5,y+2),title,font=font,fill='white')
for place in ['in','out']:
    rows=['standing','walking','windup','impact','hit','death','dead'];sheet=Image.new('RGB',(960,len(rows)*216),'#22282d')
    for j,side in enumerate(['before','candidate']):
        for i,pose in enumerate(rows):
            img=Image.open(p/'game'/side/place/(pose+'.png'));w,h=img.size
            img=img.crop((.12*w,.12*h,.88*w,.97*h))
            tile(sheet,img,480*j,i*216,480,216,side+' · '+pose)
    sheet.save(p/('game-'+place+'.jpg'),quality=87)
for action in ['wander','combat','maw']:
    times=[0.6,1.25,1.9,2.4,2.8,3.05,3.4,4.0,5.25,7.0];sheet=Image.new('RGB',(924,len(times)*200),'#22282d')
    for j,side in enumerate(['before','candidate']):
        for i,t in enumerate(times):
            data=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-ss',str(t),'-i',str(p/'game'/side/action/'play.mp4'),'-frames:v','1','-threads','1','-f','image2pipe','-vcodec','png','-'])
            img=Image.open(BytesIO(data));w,h=img.size;img=img.crop((w*.13,h*.05,w*.87,h*.87))
            tile(sheet,img,462*j,200*i,462,200,f'{side} · {t:.2f} s')
    sheet.save(p/('game-'+action+'.jpg'),quality=86)
