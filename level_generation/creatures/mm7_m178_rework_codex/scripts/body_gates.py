from pathlib import Path
import runpy,sys,json,numpy as np
p=Path(__file__).resolve().parents[1]
side=sys.argv[-1];out=p/'review'/side
file=(p/'work/before_rework' if side=='before' else p/'export')/'mm7_m178.glb'
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
g=gg.Glb(file);prior=gg.Glb(p/'work/before_rework/mm7_m178.glb')
cfg=dict(version=1,props=[],cloth=[],hands={},refine_hz=48,previous_counts=dict(body={k:[6981,3489,2094,1116] for k in ('colour','shadow')}))
cfg['posture']=json.loads((p/'scripts/native-posture.json').read_text())
for s in 'LR':
    def w(name,rig=g):return rig.rest[rig.names['B_'+s+'_'+name]]
    points=np.array([w('Finger'+str(k))[:3,3] for k in range(4)])
    palm=gg.unit(np.cross(points[-1]-points[0],points.mean(0)-w('Hand')[:3,3]))
    direction=np.sign(palm@(w('Thigh')[:3,3]-w('Hand')[:3,3]))
    axis=np.linalg.solve(w('Hand')[:3,:3],palm*direction)
    hinge=np.linalg.solve(w('UpperArm')[:3,:3],w('UpperArm',prior)[:3,:3]@np.array([0,0,-1.]))
    cfg['hands'][s]=dict(fingers=['B_'+s+'_Finger'+str(k) for k in range(4)],palm_axis=gg.unit(axis).tolist(),elbow_hinge_axis=gg.unit(hinge).tolist())
config=out/'gate-config.json';config.write_text(json.dumps(cfg,indent=2))
sys.argv=['run_gates.py','--',str(file),'--config',str(config),'--out',str(out/'body-gates')]
runpy.run_path(str(p.parent/'claude_shared/gates/run_gates.py'),run_name='__main__')
