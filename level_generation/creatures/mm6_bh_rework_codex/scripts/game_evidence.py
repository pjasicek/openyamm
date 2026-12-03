"""Create ordinary world captures and AI trace probes for the actual bindings."""
from pathlib import Path
import yaml, math
P=Path(__file__).resolve().parents[1]
def write(path,data): path.write_text(yaml.safe_dump(data,sort_keys=False))
for world,ids,x,y,z,yaw,sign,mapname in [
    ('mm6',[484,485,486],-9728,-11319,161,90,1,'oute3.odm'),
    ('xeen',[11570,11571],-5888,7900,640,270,-1,'xeen_x1.odm')]:
    for version in ('after','before'):
        out=P/'review/game'/f'{world}_{version}';out.mkdir(parents=True,exist_ok=True)
        actors=[]
        for j,ident in enumerate(ids):
            dx=int((j-(len(ids)-1)/2)*190)*sign
            facing=math.degrees(math.atan2(-sign*495,-dx))
            actors.append(dict(monster_id=ident,position=[x+dx,y+sign*495,z+70],yaw_degrees=facing,hostile=False))
        write(out/'display.arena.yml',dict(name=world+'_display',world=world,map=mapname,
            party=dict(position=[x,y,z],yaw_degrees=yaw,pitch_degrees=4,invulnerable=True),
            monsters=actors,trace=False))
        steps=[{'wait':.4},{'console':'render hud off'},{'console':f'arena load {out}/display.arena.yml'},
            {'console':'arena overlay off'},{'wait':.08},{'console':'render freeze on'},{'wait':.1},{'capture':'tiers'}]
        if version=='after':
            steps += [{'console':'render freeze off'},{'console':'actor damage last 99999'},
               {'wait':.12},{'capture':'disintegration'},{'wait':1.4},{'capture':'settled'}]
        write(out/'tour.yml',dict(output_dir=str(out),exit=True,steps=steps))
    for label in ([world] if world=='mm6' else [world,'xeen_cast_fixture']):
        out=P/'review/game'/label; out.mkdir(exist_ok=True)
        actors=[]
        for j,ident in enumerate(ids):
            actors.append(dict(monster_id=ident,position=[x+(j-1)*205,y+sign*900,z+36],yaw_degrees=(yaw+180)%360))
        if label.endswith('fixture'): actors=actors[1:]
        arena=dict(name=label,world=world,map=mapname,party=dict(position=[x,y,z],yaw_degrees=yaw,pitch_degrees=2,invulnerable=True),
            trace=True,trace_animation=True,monsters=actors)
        write(out/'combat.arena.yml',arena)
        checks=[{'assert':{'ai_trace':{'arena_monster':j,'event':'impact','min_count':1}}} for j in range(len(actors))]
        if label.endswith('fixture') or world=='mm6':
            caster=0 if label.endswith('fixture') else 1
            checks.append({'assert':{'ai_trace':{'arena_monster':caster,'event':'impact','detail':'spell1','min_count':1}}})
        write(out/'combat.yml',dict(id='a15.'+label,world=world,mode='faithful',steps=[
            {'new_game_flow':{'start_map':mapname}},{'ai_arena':{'path':'combat.arena.yml'}},
            {'advance_runtime':{'seconds':50}},{'ai_trace_dump':{}},*checks]))
