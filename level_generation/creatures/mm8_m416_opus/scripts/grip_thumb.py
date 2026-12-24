"""Thumb of the right fist across the middle joints of the first two fingers: five tries as pictures (work/tmp/thumb.png) and angles (work/tmp/thumb.json); the third went into scripts/grip.json (curl[0], thumb). grip_thumb.py"""
import sys, json; sys.argv=['x']
import grip_fist as g
from grip_fist import *
R=json.loads((P/'scripts/grip.json').read_text())['R']; M=np.array(R['R']); at=np.array(R['p'])+M@OFF; a0=np.array(R['curl']); th0=R['thumb']; fw=h['fw'][k]; ip=W[:,ix['B_R_Finger12']]>.3; tip=W[:,ix['B_R_Finger12']]>.6; th=fw[:,0]>.5
b3=W[:,ix['B_R_Finger32']]>.5; b2=W[:,ix['B_R_Finger22']]>.5
def run(cfg):
    lo1,lo2,share,lim=cfg; ang=a0.copy(); X=pose(h,ang); T=Tree(X,fc[(fw[fc][:,:,1:].sum(2)>.5).all(1)]); nz=lambda Z: Z[np.argsort(-Z[:,2])[:8]].mean(0); goal=(1-share)*nz(X[b2])+share*nz(X[b3])+[0,0,.005]
    def score(t):
        ang[0]=t[3:]; Y=pose(h,ang,t[:3]); s=T.signed(Y[th],.06); s=np.where(np.abs(s)>.059,.06,s); D=wood(np.vstack([Y,Y[fc].mean(1)])[TH],at,M).min(); tp=Y[tip]; ax=un(tp.mean(0)-Y[ip].mean(0)); e_=tp[np.argsort((tp-Y[ip].mean(0))@ax)[-6:]].mean(0)
        return 40e3*max(0,-D)+40e3*max(0,-.0006-s.min())+1e3*(1.2*np.sort(np.abs(T.signed(tp,.06)))[:20].mean()+.7*np.linalg.norm(e_-goal))+12*abs(ax[2])+.03*np.abs(t[:3]).sum(),t,float(D),float(s.min())
    C=sorted((score(t) for t in itertools.product(range(-60,61,15),range(-60,61,15),range(-60,61,15),range(lo1,61,15),range(lo2,71,15))),key=lambda x:x[0]); res=[]
    for best in C[:5]:
        for st in (8,4,2):
            go=True
            while go:
                go=False
                for i in range(5):
                    for q in (-st,st):
                        t=list(best[1]); t[i]+=q
                        if max(map(abs,t[:3]))>lim or not(lo1<=t[3]<=65 and lo2<=t[4]<=75): continue
                        n_=score(tuple(t))
                        if n_[0]<best[0]-1e-6: best,go=n_,True
        res.append(best)
    return min(res,key=lambda x:x[0])
if __name__=='__main__':
    cells=[]
    with Pool(5) as Q: O=Q.map(run,[(0,10,.6,60),(0,25,.5,60),(0,10,1.,60),(10,10,.3,60),(-20,30,.7,60)],1)
    for b in O:
        print([round(float(x),4) for x in (b[0],b[2],b[3])],b[1]); ang=a0.copy(); ang[0]=b[1][3:]; v=(pose(h,ang,b[1][:3])-np.array(R['p']))@M; A=np.r_[np.repeat([[.80,.60,.50]],len(fc),0),np.repeat([[.30,.30,.34]],len(cf),0)]; V_,F_=np.vstack([v,cv]),np.vstack([fc,cf+len(v)])
        for az,el in ((180,0),(-90,0),(-140,20),(-60,20),(-90,60)): cells.append(view(V_,F_,A,az,el,np.array([0,.05,0]),.16,440,wh=1))
    sheet(cells,5,P/'work/tmp/thumb.png'); json.dump([[float(x) for x in b[1]] for b in O],open(P/'work/tmp/thumb.json','w'))
