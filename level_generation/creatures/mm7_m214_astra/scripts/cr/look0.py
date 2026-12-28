"""Grey pictures of any rig.npz: look0.py <rig.npz> <out.png> <view set>. Views: body, torso, arm, leg, foot, hand, head."""
import sys, numpy as np, fast
from pathlib import Path
P=Path(__file__).resolve().parents[2]
TONE={'Eye':.8,'White':.8,'Pupil':.02,'Iris':.16,'Lash':.05,'Lip':.34,'Hair':.62,'Brow':.17,'Edge':.86,'Collar':.86,'Vest':.24,'Trousers':.20,'Flap':.26,'Pocket':.23,'Guard':.16,'Wrap':.13,'Tooth':.8,'Pin':.7,'Tab':.15,'Pouch':.16,'Cord':.1,'Feather':.5,'Fletch':.4,'String':.7}
def load(f):
    g=np.load(f,allow_pickle=True); m=np.array([TONE.get(str(x),.42) for x in g['mats']])[g['mat']]; return g,g['v'],g['f'],np.repeat(m[:,None],3,1)
SETS={'body':[((a,0),(0,0,.86),1.85) for a in (0,-45,-90,180,90)],'torso':[((a,0),(0,0,1.25),.62) for a in (0,-45,-90,180,90)],'head':[((a,0),(0,0,1.60),.36) for a in (0,-45,-90,180,90)],
 'arm':[((a,0),(-.27,0,1.17),.62) for a in (0,-45,-90,180,90)],'leg':[((a,0),(-.16,0,.30),.66) for a in (0,-45,-90,180,90)],'hand':[((a,0),(-.40,-.01,.89),.24) for a in (0,-45,-90,180,90)]}
if __name__=='__main__':
    g,v,f,c=load(sys.argv[1]); hide=[str(x) for x in (sys.argv[4].split(',') if len(sys.argv)>4 else [])]
    k=~np.isin(g['parts'][g['part']][f[:,0]],hide+['Arrow.live']); rows=[]
    for s in sys.argv[3].split(','): rows.append([fast.draw(v,f[k],c[k],a,e,at,h,620 if s!='body' else 900,2)[:, (0 if s!='body' else 200):(None if s!='body' else 700)] for (a,e),at,h in SETS[s]])
    for r,s in zip(rows,sys.argv[3].split(',')): fast.save([r],sys.argv[2].replace('.png',f'_{s}.png'))
