from PIL import Image
import numpy as np
from scipy import ndimage
C='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
J=[('mm8_m460','review/B_turnaround.png',5,3),('mm7_m222','review/stop_b/turnaround.png',0,0),('mm7_m410','review/stopb/turnaround.png',5,3),('mm8_m432','review/stopb/turnaround.png',5,3)]
def figs(im,rowh):
    a=np.asarray(im.convert('RGB')).astype(int)[:rowh]; bg=a[3,3]; m=np.abs(a-bg).sum(2)>36
    m=ndimage.binary_dilation(m,iterations=4); l,n=ndimage.label(m)
    r=[]
    for i,s in enumerate(ndimage.find_objects(l)):
        h=s[0].stop-s[0].start
        if h>rowh*.5: r.append((s[1].start+4,s[0].start+4,s[1].stop-4,s[0].stop-4))
    return sorted(r)
H=1000
for m,t,c,rows in J:
    s=Image.open(C+m+'_opus/review/lead_native/'+m[4:]+'_stand.png').convert('RGB'); u=Image.open(C+m+'_opus/'+t).convert('RGB')
    a=figs(s,s.height); b=figs(u,u.height//(rows or 2)); print(m,s.size,a,u.size,b)
    ims=[(s,x) for x in a[:3]]+[(u,x) for x in b[:3]]
    out=Image.new('RGB',(4200,H+20),(90,95,105)); x=5
    for im,bx in ims:
        q=im.crop(bx); q=q.resize((int(q.width*H/q.height),H),Image.LANCZOS); out.paste(q,(x,10)); x+=q.width+15
    out.crop((0,0,min(x,4200),H+20)).save('/tmp/claude-1000/s/420632131663/scratchpad/cmp_'+m+'.png')
