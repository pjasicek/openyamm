"""marksheet.py <view> x0 y0 w h out: painted face over its render, both with a 20 px grid (picture pixels of 1254), to read feature marks."""
import sys; from PIL import Image, ImageDraw
from geo import P
v,x,y,w,h=sys.argv[1],*map(int,sys.argv[2:6]); k=1500/w; o=Image.new('RGB',(1500,int(2*h*k)+6))
for i,f in enumerate((P/f'references_repaint/face_{v}.png',P/f'work/repaint/face_{v}.png')):
    a=Image.open(f).convert('RGB').resize((1254,1254),Image.LANCZOS).crop((x,y,x+w,y+h)).resize((1500,int(h*k)),Image.LANCZOS); d=ImageDraw.Draw(a)
    for g in range((x+19)//20*20,x+w,20): d.line([((g-x)*k,0),((g-x)*k,h*k)],fill=(255,255,255) if g%100 else (255,0,0),width=1); d.text(((g-x)*k+2,1),str(g),fill=(255,255,0))
    for g in range((y+19)//20*20,y+h,20): d.line([(0,(g-y)*k),(1500,(g-y)*k)],fill=(255,255,255) if g%100 else (255,0,0),width=1); d.text((1,(g-y)*k+1),str(g),fill=(255,255,0))
    o.paste(a,(0,i*(int(h*k)+6)))
o.save(sys.argv[6])
