import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/scripts/claude')
from posed import *
q,_=fit.frames('Attack',np.array([0,.3,.61]),1.6); f,_=fit.frames('Attack',np.arange(97)/60,1.6); print('same at other times',abs(q[1]-f[18]).max())
from scipy.spatial import cKDTree
d=dict(np.load(sys.argv[1] if len(sys.argv)>1 else P/'work/c/M440.npz',allow_pickle=True)); part=d['parts'].astype(str); V=d['vb']; X=np.sign(V[:,0])
from collections import Counter
for s,side in ((-1,'R'),(1,'L')):
    c=np.where((part=='Cuff')&(X==s))[0]; F=d['f']; st=np.where((part=='Plate stud')&(X==s)&(V[:,1]>700))[0]
    print(side,'cuff',len(c),'stud',len(st),'bones',Counter((J[a],round(float(b),2)) for i in c for a,b in zip(d['j'][i],d['w'][i]) if b>.01).most_common(5))
    o=np.where(np.isin(part,['Arm'+side,'Wrap','Wrap cord'])&(X==s))[0]; o=o[cKDTree(V[c]).query(V[o])[0]<60]
    fc=F[np.isin(F,c).all(1)]
    for role in ('Standing','Walking','Jog','Sprint','Attack','Hit','Fidget','Death'):
        W=[]
        for i in range(0,len(clip(role)[0]),2):
            v=pose(d,role,i); a,b,e=v[fc[:,0]],v[fc[:,1]],v[fc[:,2]]; n=np.cross(b-a,e-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9
            # rays from the axis outward: a point beyond the outer plate face
            ax0=clip(role)[0][i][J.index(f'B_{side}_Forearm')]*1000; ax1=clip(role)[0][i][J.index(f'B_{side}_Hand')]*1000; u=(ax1-ax0)/np.linalg.norm(ax1-ax0)
            pt=v[o]; h=(pt-ax0)@u; r=pt-ax0-h[:,None]*u; R=np.linalg.norm(r,axis=1); dr=r/R[:,None]; org=pt-r
            # moller trumbore all
            e1,e2=b-a,e-a; best=np.full(len(o),np.inf)
            for k in range(len(o)):
                pv=np.cross(dr[k],e2); det=(e1*pv).sum(1); tv=org[k]-a; uu=(tv*pv).sum(1)/det; qv=np.cross(tv,e1); vv=(qv@dr[k])/det; t=(e2*qv).sum(1)/det
                ok=(uu>=0)&(vv>=0)&(uu+vv<=1)&(t>0); 
                if ok.any(): best[k]=t[ok].max()
            m=np.isfinite(best); ex=(R-best)[m]
            if len(ex): j=ex.argmax(); W.append((ex[j],i,part[o[m][j]],V[o[m][j]].round().astype(int).tolist(),(ex>0).sum()))
        W.sort(reverse=True,key=lambda x:x[0]); print('  ',role,[(round(float(a),1),*b) for a,*b in W[:2]])
