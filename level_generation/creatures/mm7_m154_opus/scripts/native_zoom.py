"""Enlarged crops of the native sprites: native_zoom.py. Upper bodies and boots -> review/native_zoom_*.png"""
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m154/native'
def row(items,out,s):
    ims=[]
    for n,c in items:
        i=Image.open(N/f'm154{n}.png').convert('RGBA'); b=i.getbbox(); h=b[3]-b[1]; y0,y1=b[1]+int(c[0]*h),b[1]+int(c[1]*h); i=i.crop((b[0],y0,b[2],y1)); q=i.resize((i.width*s,i.height*s),Image.BICUBIC); ims.append(q)
    o=Image.new('RGB',(sum(i.width+10 for i in ims),max(i.height for i in ims)),(100,105,115)); x=0
    for i in ims: o.paste(i,(x,0),i); x+=i.width+10
    o.save(P/'review'/out); print(o.size)
row([('sa0',(0,.52)),('sa1',(0,.52)),('sa2',(0,.52))],'native_zoom_upper.png',6)
row([('sa3',(0,.60)),('sa4',(0,.60)),('fc0',(0,.60))],'native_zoom_upper2.png',6)
row([('sa0',(.48,1)),('sa1',(.48,1)),('sa2',(.48,1)),('sa3',(.48,1)),('sa4',(.48,1))],'native_zoom_legs.png',5)
