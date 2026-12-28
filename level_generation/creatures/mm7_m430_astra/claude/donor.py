"""Donor clips as joint tracks (Blender axes, metres, front -Y, own size): load(key) -> t (30 Hz seconds), dict of (T,3). Exact names are in work/claude/donors/keys.json (not tracked)."""
import sys,json
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'scripts')]
import numpy as np
from fk import G
P=Path(__file__).resolve().parents[1];R=P.parents[2];D=P/'work/claude/donors'
def load(key):
    kind,src,clip=json.loads((D/'keys.json').read_text())[key]
    if kind=='fbx':
        z=np.load(D/'fbx.npz');q={n:z[src][:,i] for i,n in enumerate(z['names'])};t=np.arange(len(z[src]))/30
    else:
        g=G('',R/src);g.n=[dict(x,name=x.get('name') or 'Bip01 Pelvis') if x.get('children') and any(g.n[c].get('name','')=='Bip01 Spine' for c in x['children']) else x for x in g.n];a=next(x for x in g.j['animations'] if x['name']==clip);T=max(g.acc(s['input']).max() for s in a['samplers']);t=np.arange(int(round(T*30))+1)/30;_,w=g.world(clip,np.minimum(t,min(g.acc(s['input']).max() for s in a['samplers'] if len(g.acc(s['input']))>1)));pre='B_' if 'humanoid_set' in src else 'Bip01 ';sep='_' if pre=='B_' else ' ';xyz=lambda k:w[k][:,:3,3][:,[0,2,1]]*[1,-1,1]
        sp=[n for n in g.name if n and n.startswith(pre+'Spine')];q=dict(hip=xyz(pre+'Pelvis'),chest=xyz(sorted(sp)[-1]),neck=xyz(pre+'Neck') if pre+'Neck' in g.name else xyz(pre+'Head'),head=xyz(pre+'Head'))
        for s in 'RL':
            for k,n in (('s','UpperArm'),('e','Forearm'),('w','Hand'),('th','Thigh'),('f','Foot')):q[(s.lower()+k)]=xyz(pre+s+sep+n)
    s=.54/np.median(np.linalg.norm(q['head']-q['hip'],axis=1));o=q['hip'][0]*[1,1,0]
    return t,{k:(v-o)*s for k,v in q.items()}
if __name__=='__main__':
    for k in sys.argv[1:] or json.loads((D/'keys.json').read_text()):
        t,q=load(k);h=q['rw'];v=np.r_[0,np.linalg.norm(np.diff(h,axis=0),axis=1)*30];print('==',k,len(t));print(' '.join(f"{i}:{h[i,1]-q['hip'][i,1]:+.2f}/{h[i,2]-q['hip'][i,2]:+.2f}/{v[i]:.1f}" for i in range(0,len(t),1)));print('  hip y',' '.join(f'{y:+.2f}' for y in q['hip'][::4,1]))
