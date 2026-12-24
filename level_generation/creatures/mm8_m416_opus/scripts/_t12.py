import attach,numpy as np
from scipy.spatial import ConvexHull
v=attach.crossbow()[0]; b=attach.simple('bolt')[0]; v=np.r_[v,b]; h=ConvexHull(v); com=attach.crossbow()[0].mean(0); com=np.array([0,-.045,.12]); seen=[]
for eq,s in zip(h.equations,h.simplices):
    n=eq[:3]; q=com-n*(n@com+eq[3]); a,bb,c=v[s]; T=np.c_[bb-a,c-a]; uv,res,_,_=np.linalg.lstsq(T,q-a,rcond=None)
    if uv.min()>=-.02 and uv.sum()<=1.02: seen.append((n.round(3).tolist(),v[s].round(3).tolist(),round(-(n@com+eq[3]),3)))
for x in seen: print(x)
