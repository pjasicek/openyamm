"""Contact sheets of the native sprites, enlarged: native_sheet.py. Writes review/native_*.png."""
from PIL import Image
from pathlib import Path
P=Path(__file__).resolve().parents[1]; N=P.parent/'mm7_m154/native'
def sheet(ns,out,s,cols,crop=None):
    ims=[Image.open(N/f'm154{n}.png').convert('RGBA') for n in ns]
    if crop: ims=[i.crop(crop) for i in ims]
    else:
        bs=[i.getbbox() for i in ims]; b=(min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs)); ims=[i.crop(b) for i in ims]
    w,h=ims[0].size; rows=-(-len(ims)//cols); o=Image.new('RGB',(w*s*cols,h*s*rows),(90,95,105))
    for k,i in enumerate(ims):
        q=i.resize((w*s,h*s),Image.LANCZOS); o.paste(q,(k%cols*w*s,k//cols*h*s),q)
    o.save(P/'review'/out); print(out,o.size)
sheet(['sa0','sa1','sa2','sa3','sa4'] if (N/'m154sa4.png').exists() else ['sa0','sa1','sa2','sa3'],'native_stand.png',4,5)
sheet([a+'0' for a in ('aa','ab','ac','ad','ae','af')],'native_attack0.png',3,6)
sheet([a+'2' for a in ('aa','ab','ac','ad','ae','af')],'native_attack2.png',3,6)
sheet(['na0','nb0','da0','db0','dc0','dd0','xa0'],'native_death.png',3,4)
sheet([w+v for v in '02' for w in ('wa','wb','wc','wd','we','wf','wg','wh')],'native_walk.png',2,8)
sheet(['fa0','fb0','fc0','fd0','fe0'],'native_fidget.png',3,5)
