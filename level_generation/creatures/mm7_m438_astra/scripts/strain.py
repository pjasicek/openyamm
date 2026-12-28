from audit import *
e=np.unique(tri[(np.r_[a['POSITION'][:,1]>1.13,np.zeros(len(parts)-n,bool)] & (limb|select("Torso")))[tri].all(1)][:,[[0,1],[1,2],[0,2]]].reshape(-1,2),axis=0)
def diff(v):return norm(v[e[:,0]]-v[e[:,1]])
base=diff(a['POSITION'])
for name,at in [('Attack',25),('Attack',15),('Hit',9),('Death',21)]:
 ratio=diff(pose(name,at)[0])/base
 print(name,ratio.max())
 for k in ratio.argsort()[-3:]:
    print(round(ratio[k],2),round(base[k]*1000))
    for j in e[k]:
        print(j,np.round(a['POSITION'][j]@C.T*1000),[(bone[m],round(float(w),2)) for m,w in zip(J[j],weights[j]) if w>.0001])
