import sys; from PIL import Image, ImageDraw
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m410_opus/'; run,a,b,st,cols=sys.argv[1],*map(int,sys.argv[2:6]); out=sys.argv[6]
c=tuple(map(int,sys.argv[7].split(','))); s=float(sys.argv[8]); size=(int((c[2]-c[0])*s),int((c[3]-c[1])*s)); ks=list(range(a,b,st)); o=Image.new('RGB',(size[0]*cols,size[1]*-(-len(ks)//cols)))
for i,k in enumerate(ks):
    x=Image.open(f'{P}review/ingame/{run}/film_{k:03d}.png').convert('RGB').crop(c).resize(size,3); ImageDraw.Draw(x).text((6,4),str(k),fill='yellow'); o.paste(x,(i%cols*size[0],i//cols*size[1]))
o.save(P+out)
