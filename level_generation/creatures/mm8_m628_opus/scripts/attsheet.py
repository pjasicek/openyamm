"""Textured attack frames -> review/stopB/attack_final.png (8 across, front quarter over right side) and .mp4 at 30 fps, twice normal and twice at a third"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]; T=P/'work/tmp'; O=P/'review/stopB'; F=[]
for k in range(6):
    im=Image.open(T/f'af_{k}.png').convert('RGB'); h=im.height; n=im.width//h//2
    for i in range(n): a=Image.new('RGB',(h,2*h)); a.paste(im.crop((2*i*h,0,2*i*h+h,h)),(0,0)); a.paste(im.crop((2*i*h+h,0,2*i*h+2*h,h)),(0,h)); F.append(a)
assert len(F)==41,len(F); w,h=F[0].size; s=Image.new('RGB',(9*w,5*h),'white')
for i,a in enumerate(F): b=a.copy(); ImageDraw.Draw(b).text((8,6),str(i),fill='yellow'); s.paste(b,(i%9*w,i//9*h))
s.save(O/'attack_final.png'); q=[a for a in F for _ in (0,)]*2+[a for a in F for _ in range(3)]*2; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{2*w}x{w}','-r','30','-i','-','-pix_fmt','yuv420p','-crf','18',str(O/'attack_final.mp4')],stdin=subprocess.PIPE)
for a in q: b=Image.new('RGB',(2*w,w)); b.paste(a.crop((0,0,w,w)),(0,0)); b.paste(a.crop((0,w,w,2*w)),(w,0)); p.stdin.write(b.tobytes())
p.stdin.close(); print('film',p.wait(),s.size)
