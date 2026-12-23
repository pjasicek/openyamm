"""Zooms of the native head, collar and hands."""
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m170/native'
def z(n,box,k):
    im=Image.open(N/f'{n}.png').convert('RGBA'); bg=Image.new('RGBA',im.size,(110,114,120,255)); bg.alpha_composite(im); return bg.convert('RGB').crop(box).resize(((box[2]-box[0])*k,(box[3]-box[1])*k),Image.NEAREST)
c=[('m170sa0',(75,45,180,130)),('m170sa1',(75,45,180,130)),('m170sa2',(75,45,180,130)),('m170sa3',(75,45,180,130)),('m170sa4',(75,45,180,130)),('m170na0',(75,45,180,130)),('m170da0',(75,110,180,195)),('m170db0',(65,150,170,235)),('m170fc0',(75,45,180,130)),('m170sa0',(75,130,180,215)),('m170ne0',(75,45,180,130)),('m170ab1',(75,45,180,130))]
o=Image.new('RGB',(4*105*6,3*85*6))
for i,(n,b) in enumerate(c): o.paste(z(n,b,6),((i%4)*630,(i//4)*510))
o.save(P/'review/inputs/native_zoom.png')
