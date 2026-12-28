"""Search for the left thumb: a fixed turn of its first joint and three curls so that it lies round the wrapped grip, under the brass ring, over the finger tips. Prints rotation vector (degrees, in the joint's own rest frame) and curls. thumbfit.py [tries]"""
import sys; n_=int(sys.argv[1]) if len(sys.argv)>1 else 6
src=open(__file__.replace('thumbfit.py','final.py')).read().split("if __name__")[0]; cut=src.find('\nfor nm') ; exec(compile(src if cut<0 else src[:cut],'final.py','exec'))
from scipy.optimize import minimize, differential_evolution
pts=lambda *n: V[partv(lambda x: x.startswith(n))]-B[IX['Bow']]
names=sorted({str(x) for x in G['parts'] if str(x).startswith('Bow')}); print(names)
toH=lambda q: q@HOLD.T+[-.078,0,0]
g=pts('Bow.Grip'); print('grip along the bow',g[:,2].min().round(3),g[:,2].max().round(3),'half width x',np.abs(g[:,0]).max().round(3),'y',g[:,1].min().round(3),g[:,1].max().round(3))
for n in names:
    q=pts(n)
    if len(q) and q[:,2].min()<.12 and q[:,2].max()>-.12: print(' ',n,'x',q[:,0].min().round(3),q[:,0].max().round(3),'y',q[:,1].min().round(3),q[:,1].max().round(3),'z',q[:,2].min().round(3),q[:,2].max().round(3))
H=(np.eye(3),np.zeros(3)); GC=gripcurls()[4]; print('curls now',GC.astype(int).tolist())
for d in range(5): print('finger',d,'joints in the bow frame',[((c[1]-[-.078,0,0])@HOLD).round(3).tolist() for c in chain('L',d,GC[d],H)])
from scipy.spatial import cKDTree as KD
r=pts('Bow.Ring'); up=r[r[:,2]>0]; print('ring from z',up[:,2].min().round(4))
geq=ConvexHull(g).equations; req=ConvexHull(up).equations; ris=pts('Bow.Riser'); 
TV=[]
for m in range(3): j=FN('L',0,m); vv=V[W[:,j]>.9]; TV.append((vv-B[j])@BR[j]); print('thumb part',m,len(vv),'length',np.ptp(TV[-1],0).round(3).tolist())
others=np.concatenate([(V[W[:,FN('L',d,k)]>.9]-B[FN('L',d,k)])@BR[FN('L',d,k)]@C_[k][0].T+C_[k][1] for d in range(1,5) for C_ in [chain('L',d,GC[d],H)] for k in range(3)]); ob=(others-[-.078,0,0])@HOLD; kd=KD(ob)
j0=FN('L',0,0); LR0=LR[j0].copy()
def place(x):
    LR[j0]=LR0@Ro.from_rotvec(np.radians(x[:3])).as_matrix(); C=chain('L',0,x[3:6],H); LR[j0]=LR0
    return [((q@C[m][0].T+C[m][1])-[-.078,0,0])@HOLD for m,q in enumerate(TV)], [(c[1]-[-.078,0,0])@HOLD for c in C]
def cost(x,full=False):
    q,js=place(x); sd=[(v@geq[:,:3].T+geq[:,3]).max(1) for v in q]; rd=[(v@req[:,:3].T+req[:,3]).max(1).min() for v in q]; od=[kd.query(v)[0].min() for v in q]
    tip=q[2][np.argsort(-np.linalg.norm(q[2]-js[2],axis=1))[:4]].mean(0)
    t=[sd[1].min(),sd[2].min()]; c=sum(abs(a-.0005)*1500 for a in t)+sum(max(0,-a.min())*4000 for a in sd)+sum(max(0,.0015-a)*3000 for a in rd)+sum(max(0,.0008-a)*2500 for a in od[1:])+max(0,q[2][:,2].max()-(up[:,2].min()-.001))*2500
    ang=np.degrees(np.arctan2(tip[1],-tip[0])); c+=max(0,ang+35)*.12+np.linalg.norm(x[:3])*.012+max(0,-tip[0]*-1)*300+(np.abs(np.diff(x[3:6])).sum())*.002
    return (c,dict(grip=np.round([a.min()*1000 for a in sd],1).tolist(),ring=np.round(np.array(rd)*1000,1).tolist(),fingers=np.round(np.array(od)*1000,1).tolist(),tip=tip.round(3).tolist(),joints=[j.round(3).tolist() for j in js])) if full else c
print('now',cost(np.r_[0,0,0,GC[0]],True))
best=None
for s in range(n_):
    o=differential_evolution(cost,[(-75,75)]*3+[(-15,45),(0,75),(0,70)],seed=s,maxiter=250,popsize=14,tol=1e-6,polish=False)
    print(s,round(o.fun,3),o.x.round(1).tolist(),cost(o.x,True)[1],flush=True)
