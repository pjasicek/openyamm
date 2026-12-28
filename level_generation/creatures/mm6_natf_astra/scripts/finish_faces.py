"""Last choice of triangles by what is seen: finish_faces.py [budget]. Reads the trial mesh (work/tmp/rig_trial.npz: today's faces, the removed ones and the root undersides of feathers and locks) and its pixels over all frames
(work/tmp/px_trial.npy), takes off what never shows, adds what shows, and writes work/frozen/edit.npz: what export.py leaves out and adds. Layout, paint and bake stay as they are; an added triangle takes the picture of the nearest triangle of its own part."""
import sys
from geo import *
TOP=int(sys.argv[1]) if len(sys.argv)>1 else 12000
g=np.load(P/'work/tmp/rig_trial.npz',allow_pickle=True); kind=np.load(P/'work/tmp/trial_kind.npz')['kind']; px=np.load(P/'work/tmp/px_trial.npy').astype(np.int64); f,v=g['f'],g['v']; part=g['parts'].astype(str)[g['part'][f[:,0]]]; old=kind==0; n0=int(old.sum())
area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)/2; px[area<1e-9]=-1
guard=old&np.isin(part,['Skin','Hair','Plate','Rim','Lining','HipFur.Under','Loin','Panel.L'])&(px>0)          # cover and skin: only what never shows at all may go
order=np.argsort(-(px+guard*10**8),kind='stable'); order=order[px[order]>0][:TOP]; use=np.zeros(len(f),bool); use[order]=True
print('faces',n0,'->',int(use.sum()),'taken off',int((old&~use).sum()),'of them seen',int((old&~use&(px>0)).sum()),'most pixels',int(px[old&~use].max()),'added',int((use&~old).sum()),'seen but left out',int((~old&~use&(px>0)).sum()),'most pixels',int(px[~old&~use].max()))
geo={k:dict(np.load(P/f'work/frozen/geo_{k}.npz')) for k in ('Body','Head')}; out={}; C_=[]
for k,q in geo.items(): out[k+'|keep']=use[q['fid']]; C_+=[(k,i) for i in range(len(q['f']))]
cen=np.concatenate([q['v'][q['f']].mean(1) for q in geo.values()]); gl=np.concatenate([q['lab'].astype(str) for q in geo.values()]); gp=np.where(gl=='LoinInside','Loin',np.where(gl=='Head','Skin',gl)); add={k:([],[],[],[]) for k in geo}
for i in np.flatnonzero(use&~old):
    c=v[f[i]].mean(0); m=np.flatnonzero(gp==part[i]); j=C_[m[np.argmin(((cen[m]-c)**2).sum(1))]]; q=geo[j[0]]; t=q['f'][j[1]]; best=min(((a,b,d) for a in range(3) for b in range(3) for d in range(3) if len({a,b,d})==3),key=lambda o:sum(((v[f[i][x]]-v[t[o[x]]])**2).sum() for x in range(3)))
    n=un(np.cross(v[f[i][1]]-v[f[i][0]],v[f[i][2]]-v[f[i][0]])); cn=np.tile(n,(3,1))
    if kind[i]==1:
        for x in range(3):
            w=np.argwhere(q['f'][gp[:len(q['f'])]==part[i]]==f[i][x]) if j[0]=='Body' else []
            if len(w): z=q['n'][gp[:len(q['f'])]==part[i]][w[:,0],w[:,1]]; z=un(z[z@n>.2].sum(0)+n*.3) if (z@n>.2).any() else n; cn[x]=z
    [a.append(b) for a,b in zip(add[j[0]],(f[i],q['uv'][j[1]][list(best)],cn,q['lab'][j[1]]))]
for k in geo:
    a=add[k]
    if a[0]: out.update({k+'|f':np.array(a[0]),k+'|uv':np.array(a[1]),k+'|n':np.array(a[2]),k+'|lab':np.array(a[3])})
if (P/'work/frozen/edit.npz').exists(): out.update({k:x for k,x in np.load(P/'work/frozen/edit.npz').items() if k.startswith('Gear')})
np.savez(P/'work/frozen/edit.npz',**out); print({k:len(a[0]) for k,a in add.items()},{n:int((part[use&~old]==n).sum()) for n in np.unique(part[use&~old])})
