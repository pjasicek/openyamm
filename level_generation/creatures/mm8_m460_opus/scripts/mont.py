import sys
from PIL import Image
a=Image.open(sys.argv[1]); r=int(sys.argv[2]); n=a.height//r; k=int(sys.argv[3]); o=Image.new('RGB',(r*k,r*((n+k-1)//k)))
for i in range(n): o.paste(a.crop((0,i*r,r,(i+1)*r)),(i%k*r,i//k*r))
o.save(sys.argv[1])
