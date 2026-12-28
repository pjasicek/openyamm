"""Check both cuffs at every key, including forearm bases and thickness."""
from contacts import *
for side in 'RL':
    arm=group(side+'Wrist')
    sleeve=group(side+'Sleeve '+side+'Cuff')
    inside=group(side+'Inside')
    rings=np.flatnonzero(verts==side+'Sleeve')[-108:].reshape(6,18)
    for c in clips:
        t,p,q,w=motion(c)
        outer=[];miss=[];width=[]
        for i in range(len(t)):
            x=p(i)
            if test(x,arm,sleeve)[0]:outer.append(i)
            if not test(x,arm,inside)[0]:miss.append(i)
            # Width across nine opposing pairs on each ring in the elbow.
            width.append(np.linalg.norm(x[rings[:,:9]]-x[rings[:,9:]],axis=2))
        if c=='Standing':rest=width[0]
        print(c,side,'minimum across elbow %.2f%%'%(100*np.min(width/rest)),'wrist crossing outer faces',outer,'clear of inner',miss,flush=True)
