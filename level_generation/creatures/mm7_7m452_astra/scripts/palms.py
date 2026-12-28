from actor import *
from test_hand import interior_cross
out=open(O/'checks/hands.txt','w')
for s in 'LR':
    f=F[tags=='Palm'+s]
    e=np.vstack([f[:,[i,(i+1)%3]] for i in range(3)])
    assert len(np.unique(e,axis=0))==len(e) and set(map(tuple,e))==set(map(tuple,e[:,::-1]))
    assert len(np.unique(f))-len(e)//2+len(f)==2
    print(s,len(np.unique(f)),len(e)//2,len(f),'V E F',file=out)
    for c in body.clips:
        t,W=g.world(c)
        hits=[]
        for i in range(len(t)):
            M=W['B_'+s+'_Hand'][i]
            q=(vertices(W,i)@C-M[:3,3])@M[:3,:3]
            cuts=interior_cross(q,f)
            if cuts:hits.append([i,len(cuts),np.array(cuts[0])-f.min()])
        print(s,c,len(t),'crossing frames',len(hits),hits[:4],file=out,flush=True)
        if hits:print(s,c,hits[:3])
out.close()
