"""fsheet.py <out> <cols> <x0,y0,x1,y1> <picture ...>: crops of game pictures in a grid"""
import sys
from PIL import Image
o,k,b=sys.argv[1],int(sys.argv[2]),tuple(map(int,sys.argv[3].split(','))); L=[Image.open(f).convert('RGB').crop(b) for f in sys.argv[4:]]; w,h=L[0].size; im=Image.new('RGB',(k*w,-(-len(L)//k)*h))
for i,x in enumerate(L): im.paste(x,(i%k*w,i//k*h))
im.save(o)
