from grip import *
h=hand('R'); X=pose(h,np.zeros((5,2))); fw=h['fw'][h['k']]; k=fw.sum(1)<.25
# palm height map: z (out of palm) by x (toward wrist) and y (index +)
for y in np.arange(.045,-.05,-.012):
    print(round(y,3),[ (lambda q: int(round(1e3*q.max())) if len(q) else None)(X[(np.abs(X[:,0]-x)<.008)&(np.abs(X[:,1]-y)<.008),2]) for x in np.arange(-.105,.01,.012)])
print(X[k].min(0),X[k].max(0))
M,p=np.array(J['R']['R']),np.array(J['R']['p']); d=XT.signed((X[k]-p)@M); i=np.argsort(d)[:8]; print(X[k][i].round(3), d[i].round(4))
for f in range(5): q=X[h['fw'][h['k']][:,f]>.6]; print(f,q.min(0).round(3),q.max(0).round(3))
