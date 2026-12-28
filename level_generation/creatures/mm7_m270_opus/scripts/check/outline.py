"""Lining past the outline of the skirt: pixels where the lining is met and without it there is nothing or something over 7 cm behind, from outside and level (no look in at the hem from below). outline.py <state folder|-> [clip ...]"""
import sys; from pathlib import Path; from multiprocessing import get_context
import numpy as np
A=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,str(Path(__file__).resolve().parents[1])); from quick import Scene
st=None if A[0]=='-' else A[0]; F,B=Scene(st),Scene(st,no='SkirtIn,SkirtEdge'); PN=F.PN; L=np.nonzero(F.g['part']==PN.index('SkirtIn'))[0]; row=np.full(len(F.g['part']),-1); row[L]=np.arange(len(L))%4
for s in (F,B): s.c=dict(s.c); s.g=dict(s.g)
low=(row[F.f].max(1)==3); V=('0/10','45/10','90/10','135/10','180/10','-135/10','-90/10','-45/10')
def one(a):
    cl,f=a; o=[]
    for v in V:
        for s in (F,B): s.shot(cl,f,v,'~B_Pelvis+0,0,.75',2.4,420,2)
        i=F.ids; k=(i>=0)&(i<len(F.f)); m=np.zeros(len(i),bool); m[k]=F.p[i[k]]==PN.index('SkirtIn'); m&=(B.z-F.z>.07); lo=np.zeros(len(i),bool); lo[m]=low[i[m]]; o.append((int((m&~lo).sum()),int(m.sum()),v))
    return cl,f,o
if __name__=='__main__':
    J=[(c,f) for c in A[1:] or ('Standing','Walking','Jog','Attack','Hit','Death') for f in range(0,len(F.c[c+'|R']),6 if c=='Standing' else 1)]
    with get_context('fork').Pool(8) as p: R=p.map(one,J,chunksize=2)
    for c in dict.fromkeys(j[0] for j in J):
        r=[x for x in R if x[0]==c]; print(f'{c:9s} upper sheets {sum(y[0] for x in r for y in x[2])} all {sum(y[1] for x in r for y in x[2])} worst upper',max((y[0],x[1],y[2]) for x in r for y in x[2]),'worst all',max((y[1],x[1],y[2]) for x in r for y in x[2]))
