import sys; from PIL import Image
o,w,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; L=[x.resize((w,round(x.height*w/x.width))) for x in L]; h=max(x.height for x in L); im=Image.new('RGB',(k*w,-(-len(L)//k)*h))
for i,x in enumerate(L): im.paste(x,(i%k*w,i//k*h))
im.save(o); print(L[0].size)
