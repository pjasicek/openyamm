from motion import *
sys.path.insert(0,str(P.parent/'claude_shared/postprocess'))
import stride_audit
m=Model(Glb(Path(sys.argv[1]) if len(sys.argv)>1 else W/'check.glb'))
for role in walks:
    (distance,contact),feet=stride_audit.measure(m,role),stride_audit.measure_feet(m,role)
    print(role,(distance,contact),feet,flush=True)
    lo,hi,speed0,speed1=(1.50,1.62,1.80,1.95) if role=='Walking' else (2.15,2.35,3.7,3.95)
    assert lo<=distance<=hi and speed0<=distance/m.clip_times(role)[-1]<=speed1
    assert abs(feet/distance-1)<=.08
