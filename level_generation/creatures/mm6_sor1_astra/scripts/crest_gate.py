"""Measure both ends of each attachment, independently of the placement solver."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from crest import *
from math import degrees,acos
import csv
out=P/'review/s4'
axes=[]
standing_lifts=[]
cloth=tri[np.isin(d['tags'],['Sleeve','Robe'])]
sub,ix=np.unique(cloth,return_inverse=True)
faces=ix.reshape(-1,3).tolist()
summary={}
with (out/'wings.csv').open('w') as stream:
    writer=csv.writer(stream)
    writer.writerow(['role','half','side','angle','front','back','root','front_mid','back_mid','front_gold','back_gold','arm_lift_deg','crest_lift_deg'])
    for name in json.loads((W/'clips.json').read_text()):
        G=np.load(W/(name+'_bake.npy'))
        data=[]
        other=[n for n,b in enumerate(names) if not b.endswith(' Wing')]
        assert np.array_equal(G[:,other],np.load(P/'work/pre4/work/s2'/(name+'_bake.npy'))[:,other])
        for k,g in enumerate(G):
            m=np.einsum('nk,nkij->nij',jw[sub],g[jj[sub],:3])
            x=np.einsum('nij,nj->ni',m,T[sub])
            tree=mesh(x,faces)
            for i,side in enumerate('LR'):
                row=s['wings'][1-i]
                z=T[row]@g[names.index(side+' Wing'),:3].T
                axis=(z[52]-z[7])@g[chest,:3,:3]
                axis/=np.linalg.norm(axis)
                def anchor(part):
                    j=names.index('Bip01 '+side+' '+part)
                    return (g[j]@d['bind'][j])[:3,3]
                arm=(anchor('Forearm')-anchor('UpperArm'))@g[chest,:3,:3]
                elevations=np.degrees(np.arcsin(np.clip([arm[2]/np.linalg.norm(arm),axis[2]],-1,1)))
                if name=='Standing' and k==0:
                    axes.append(axis)
                    standing_lifts.append(elevations)
                lift=elevations-standing_lifts[i]
                assert lift[1]<=max(0,lift[0])/3+.01,(name,k,side,lift)
                angle=degrees(acos(np.clip(axes[i]@axis,-1,1)))
                assert axis[2]>0 and axis[0]*(1-2*i)>0
                def dist(p):return tree.find_nearest(p)[3]
                r=[angle,dist(z[60]),dist(z[74]),min(map(dist,z[60:75])),dist((z[60]+z[105])/2),
                   dist((z[74]+z[119])/2),dist(z[105]),dist(z[119])]
                writer.writerow([name,k,side,*np.round(r,4),*lift.round(4)])
                data.append(r)
        summary[name]=np.max(data,0).round(3).tolist()
        print(name,summary[name],flush=True)
(out/'wings.json').write_text(json.dumps(summary,indent=2))
for name,(a,f,b,r,cf,cb,*_) in summary.items():
    assert a<35 and max(f,b,cf,cb,*_)<15 and r<4,name
