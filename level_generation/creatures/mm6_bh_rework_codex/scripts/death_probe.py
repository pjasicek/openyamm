"""Use the same installed descriptor for each headless death and the centred desktop close-up."""
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1]
for world in ('mm6','xeen'):
    source=P/'review/game'/f'{world}_after/display.arena.yml'
    arena=yaml.safe_load(source.read_text())
    out=P/'review/game'/world/'death';out.mkdir(exist_ok=True)
    steps=[{'new_game_flow':{'start_map':arena['map']}},{'ai_arena':{'path':str(source)}},{'advance_runtime':{'seconds':.1}}]
    for j in range(len(arena['monsters'])):
        actor=f'last-{j}' if j else 'last'
        steps.append({'damage_actor':{'actor_index':actor,'amount':99999}})
    steps.append({'advance_runtime':{'seconds':1.7}})
    for j in range(len(arena['monsters'])):
        actor=f'last-{j}' if j else 'last'
        steps.append({'assert':{'actor_visible':{'actor_index':actor,'dead':True}}})
    (out/'death.yml').write_text(yaml.safe_dump(dict(id='a15.death.'+world,world=world,mode='faithful',steps=steps),sort_keys=False))
    one=arena['monsters'][-1];one['position'][0]=arena['party']['position'][0]
    one['position'][1]=arena['party']['position'][1]+(365 if world=='mm6' else -365)
    one['yaw_degrees']=(arena['party']['yaw_degrees']+180)%360
    arena.update(monsters=[one],trace=True,trace_animation=True)
    (out/'single.arena.yml').write_text(yaml.safe_dump(arena,sort_keys=False))
    lines=[{'console':['render hud off','arena load '+str(out/'single.arena.yml'),'arena overlay off','actor immobile last on']},
           {'capture':'living'},{'console':'actor damage last 99999'},{'capture':'early'},
           {'wait':.4},{'capture':'breakup'},{'wait':1.1},{'capture':'late'},{'wait':4},{'capture':'settled'}]
    (out/'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,steps=lines),sort_keys=False))
