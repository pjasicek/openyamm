"""runtime_shadow_same.py <before dir> <name>...: read only. The installed runtime copy against its backup: every mesh must draw the same triangles (corner values bit for bit; for shadow meshes position, joints, weights)."""
import sys; from pathlib import Path; import numpy as np
R=Path(__file__).resolve().parents[3]; sys.path.insert(0,str(R/'tools'))
from build_actor_lods import read_glb, accessor_bytes
IDX={5121:'u1',5123:'<u2',5125:'<u4'}; bad=0
for n in sys.argv[2:]:
    p,q=Path(sys.argv[1])/f'{n}.glb',R/f'assets_dev/worlds/{n.split("_")[0]}/models/{n}.glb'; (d,B),(e,E)=read_glb(p),read_glb(q)
    ids={i for m in d['meshes'] for i in (m.get('extras') or {}).get('openyamm_shadow_lods',[])}; out=[]
    for i,(x,y) in enumerate(zip(d['meshes'],e['meshes'])):
        for s,t in zip(x['primitives'],y['primitives']):
            K=[k for k in s['attributes'] if i not in ids or k=='POSITION' or k[:6] in('JOINTS','WEIGHT')]; f=lambda D,b,P:np.concatenate([np.frombuffer(accessor_bytes(D,b,P['attributes'][k]),'u1').reshape(D['accessors'][P['attributes'][k]]['count'],-1) for k in K],1)[np.frombuffer(accessor_bytes(D,b,P['indices']),IDX[D['accessors'][P['indices']]['componentType']]).astype(int)]
            a,b=f(d,B,s),f(e,E,t)
            if a.shape!=b.shape: out.append((x['name'],a.shape,b.shape)); continue
            if (a!=b).any():
                g=lambda z:np.sort(np.ascontiguousarray(z.reshape(len(z)//3,-1)).view(f'V{z.shape[1]*3}').ravel()); out+= [] if (g(a)==g(b)).all() else [(x['name'],'differs')]
    ok=not out and len(d['meshes'])==len(e['meshes']); bad+=not ok; print(n,'same triangles' if ok else out[:4],f'{p.stat().st_size/1e6:.2f} -> {q.stat().st_size/1e6:.2f} MB',flush=True)
sys.exit(bad>0)
