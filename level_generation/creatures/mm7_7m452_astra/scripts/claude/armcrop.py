from PIL import Image, ImageDraw
import sys
P=sys.argv[1]; im=Image.open(P+'/work/tmp/grid.png'); S=700; w=im.size[0]//4; o=[]; z0,z1=(float(sys.argv[2]),float(sys.argv[3])) if len(sys.argv)>3 else (.96,1.42)
for p,(x0,x1) in ((0,(12,38)),(1,(12,38)),(2,(-16,26)),(3,(-12,30))):
    c=im.crop((p*w+int((x0/100+.75)*S), int((1.85-z1)*S), p*w+int((x1/100+.75)*S), int((1.85-z0)*S))); c=c.resize((c.size[0]*2,c.size[1]*2),0); d=ImageDraw.Draw(c)
    for i in range(int(x0),int(x1)+1,2): d.line([((i-x0)*14,0),((i-x0)*14,5 if i%10 else 14)],fill=(255,255,255))
    for q in range(int(z0*100),int(z1*100)+1,2): d.line([(0,(z1*100-q)*14),(6 if q%10 else 16,(z1*100-q)*14)],fill=(255,255,255))
    o.append(c)
W=sum(c.size[0] for c in o)+30; z=Image.new('RGB',(W,o[0].size[1])); x=0
for c in o: z.paste(c,(x,0)); x+=c.size[0]+10
z.save(P+'/work/tmp/arms.png'); print(z.size)
