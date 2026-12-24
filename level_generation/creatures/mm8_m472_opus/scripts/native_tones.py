"""Native tones per region and tier from the standing sprites: palette index by palette index, which colours change between the tiers and what they are."""
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]; N=Path('/home/pjasicek/github/OpenYAMM/assets_legacy/sprites_mm8_monsters_20261019/assets_dev/engine/sprites'); PAL=P.parent/'mm8_m472_claude/source/palettes'; L=np.array([.2126,.7152,.0722])
Q={t:np.frombuffer((PAL/f'pal{t}.act').read_bytes()[:768],'u1').reshape(256,3).astype(int) for t in (473,474,475)}; A=Q[475]; use=np.zeros((256,2),int)
def show(n,k):
    for t in Q: c=Q[t][k]; l=c@L; print(f'{n:8s} {t} n {len(k):6d}',*[np.median(c[(l>=np.percentile(l,max(p-6,0)))&(l<=np.percentile(l,min(p+6,100)))],0).round().astype(int).tolist() for p in (5,25,50,75,95)],'luma',round(float(l.mean())/255,3))
acc={}
for v in range(5):
    a=np.array(Image.open(N/f'm472Sa{v}.bmp')); m=a!=0; rr,cc=np.nonzero(m); z=1-(rr-rr.min())/(rr.max()-rr.min()); i=a[m]; g=A[i]; mx,mn=g.max(1),g.min(1); s=(mx-mn)/np.maximum(mx,1); red=(g[:,0]>1.6*np.maximum(g[:,1],g[:,2]))&(g[:,0]>50); l=g@L; use[:,0]+=np.bincount(i,minlength=256)
    for n,k in dict(sign=red&(z<.80),eye=red&(z>.88),robe=(z<.5)&~red&(l<70),plate=(z>.62)&(z<.80)&~red&(s<.18),violet=(z>.86)&~red&(l<150),hair=(z>.90)&~red&(l>150)).items(): acc.setdefault(n,[]).append(i[k])
for n,x in acc.items(): show(n,np.concatenate(x))
d=np.abs(Q[474]-Q[473]).max(1)>12; print('palette entries that differ between A and B:',int((d&(use[:,0]>0)).sum()),'of',int((use[:,0]>0).sum())); d=np.abs(Q[475]-Q[473]).max(1)>12; print('A and C:',int((d&(use[:,0]>0)).sum()))
