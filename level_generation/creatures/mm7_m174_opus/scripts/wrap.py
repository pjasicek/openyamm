"""Folds the one-column strips of film.py into a grid: wrap.py <png> <cell size> <columns>"""
import sys; from PIL import Image
p,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); i=Image.open(p); n=i.height//w; o=Image.new('RGB',(w*c,w*((n+c-1)//c)))
for k in range(n): o.paste(i.crop((0,k*w,w,(k+1)*w)),(k%c*w,k//c*w))
o.save(p)
