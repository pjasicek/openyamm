"""Frames of an ingame --shot run where the arrow leaves: shotsheet.py <run> <out> <first> <last> <x0,y0,x1,y1>"""
import sys
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[1]; r,o,a,b,c=sys.argv[1:6]; L=sorted((P/'review/ingame'/r).glob('*shot_*.png'))[int(a)-1:int(b)]; bx=tuple(map(int,c.split(','))); k=6; w,h=bx[2]-bx[0],bx[3]-bx[1]; im=Image.new('RGB',(k*w,-(-len(L)//k)*h))
for i,f in enumerate(L): im.paste(Image.open(f).convert('RGB').crop(bx),(i%k*w,i//k*h))
im.save(o); print(len(L),im.size)
