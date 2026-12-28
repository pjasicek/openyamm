"""Feathers beside those of mm6_natm, same light and camera: feather_tone.py [folder]: median colour of the picture and of the base colour alone; also our fur, gold, bone. Picks the pixels by part (ours) and by a box on the cape (his)."""
import sys
from other import *
W=next((a for a in sys.argv[1:]),'ready'); M6=SRC/'mm6/models'; n=Other(M6/'mm6_natm.glb',{}).load('Standing'); f=natf(W).load('Standing')
def med(m,cam,box,flat):
    a=np.asarray(m.render(0,*cam,620,1,2,2,1,flat=flat)).astype(int); x0,y0,x1,y1=[int(620*q) for q in box]; q=a[y0:y1,x0:x1].reshape(-1,3); q=q[np.abs(q-[51,56,64]).max(1)>10]; return np.median(q,0).astype(int).tolist(),np.percentile(q@LW,[5,95]).round().astype(int).tolist()
hs=n.s.point('B_R_UpperArm',0); sh=f.s.point('B_R_UpperArm',0); fa=f.s.point('B_R_Forearm',0)
C_={'his cape, back':(n,(180,0,(0,.1,hs[2]-.12),.40),(.25,.25,.75,.75)),'our shoulder, side':(f,(-80,5,tuple(sh+[0,0,-.03]),.22),(.25,.25,.75,.75)),'our shoulder, back':(f,(-150,5,tuple(sh+[0,0,-.05]),.22),(.3,.3,.7,.7)),'our forearm':(f,(150,5,tuple(fa+[-.02,0,-.10]),.20),(.35,.3,.65,.7)),'our pelt, back':(f,(180,0,(0,.1,.90),.24),(.25,.3,.75,.7)),'our pelt, front':(f,(0,0,(0,-.12,.86),.12),(.3,.3,.7,.7))}
for k,(m,cam,b) in C_.items(): print(f'{k:22s} lit {med(m,cam,b,False)} base colour {med(m,cam,b,True)}')
im=[m.render(0,*cam,420,1,2,2,1) for m,cam,b in C_.values()]; o=Image.new('RGB',(420*6,420)); [o.paste(i,(420*k,0)) for k,i in enumerate(im)]; o.save(P/'work/tmp/tone.png')
