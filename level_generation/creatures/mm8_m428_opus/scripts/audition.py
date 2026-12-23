"""Stick figures of donor clips, front and side: audition.py <out.png> RIG:clip ... (right hand red, left hand blue)."""
import sys, numpy as np
from pathlib import Path
from PIL import Image, ImageDraw
P=Path(__file__).resolve().parents[1]; W,H,K=150,190,82; N=14; specs=sys.argv[2:]; o=Image.new('RGB',(N*W+120,len(specs)*2*H),(30,33,38)); D=ImageDraw.Draw(o)
for r,s in enumerate(specs):
    rig,clip=s.split(':'); d=np.load(P/f'work/donor_{rig}.npz'); nm=[str(x) for x in d['names']]; par=d['parent']; p=d[clip+'|p']; t=d[clip+'|t']; key=lambda k:[i for i,x in enumerate(nm) if x.endswith(k)]
    body=[i for i,x in enumerate(nm) if any(x.endswith(k) for k in ('Spine','Spine1','Spine2','Spine3','Neck','Head','Clavicle','UpperArm','Forearm','Hand','Thigh','Calf','Foot','Toe0','Pelvis'))]
    c0=p[0,key('Head')[0]]; lo=p[0,:, 2].min()
    for v in (0,1):
        y0=(2*r+v)*H; D.text((4,y0+5),f'{s}\n{t[-1]:.2f}s '+('front' if v==0 else 'her left side'),fill=(220,220,220))
        for n,f in enumerate(np.linspace(0,len(p)-1,N).round().astype(int)):
            q=lambda i:(120+n*W+W/2+((p[f,i,0]-c0[0]) if v==0 else (p[f,i,1]-c0[1]))*K, y0+H-12-(p[f,i,2]-lo)*K*1.0)
            D.line([(120+n*W,y0+H-12),(120+n*W+W,y0+H-12)],fill=(80,80,80)); D.text((122+n*W,y0+2),str(f),fill=(120,120,120))
            for i in body:
                a=par[i]
                while a>=0 and a not in body: a=par[a]
                if a<0: continue
                if nm[i].endswith('Calf') and not any(x.endswith('Thigh') for x in nm): a=key('Pelvis')[0]
                R=' R ' in nm[i]; L=' L ' in nm[i]; D.line([q(a),q(i)],fill=(235,90,70) if R else (90,150,240) if L else (220,220,200),width=3)
            for k,c in (('R Hand',(255,60,40)),('L Hand',(60,120,255)),('Head',(255,240,200))):
                x,y=q(key(k)[0]); e=8 if k=='Head' else 4; D.ellipse([x-e,y-e-(10 if k=='Head' else 0),x+e,y+e-(6 if k=='Head' else 0)],fill=c)
o.save(sys.argv[1])
