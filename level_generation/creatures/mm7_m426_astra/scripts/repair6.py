"""Restore the local fans of any incompatible independent changes on the two cloak layers."""
from select6 import *
def repair(l):
    lib=dict(np.load(work/f'library{l}.npz'))
    reg=lib['regions']
    changes=json.loads((work/f'changes{l}.json').read_text())
    changes.sort(key=lambda c:int(reg[c[0][0]]!='wand'))
    use,live=(np.load(work/f'choice{l}.npz')[k] for k in ('use','live'))
    order=np.concatenate([np.flatnonzero((reg==k)&(live>0)) for k in [*budgets,'wand']])
    created={j:i for i,(_,a) in enumerate(changes) for j in a}
    collisions=json.loads((r4/f'contacts{l}.json').read_text())
    pairs=set(tuple(q[1:]) for z in collisions.values() for q in z['pairs'])
    veto={max(created.get(order[e],-1) for e in p) for p in pairs}
    # Keep the nape edge clear of the collar in the two release poses.
    if l==2:
        for i,(before,after) in enumerate(changes):
            if use[i] and 2025 in set(lib['faces'][before].ravel())-set(lib['faces'][after].ravel()):
                veto.add(i)
    if not veto:return
    assert -1 not in veto
    print(l,len(pairs),len(veto))
    use[list(veto)]=0
    live[:]=1
    live[list(created)]=0
    for i,(before,after) in enumerate(changes):
        if not live[before].all():use[i]=0
        if use[i]:
            live[before]=0
            live[after]=1
    np.savez(work/f'choice{l}.npz',use=use,live=live)
    save(l,lib,live)
if __name__=='__main__':repair(int(sys.argv[1]))
