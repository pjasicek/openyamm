"""Log which clip the real engine selected at measured travel speed in both rulesets."""
from common import *
import subprocess,yaml,re,json
base=P/'review/gates/trace';base.mkdir(exist_ok=True)
rec={}
for mode in ('standard','maw'):
    for state in ('wander','flee'):
        arena=dict(name=f'human2_{state}_{mode}',world='mm7',map='7d05.blv',trace=True,trace_animation=True,seed=1,
            party=dict(position=[3840,3900,1],invulnerable=True),
            monsters=[dict(monster_id=376,position=[3840,4190,1],hostile=state=='flee')])
        f=base/f'{mode}-{state}.arena.yml';f.write_text(yaml.safe_dump(arena,sort_keys=False))
        ng=dict(start_map='7d05.blv')
        if mode=='maw':ng['ruleset']=dict(id='maw',difficulty='maw',progression='free')
        scenario=dict(id=f'mm7.m372_{mode}_{state}',title='MM7 Human2 bound gait',world='mm7',mode='faithful',
            steps=[dict(new_game_flow=ng),dict(ai_arena=dict(path=f.name)),dict(advance_runtime=dict(seconds=24)),dict(ai_trace_dump=dict(arena_monster=0,decisions_only=False,last=480))])
        if state=='wander':
            steps=scenario['steps'];samples=[]
            for j in range(96):
                command='lua local x,y,z=evt.GetMapActorPosition(0) assert(evt.GetMapActorMonsterId(0)==376) print(string.format([[M372POS %d %.3f %.3f %.3f]],'+str(j)+',x,y,z))'
                samples.extend([dict(advance_runtime=dict(seconds=.25)),dict(console=dict(line=command,expect_contains='Lua ran.'))])
            steps[2:3]=samples
        y=base/f'{mode}-{state}.yml';y.write_text(yaml.safe_dump(scenario,sort_keys=False))
        log=y.with_suffix('.log')
        with log.open('w') as stream:
            subprocess.run([R/'build/game/openyamm','--asset-root',P/'work/runtime_root','--world','mm7','--headless-run-scenario',y,'--scenario-no-color'],cwd=P/'work/headless',stdout=stream,stderr=subprocess.STDOUT,check=True)
        rec[f'{mode}-{state}']=sorted(set(re.findall(r'main=(Walk2|Jog) speed=(\d+) blend',log.read_text())))
        assert (('Walk2','140') if state=='wander' else ('Jog','280')) in rec[f'{mode}-{state}']
        if state=='wander':
            samples=np.array([[float(x) for x in v] for v in re.findall(r'^M372POS (\d+) ([-.\d]+) ([-.\d]+) ([-.\d]+)',log.read_text(),re.M)])
            assert len(samples)==96,len(samples)
            dist=np.diff(samples[:,1:3],axis=0);speed=np.linalg.norm(dist,axis=1)*4
            running=speed>80
            heading=np.rad2deg(np.arctan2(dist[running,1],dist[running,0]))
            delta=(np.diff(heading)+180)%360-180
            rec[mode+'-trajectory']=dict(positions=samples.tolist(),maximum_speed=round(float(speed.max()),3),stopped_samples=int((speed<1).sum()),maximum_change_in_running_heading_deg=round(float(abs(delta).max()),2))
            assert (speed<1).any() and np.max(abs(delta))>15
(base/'summary.json').write_text(json.dumps(rec,indent=2))
