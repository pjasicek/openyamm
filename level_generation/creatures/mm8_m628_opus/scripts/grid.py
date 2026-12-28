"""grid.py <row picture of tv.sh> <cell px> <cols> <out> [from to]: the one-row film as a grid"""
import sys; from PIL import Image; Image.MAX_IMAGE_PIXELS=None
a=Image.open(sys.argv[1]).convert('RGB'); n=round(a.width/a.height); w=a.width/n; px=int(sys.argv[2]); k=int(sys.argv[3]); r=range(n) if len(sys.argv)<7 else range(int(sys.argv[5]),int(sys.argv[6])); im=Image.new('RGB',(k*px,-(-len(r)//k)*px))
for i,j in enumerate(r): im.paste(a.crop((round(j*w),0,round((j+1)*w),a.height)).resize((px,px)),(i%k*px,i//k*px))
im.save(sys.argv[4]); print(n,'cells',a.size)
