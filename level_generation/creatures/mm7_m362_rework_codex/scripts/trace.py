"""Log which clip the real engine selected at measured travel speed in both rulesets."""
from common import *
import subprocess,yaml,re,json
base=P/'review/gates/trace';base.mkdir(exist_ok=True)
rec={}
for mode in ('standard','maw'):
    for state in ('wander','flee'):
        arena=dict(name=f'human2_{state}_{mode}',world='mm7',map='7d05.blv',trace=True,trace_animation=True,seed=1,
            party=dict(position=[3840,3900,1],invulnerable=True),
            monsters=[dict(monster_id=367,position=[3840,4190,1],hostile=state=='flee')])
        f=base/f'{mode}-{state}.arena.yml';f.write_text(yaml.safe_dump(arena,sort_keys=False))
        ng=dict(start_map='7d05.blv')
        if mode=='maw':ng['ruleset']=dict(id='maw',difficulty='maw',progression='free')
        scenario=dict(id=f'mm7.m362_{mode}_{state}',title='MM7 Human2 bound gait',world='mm7',mode='faithful',
            steps=[dict(new_game_flow=ng),dict(ai_arena=dict(path=f.name)),dict(advance_runtime=dict(seconds=24)),dict(ai_trace_dump=dict(arena_monster=0,decisions_only=False,last=480))])
        y=base/f'{mode}-{state}.yml';y.write_text(yaml.safe_dump(scenario,sort_keys=False))
        log=y.with_suffix('.log')
        with log.open('w') as stream:
            subprocess.run([ROOT/'build/game/openyamm','--asset-root',P/'work/runtime_root','--world','mm7','--headless-run-scenario',y,'--scenario-no-color'],cwd=P/'work/headless',stdout=stream,stderr=subprocess.STDOUT,check=True)
        rec[f'{mode}-{state}']=sorted(set(re.findall(r'main=(Walking|Jog) speed=(\d+) blend',log.read_text())))
        assert (('Walking','140') if state=='wander' else ('Jog','280')) in rec[f'{mode}-{state}']
(base/'summary.json').write_text(json.dumps(rec,indent=2))
