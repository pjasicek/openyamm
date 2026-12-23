from mot import *
from see import see
d=np.load(P/'work/clips.npz'); w0=W.copy()
import mot
rows=None
def test(e13,clv=0,lab=''):
    global w4,W4
    w=w0.copy()
    for s,S_ in ((1,'L'),(-1,'R')):
        k=sel('Sleeve.'+S_); row=np.arange(len(k))%13
        arm=[ix[f'B_{S_}_{x}'] for x in('UpperArm','UpperArmTwist','Forearm','ForearmTwist')]
        old=np.array([0,.30,.68,.93]+[1]*9)[row]; e=np.array(e13+[1]*(13-len(e13)))[row]
        a=w0[k].copy(); a[:, [i for i in range(NJ) if i not in arm]]=0; a/=np.maximum(a.sum(1),1e-9)[:,None]; a[row==0]=a[np.where(row==1)[0]] if (row==0).any() else 0
        ref=k[row==0]; b=w0[ref]; bb=np.repeat(b,13,0) if len(b)*13==len(k) else None
        w[k]=a*e[:,None]+bb*(1-e)[:,None]
    mot.W4=np.argsort(-w,1)[:,:4]; q=np.take_along_axis(w,mot.W4,1); mot.w4=q/q.sum(1)[:,None]
    r=[]
    for c,fr in (('Attack',[7,10,12,17,22,24,28,36]),('Running',[0,5,11,16]),('Hit',[12,16]),('Death',[14,20,41])):
        X=skin(d[c+'|R'][fr],d[c+'|p'][fr]); r.append(sum(see(x,F_,part,PARTS,dirs=[(0,10),(-40,20),(40,20),(120,15),(240,15),(180,10)])[0].get('Sleeve.'+S,0) for x in X for S in 'LR'))
    print(lab,e13,r)
k=sel('Sleeve.L'); print(len(k),V[k][:14].round(3).tolist())
for e in ([0,.30,.68,.93],[0,.15,.45,.8,.97],[0,.5,.85,1],[.15,.45,.75,.95],[0,.1,.3,.6,.85,.97],[.3,.5,.75,.95],[.4,.7,.9,1]): test(e)
