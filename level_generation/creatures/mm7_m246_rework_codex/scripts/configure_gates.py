from common import *
config={'version':1,'clips':{'rest':['Standing','Fidget'],'walk':['Walking'],'run':['Running','Jog','Sprint'],'attack':['Attack']},
    'hands':{s:{'fingers':[f'B_{s}_Finger{i}' for i in range(5)]} for s in 'LR'},
    'props':[{'name':'broadsword','file':'export/mm7_m246_sword.glb','node':'Sword','kind':'melee','grip_point':[0,0,0],
              'tip':tip_geometry()[0].tolist(),'edge_axis':[1,0,0],'grip_surface':{'bounds':[[-.014,-.014,-.083],[.014,.014,.078]]},
              'hands':[{'side':'R'}],'impacts':{'Attack':1.1}}],
    'cloth':[],'previous_counts':{'body':{'colour':[8603,4301,2137,1068]}},'refine_hz':48}
# Ten separate lamellar hip plates are open panels. Use direct panel/limb triangle overlaps for them.
save(ROOT/'gates.json',config)
