from common import *
g=Glb(OUT);m=Model(g);w=m.world({});n={x['name']:i for i,x in enumerate(g.json['nodes'])}
hands={}
for s in 'LR':
    a,b,c=[w[n[f'B_{s}_{v}']] for v in ['UpperArm','Forearm','Hand']]
    normal=np.cross(b[:3,3]-a[:3,3],c[:3,3]-b[:3,3]);normal/=np.linalg.norm(normal)
    hands[s]=dict(elbow_hinge_axis=(a[:3,:3].T@normal).tolist(),fingers=[f'B_{s}_Finger{i}' for i in range(5)])
config=dict(version=1,hands=hands,props=[],cloth=[],clips=dict(rest=['Standing'],walk=['Walking'],run=['Walking'],attack=['Attack']),
            posture={'*':dict(pelvis_min_m=1.09,pelvis_max_m=1.29,trunk_lean_deg=65),
                 'Death':dict(pelvis_min_m=0,pelvis_max_m=1.30,trunk_lean_deg=180),
                 'Dead':dict(pelvis_min_m=0,pelvis_max_m=.45,trunk_lean_deg=180)},
            previous_counts=dict(body=dict(colour=[6696,3292,2326,1335],shadow=[6696,3292,2326,1335])))
(P/'gates.json').write_text(json.dumps(config,indent=2)+'\n')
