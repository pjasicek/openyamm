"""Head shots beside the head masters at the same scale, eye lines level. face_cmp.py <shot png: front,tqr,right, size .30> <out>; needs PIL."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]; a=Image.open(sys.argv[1]).convert('RGB'); S=a.height; o=Image.new('RGB',(S*3,S*2)); d=ImageDraw.Draw(o)
for i,(n,c,mm) in enumerate((('00_front.png',(656,548),.288),('01_three_quarter.png',(700,482),.262),('02_profile.png',(1098-105/.29,500),.29))):
    im=Image.open(P/'references_head'/n).convert('RGB'); h=150/mm; im=im.crop((round(c[0]-h),round(c[1]-h),round(c[0]+h),round(c[1]+h))).resize((S,S),Image.LANCZOS)
    o.paste(a.crop((i*S,0,i*S+S,S)),(i*S,0)); o.paste(im,(i*S,S))
    for mmz in (0,41,60,103):
        y=S/2+mmz/300*S
        for q in (0,S): d.line((i*S,y+q,i*S+S,y+q),fill=(255,80,80),width=1)
o.save(sys.argv[2]); print(sys.argv[2],o.size)
