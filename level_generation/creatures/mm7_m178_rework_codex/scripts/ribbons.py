"""Decode the actual wall-clock recordings at six fixed times for each inspection angle."""
from common import *
from PIL import Image,ImageDraw
import subprocess,io
import os
rev=ROOT/'review';c=Image.new('RGB',(1260,9*143),'#242c33');d=ImageDraw.Draw(c)
for i,(clip,speed,view) in enumerate((a,b,k) for a,b in [('Walk2',.86),('Jog',1.28),('Attack',1)] for k in ('front','side','back')):
    f=rev/'playback'/f'{clip}-{speed}-{view}.webm';dur={'Walk2':1.,'Jog':.68,'Attack':65/30}[clip]/speed
    for j,u in enumerate((.05,.23,.36,.41,.53,.80)):
        cmd=['ffmpeg','-loglevel','error','-threads','2','-i',f,'-ss',str(dur*u),'-frames:v','1','-vf','scale=206:-1','-f','image2pipe','-c:v','png','-threads','1','-']
        b=subprocess.check_output(cmd);im=Image.open(io.BytesIO(b)).convert('RGB');im.thumbnail((206,116));c.paste(im,(210*j,143*i+19))
    d.text((4,143*i+1),f'{clip} · {speed}× · {view} · archived parent left / revision right',fill='white')
c.save(rev/'playback-frames.jpg',quality=91)
