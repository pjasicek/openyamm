"""gamehue.py: mean colour of belly and his left thigh in the 2 m day pictures: panel 3's first freeze (or panel 2) against now"""
import sys; import numpy as np; from pathlib import Path; from PIL import Image
P=Path(__file__).resolve().parents[1]/'review'
for n,f in (('first freeze',P/'panel3/game/day_01-02m_a.png'),('now',P/'ingame/g_day/01-02m_a.png')):
    a=np.asarray(Image.open(f).convert('RGB')).astype(float); h,w=a.shape[:2]
    for k,(x0,y0,x1,y1) in dict(belly=(.445,.52,.55,.64),thigh=(.55,.82,.62,.97)).items(): q=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)].reshape(-1,3); m=q.mean(0); print(n,k,m.round().tolist(),'light',round(float(np.median(q@[.299,.587,.114]))),'r/b',round(m[0]/m[2],3))
