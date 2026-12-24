from stand import *
import itertools, clash as K
G=list(itertools.product((-.31,-.34,-.37),(-.15,-.18,-.21),(1.30,1.34),(48,53,58),(12,20,28,36),(-15,0,15),((-.10,.5,-.9),(-.45,.5,-.8),(-.8,.4,-.6))))
g=np.array([x[:6] for x in G]); po=unit(np.array([x[6] for x in G])); n=len(G); A=np.repeat(R0s[None],n,0); rt_=np.repeat(r0s[None],n,0)
A=twists(carry(A,rt_,bow(g[:,3],g[:,4],g[:,5]),g[:,:3],po)) if 0 else carry(A,rt_,bow(g[:,3],g[:,4],g[:,5]),g[:,:3],po); b,s_,ro=bend_of(A,'R'); q=r.fk(A,rt_)
sco=np.maximum(np.abs(s_)-20,0)*2.+np.maximum(np.abs(b-8)-18,0)+.3*np.maximum(np.abs(ro)-45,0)+.4*np.abs(g[:,5])+.6*np.abs(g[:,3]-54)+.4*np.abs(g[:,4]-20)+60*np.abs(g[:,0]+.35)
i=np.argsort(sco); k=0
for j in i[:1500]:
    X=r.skin(A[j:j+1],q[j:j+1])[0]; c=K.surf(X,K.ARMR,XV,.08)[0].min()
    if c<.004: continue
    c2=K.surf(X,K.HEADF,XV,.08)[0].min(); c3=K.surf(X,K.TRUNKF,XV,.08)[0].min()
    if min(c2,c3)<.01: continue
    print(G[j],round(sco[j],1),'side',s_[j].round(),'back',b[j].round(),'roll',ro[j].round(),'arm',c.round(3),'head',c2.round(3),'trunk',c3.round(3)); k+=1
    if k>14: break
