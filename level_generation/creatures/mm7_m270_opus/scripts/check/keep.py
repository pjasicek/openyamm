"""What must stay against work/accepted_gold (before panel 3): per clip the largest place change of all joints but skirt and fingers (mm), then of the mail's points (mm, 95 %)."""
import numpy as np; from pathlib import Path
P=Path(__file__).resolve().parents[2]; A=P/'work/accepted_gold'; a,b=np.load(A/'clips.npz'),np.load(P/'work/clips.npz'); ga,gb=np.load(A/'rig.npz',allow_pickle=True),np.load(P/'work/rig.npz',allow_pickle=True); N=[str(x) for x in ga['names']]
k=[i for i,n in enumerate(N) if not n.startswith('Skirt') and 'Finger' not in n]; h=[i for i,n in enumerate(N) if 'Finger' in n]
def mail(g,c,cl): s=np.nonzero(g['part']==[str(x) for x in g['parts']].index('Skirt'))[0]; M=c[cl+'|R']@g['R'].transpose(0,2,1); T=c[cl+'|p']-np.einsum('njab,jb->nja',M,g['pos']); W=g['w'][s]; return np.einsum('vj,njab,vb->nva',W,M,g['v'][s],optimize=True)+np.einsum('vj,nja->nva',W,T,optimize=True)
for cl in ('Standing','Walking','Jog','Attack','Hit','Fidget','Death','Dead'):
    d=np.linalg.norm(a[cl+'|p']-b[cl+'|p'],axis=2)*1000; x,y=mail(ga,a,cl),mail(gb,b,cl); e=np.linalg.norm(x-y,axis=2)*1000; print(f'{cl:9s} body {d[:,k].max():.1f}  fingers {d[:,h].max():.1f}  mail mean {e.mean():.0f} 95% {np.percentile(e,95):.0f}  lowest mail mm {x[...,2].min()*1000:.0f} -> {y[...,2].min()*1000:.0f}')
