"""Show installed 439 and temporary flat-colour 440 in a single HUD-free tour."""
from pathlib import Path
import math,shutil,yaml
P=Path(__file__).resolve().parents[1]
D=P/'work/private_game/assets/worlds/mm7/models'
rows=D/'actors.yml'
data=yaml.safe_load(rows.read_text())
row=next(q for q in data['actors'] if q.get('skin')=='7m452_a2')
assert row['model'].endswith('/mm7_7m452.glb')
del row['skin']
for binding,name in [(row,'mm7_7m452.glb'),(row['attachments'][0],'mm7_7m452_billhook_astra.glb')]:
    target=D/('a4_'+name)
    assert not target.exists()
    shutil.copyfile(P/'export'/name,target)
    binding['model']='worlds/mm7/models/'+target.name
rows.unlink()
rows.write_text(yaml.safe_dump(data,sort_keys=False))
commands=['render hud off']
shots=[]
for i,(monster,angle) in enumerate([(439,270),(440,270),(439,315),(440,315)]):
    x=12252+200*i
    commands.extend([f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y=1420,z=193,yawDegrees={angle},hostile=false}} assert(c==1)','actor immobile last on'])
    shots.append(dict(name='guard',commands=commands if i==0 else [],position=[x,1300,193],yaw=math.pi/2,pitch=-.045,settle_seconds=2.8 if i==0 else 1.2))
out=P/'work/tmp'
(out/'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,shots=shots),sort_keys=False))
