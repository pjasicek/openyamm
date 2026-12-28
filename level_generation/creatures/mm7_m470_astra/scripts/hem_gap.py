"""The hems lie on the edge of the leather in every pose: distance of every hem point from the body skin, against the same point at rest (replaces the strap test of collar.py: the straps are now part of the skin)."""
from check import *
body=F[(select('Chest','Suit','RArm','LArm','RLeg','LLeg','RFoot','LFoot','RHeel','LHeel')[F]).all(1)]; h=np.flatnonzero(select('Hem','RHeelHem','LHeelHem')); t,w=g.world('Standing'); d0,_=fast.nearest(skin(w,0)[h],skin(w,0),body,.03)
for role in roles:
    t,w=g.world(role); lo,hi=[],[]
    for i in range(0,len(t),1 if len(t)<50 else 3): d,_=fast.nearest(skin(w,i)[h],skin(w,i),body,.03); q=(d-d0)*1000; lo.append(np.percentile(q,1)); hi.append(np.percentile(q,99))
    print(role,'hem against rest, mm: sinks',round(float(min(lo)),1),'stands off',round(float(max(hi)),1))
