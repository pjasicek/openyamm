"""Sprite and grey model at equal height, front, three-quarter and side (orthographic, flat label shading) -> review/claude/limbs.jpg, plus widths measured on both along the same lines -> stdout.
The sprite picture is review/lead_native/stand.png (five cells of 432 px)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from posed import *
from bvh import Tree
S=Image.open(P/'review/lead_native/stand.png').convert('RGB');p=Pose(0);t,get=p.clip('Standing');v=get(0);kv=p.knife(0)
F=np.vstack([p.f,p.kf+len(v)]);V=np.vstack([v,kv]);L=np.r_[p.m,np.full(len(p.kf),'Dagger')];tr=Tree(V,F);n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);n/=np.linalg.norm(n,axis=1)[:,None]+1e-12
skin=np.isin(L,'Skull Teeth Ear Nose Lips Mouth Throat Ribs Tendon LWrist RWrist LPalm RPalm LDigit RDigit LNail RNail'.split());top=v[:,2].max()
H=780;tab={};cells=[(0,0,'front'),(1,-45,'three-quarter'),(2,-90,'side')];W=440;out=Image.new('RGB',(W*2*3,H+60),(96,104,112));d=ImageDraw.Draw(out);keep={}
for i,(k,az,name) in enumerate(cells):
    c=S.crop((432*k,0,432*k+432,814));A=np.asarray(c).astype(int);bg=np.array(A[400,2]);m=np.abs(A-bg).sum(2)>40;m[:22]=False;ys=np.flatnonzero(m.sum(1)>2);y0,y1=ys[0],ys[-1];s=H/(y1-y0);c=c.resize((round(c.width*s),round(c.height*s)),0);out.paste(c,(W*2*i,30-round(y0*s)));mm=top/H
    a=np.radians(az);right=np.array([np.cos(a),-np.sin(a),0]);d3=np.array([np.sin(a),np.cos(a),0]);  # sprite cell k looks from his left side
    right=np.array([np.cos(a),np.sin(a),0]);d3=np.array([-np.sin(a),np.cos(a),0])
    X,Y=np.meshgrid(np.arange(W)-W/2+.5,np.arange(H)+.5);o=(X.ravel()*mm)[:,None]*right+(top-Y.ravel()*mm)[:,None]*[0,0,1]-4*d3;h=tr.ray(o,np.tile(d3,(len(o),1)),9.)[1];ok=h>=0
    hh=np.maximum(h,0);sh=.45+.55*np.abs((n[hh]*(np.array([-.4,-.3,.85])@np.stack([right,d3,[0,0,1]]))).sum(1));col=np.where(skin[hh][:,None],[150,175,150],[150,140,128])*sh[:,None];col[L[hh]=='Dagger']=[190,70,60];col[np.char.startswith(L[hh].astype(str),'Hair')]=[205,205,210];col[~ok]=[96,104,112];out.paste(Image.fromarray(col.reshape(H,W,3).astype(np.uint8)),(W*2*i+W,30));d.text((W*2*i+6,6),f'{name}: sprite, model, equal height ({1000*mm:.2f} mm per pixel)',fill=(255,240,150));ms=np.array(Image.fromarray(m[y0:y1+1]).resize((432,H),0));mo=ok.reshape(H,W);tab[name]=[(y,round((np.ptp(np.flatnonzero(ms[y]))+1)*s*mm*1000) if ms[y].any() else 0,round((np.ptp(np.flatnonzero(mo[y]))+1)*mm*1000)) for y in range(4,H-1,31)]
out.save(P/'review/claude/limbs.jpg',quality=90);print(out.size,'height',round(top*1000))
print('row, height mm: silhouette width in mm, sprite / model')
for k,q in tab.items():print(k,' '.join(f'{round((1-y/H)*top*1000)}: {a}/{b}' for y,a,b in q))
