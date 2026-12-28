"""turned.py: rule 18, cloth folded over itself. For every part and clip: share of the area whose posed face looks against its own skinned normal (the game draws it dark). Idea: mm7_m430_astra/claude/turned.py."""
import play as L; from play import *
f=F; u=lambda x:x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-9)
n0=u(a['NORMAL']@C.T); v0=v.copy(); part=lab[f][:,0]
for role in roles:
    if role in('Walking','Running'): continue
    r={}
    for i,m in enumerate(matrices(role)[::(10 if role=='Standing' else 1)]):
        L.v=v0; w=scene(m)[:len(v0)]; L.v=v0+n0; h=scene(m)[:len(v0)]-w; L.v=v0
        c=np.cross(w[f[:,1]]-w[f[:,0]],w[f[:,2]]-w[f[:,0]]); A=np.linalg.norm(c,axis=1); t=(h[f].sum(1)*c).sum(1)<0
        for p in set(part): s=part==p; r.setdefault(p,[]).append(100*A[s&t].sum()/A[s].sum())
    print(role,len(r['Robe']),' | '.join(f'{p} {max(x):.1f}% at {int(np.argmax(x))}' for p,x in sorted(r.items(),key=lambda q:-max(q[1])) if max(x)>.5) or 'nothing over 0.5 %',flush=True)
