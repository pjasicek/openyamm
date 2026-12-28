"""Part names, materials and boxes (mm) of a set; info.py <set> [prefix ...]"""
import sys, numpy as np, sets
w=sys.argv[1]; q=np.load(sets.WD/f'frozen/geo_{w}.npz'); n=np.array(sets.names()); print(sets.MATS); print({k:q[k].shape for k in q.files}); pt=q['part']; F=q['f']; m=sets.mats(q)
for i in np.unique(pt):
    if len(sys.argv)>2 and not str(n[i]).startswith(tuple(sys.argv[2:])): continue
    k=pt==i; X=q['v'][F[k]].reshape(-1,3)*1000; print(f'{n[i]:26} faces {k.sum():5} lin {q["lin"][k].sum():4} mats {[sets.MATS[j] for j in np.unique(m[k])]} box {X.min(0).round().astype(int).tolist()} {X.max(0).round().astype(int).tolist()}')
