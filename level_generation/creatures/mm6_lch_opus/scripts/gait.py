"""gait_gate with the scale this taller figure will be bound with (199.5 units over his standing height with the crown)."""
import sys; B='/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
sys.path[:0]=[B+'mm6_lch_opus/scripts',B+'claude_shared/postprocess']; av=sys.argv[1:]; sys.argv=['x']
import gate as g
h=g.pose('Standing',0)[:,2].max(); sc=199.5/h; print('standing height',round(float(h),3),'m -> scale',round(float(sc),2))
import gait_gate as G
old=G.bindings
def nb(*a):
    A,M=old(*a)
    for x in {id(q):q for q in list(A)+list(M)}.values():
        if any(x['descriptor']==m['descriptor'] for m in M): x['scale']=float(sc)
    return A,M
G.bindings=nb; sys.argv=['gait_gate.py','--world','mm6','--model','mm6_lch.glb']+av; sys.exit(G.main())
