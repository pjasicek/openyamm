"""Joints whose first frame is not the stand's: position mm and turn deg, per clip"""
import numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]; N=[str(x) for x in np.load(P/'work/final.npz')['names']]; S=np.load(P/'work/fin_Standing.npz')
for c in ('Attack','Hit','Death','Fidget'):
    d=np.load(P/f'work/fin_{c}.npz')
    for k,lab in ((0,'first'),(-1,'last')):
        if c=='Death' and k: continue
        dp=np.linalg.norm(d['p'][k]-S['p'][0],axis=1)*1000; a=np.degrees(np.arccos(np.clip((np.einsum('jab,jab->j',d['R'][k],S['R'][0])-1)/2,-1,1))); o=np.argsort(-(a+dp))[:14]; print(c,lab,[(N[i],round(float(dp[i]),1),round(float(a[i]),1)) for i in o if a[i]>1.5 or dp[i]>2])
