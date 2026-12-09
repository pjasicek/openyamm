from common import *
config={'version':1,'clips':{'rest':['Standing','Fidget'],'walk':['Walking'],'run':['Running','Jog','Sprint'],'attack':['Attack']},
    'hands':{s:{'fingers':[f'B_{s}_Finger{i}' for i in range(5)]} for s in 'LR'},
    'props':[{'name':'broadsword','file':'export/mm7_m246_sword.glb','node':'Sword','kind':'melee','grip_point':[0,0,0],
              'tip':tip_geometry()[0].tolist(),'edge_axis':[1,0,0],'grip_surface':{'bounds':[[-.018,-.018,-.0769],[.018,.018,.0769]]},
              'hands':[{'side':'R'}],'impacts':{'Attack':1.1}}],
    'cloth':[],'previous_counts':{'body':{'colour':[8603,4301,2137,1068]}},'refine_hz':48}
# Ten separate lamellar hip plates are open panels. Use direct panel/limb triangle overlaps for them.
old=gg.Glb(BODY)
config['previous_counts']['body']['shadow']=[8603,4301,2137,1068]
config['previous_counts']['broadsword']={'colour':[630,314,112,35]}
# Use the approved source envelope to expose posture changes, including deliberate grounding changes.
config['posture']={}
for clip,anim,start,end in old.clips():
    t=np.unique(np.r_[np.linspace(start,end,481),Model(Glb(BODY)).clip_times(clip)])
    pose=old.pose(anim,t);pelvis=pose[:,old.names['B_Pelvis'],:3,3];neck=pose[:,old.names['B_Neck'],:3,3]
    config['posture'][clip]=dict(pelvis_min_m=pelvis[:,2].min()-.0001,pelvis_max_m=pelvis[:,2].max()+.0001,
        trunk_lean_deg=gg.angle(neck-pelvis,[0,0,1]).max()+.02)
save(ROOT/'gates-before.json',config)
fitted=gg.Glb(EXPORT)
for side,hand in config['hands'].items():
    name='B_'+side+'_UpperArm'
    a=old.rest[old.names[name],:3,:3];b=fitted.rest[fitted.names[name],:3,:3]
    hand['elbow_hinge_axis']=unit(np.linalg.solve(b,a@np.array([0.,0.,-1.])))
save(ROOT/'gates.json',config)
