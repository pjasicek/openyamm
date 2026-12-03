from common import *
import json
def role(name, **args): return dict(src='own',clips=[name],**args)
def gait(name, rate, gain):
    return role(name, loop=True,rate=rate,gain=dict(joints=['Thigh','Calf','Foot','Toe0'],amount=gain))
roles={
    'Standing':role('stand',loop=True), 'Walking':gait('walk',1.0,1.22),
    'Jog':gait('run',.78,.82), 'Running':gait('run',.94,.97), 'Sprint':gait('run',1.10,1.14),
    'Fidget':role('fidget1',ease='both'), 'Attack':role('Hattack1',ease='both'),
    'Hit':role('wince1',rate=.8/.75,ease='both'), 'Death':role('die1',rate=1.2/.75,ease='in')}
spec=dict(root='Bip01 Pelvis',root_nodes=['Bip01 Pelvis','Scene Root'],foot='Bip01 L Toe0',sources={'own':str(DONOR)},
          standing='Standing',dead_from='Death',thin_keys=True,roles=roles)
(ROOT/'work/roles.json').write_text(json.dumps(spec,indent=2))
