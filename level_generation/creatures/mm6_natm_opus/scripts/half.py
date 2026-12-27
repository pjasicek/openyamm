import sys
which_=sys.argv[1:]; sys.argv=['boards.py','none']
from boards import *
from scipy.spatial.transform import Slerp, Rotation as Ro
def figh(c,f):
    a=int(f); t=f-a; R,p=d[c+'|R'],d[c+'|p']; b=min(a+1,len(R)-1)
    q=np.array([Slerp([0,1],Ro.from_matrix(np.stack([R[a,j],R[b,j]])))(t).as_matrix() for j in range(R.shape[1])]); pp=p[a]*(1-t)+p[b]*t
    return np.vstack([r.skin(q[None],pp[None])[0]]+[v@q[ix[n]].T+pp[ix[n]] for n,v in GV])
rows=[]
for w in which_:
    c,fs=w.split(':'); fs=[float(x) for x in fs.split(',')]
    for a,e in ((0,0),(-40,0),(40,0),(180,0)): rows.append(np.concatenate([lab(shot(figh(c,f),a,(0,0,.62),1.15,430,430,el=e),f'{c} {f} az {a}') for f in fs],1))
Image.fromarray(np.concatenate(rows)).save(P/'work/tmp/half.png')
