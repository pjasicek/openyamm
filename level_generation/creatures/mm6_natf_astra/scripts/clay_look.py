"""Clay pictures of export/ in part colours: clay_look.py <out.png> <clip> <frame> az,el,x,y,z,size ... (metres in the picture frame, x,y,z = centre)"""
import sys
from stage import *
from PIL import Image
s=Stage(P/'export/mm6_natf.glb',{'LeafShield':P/'export/mm6_natf_shield_astra.glb','ForearmBlade':P/'export/mm6_natf_blade_astra.glb'}).load(sys.argv[2]); f=int(sys.argv[3]); V,F,c=s.scene(f); I=[]
for q in sys.argv[4:]:
    a,e,x,y,z,k=map(float,q.split(',')); I.append(photo(view(V,F,c,az=a,el=e,at=(x,y,z),size=k,res=800,ss=2)))
n=min(4,len(I)); o=Image.new('RGB',(800*n,800*((len(I)+n-1)//n)))
for k,i in enumerate(I): o.paste(i if isinstance(i,Image.Image) else Image.fromarray(i),(k%n*800,k//n*800))
o.save(sys.argv[1])
