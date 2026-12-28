import sys; from pathlib import Path; from PIL import Image
o,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); box=[float(x) for x in sys.argv[4].split(',')]; I=[]
for f in sys.argv[5:]:
    i=Image.open(f).convert('RGB'); W,H=i.size; i=i.crop((int(W*box[0]),int(H*box[1]),int(W*box[2]),int(H*box[3]))); I.append(i.resize((w,int(w*i.height/i.width)),1))
h=I[0].height; n=(len(I)+cols-1)//cols; S=Image.new('RGB',(cols*w,n*h)); [S.paste(i,(k%cols*w,k//cols*h)) for k,i in enumerate(I)]; S.save(o)
