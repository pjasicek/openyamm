"""Private Emerald Island tours, adapted from the wave's ingame.py."""
import math,sys,os,re,subprocess,shutil,yaml
from pathlib import Path
P=Path(__file__).resolve().parents[1]
run=sys.argv[1]
out=P/'work/film'/run
out.mkdir(parents=True,exist_ok=True)
PRIV=P/'work/private_game'
x=12552
y=1150
def spawn(mid,offset=0,angle=270):
    return [f'lua local c=evt.SummonMonstersById{{monster={mid},count=1,radius=0,x={x+offset},y={y},z=193,yawDegrees={angle},hostile=false}} assert(c==1)','actor immobile last on']
setup=['render hud off','render lod 0']
combat=run in ('ai','baa')
if combat:
    y=1613
    # Give the isolated scenario an unequipped level-one target instead of the default high-level hero.
    runner=(PRIV/'run_game.py').read_text()
    line="new_game = {'start_map': args.map}"
    assert runner.count(line)==1
    (PRIV/'duel.py').write_text(runner.replace(line,line+"""
        new_game['party']={'gold':0,'food':10,'members':[{'name':'Ann','class':'Knight','level':1,'skills':[],'equipment':{}}]}"""))
    mid=322 if run=='ai' else 14173
    arrival=1.77 if run=='ai' else 1.94
    arena=out/'arena.yml'
    arena.write_text(yaml.safe_dump(dict(name=run,map='7out01.odm',trace=True,trace_animation=True,
        party=dict(position=[x,y-185,193],yaw_degrees=90,pitch_degrees=-32,invulnerable=False),
        monsters=[dict(monster_id=mid,position=[x,y+655,193],yaw_degrees=270,hostile=True)],
        events=[dict(at=arrival+.04,party_walk=dict(to=[x,1590,193],seconds=.37))])))
    if run=='ai':
        # The assets are hard links. Replace only this private directory entry with a fresh file.
        table=PRIV/'assets/engine/data_tables/monster_data.txt'
        lines=(P.parents[2]/'assets_dev/engine/data_tables/monster_data.txt').read_bytes().splitlines(True)
        idx,=[i for i,line in enumerate(lines) if line.startswith(b'322\t')]
        assert lines[idx].split(b'\t')[11]==b'Wimp'
        lines[idx]=lines[idx].replace(b'\tWimp\t',b'\tNormal\t')
        fresh=out/'monster_data.txt'
        fresh.write_bytes(b''.join(lines))
        fresh.replace(table)
    steps=[{'wait':8 if run=='ai' else 4},{'console':'\n'.join(setup+[f'arena load {arena}','arena overlay off','hp show'])}]
    # Each console step takes 350 ms of wall time before the next step.
    for i,t in enumerate([arrival-.59,arrival-.12,arrival+.29,arrival+.46,arrival+.559,None,None,None,None,None,arrival+1.02],1):
        if t:
            steps.append({'wait':(t-prev)/.10-.35 if i>1 else t/.10-.35})
            prev=t
        else:prev+=.035
        steps.append({'console':f'arena dump 8\nhp show\nscreenshot strike_{i:02d}'})
    steps.append({'wait':.6})
    tour_data,setting=dict(output_dir=str(out),exit=True,steps=steps),'debug.menu_input_tour_path'
elif run in ('old','new','line','backs','oldline'):
    shots=[]
    def shoot(label,commands,dx=0,distance=247,pitch=-.45):
        shots.append(dict(name=run+'_'+label,commands=commands,position=[x+dx,y-distance,193],yaw=math.pi/2,pitch=pitch,settle_seconds=1.6 if not shots else .65))
    if run in ('old','new'):
        setup+=spawn(322,-110)+spawn(404,0)+spawn(326,110)
        shoot('group',setup,distance=320,pitch=-.29)
        shoot('face',[],dx=-110,distance=133,pitch=-.44)
    else:
        for i in range(9):setup+=spawn(322+i,(i-4)*104,[180,90,0][i%3] if run=='backs' else 270)
        for lev in ([2,3] if run=='backs' else [0] if run=='oldline' else range(4)):
            for row in ([1] if run=='backs' else range(3)):
                shoot(f'L{lev}_{row}',(setup if not shots else [])+[f'render lod {lev}'],(row-1)*312,229)
    tour_data,setting=dict(output_dir=str(out),exit=True,shots=shots),'debug.screenshot_tour_path'
elif run in ('melee','sleeve'):
    y=1570
    if run=='sleeve':setup[-1]='render lod 3'
    steps=[{'wait':4},{'console':'\n'.join(setup+spawn(325,angle=330 if run=='sleeve' else 270))},{'wait':.6},
           {'console':'lua for i=71,105 do evt.PlayActorClip(i,[[Attack]],false,true) end'},{'wait':1.68 if run=='sleeve' else 3.88}]
    for i in range(8):
        steps.extend([{'wait':.07},{'capture':f'{run}_{i+1:02d}'}])
    tour_data,setting=dict(output_dir=str(out),exit=True,steps=steps),'debug.menu_input_tour_path'
else:
    y=1570
    steps=[{'wait':4},{'console':'\n'.join(setup+spawn(325))},{'wait':.6}]
    def film(name,count,delay):
        for i in range(count):
            steps.extend([{'wait':delay},{'capture':f'{name}_{i+1:02d}'}])
    for name in (['Walking','Attack','Hit'] if run=='fight' else []):
        steps.append({'console':f'lua for i=71,105 do evt.PlayActorClip(i,[[{name}]],true,true) end'})
        film(name,*dict(Walking=(4,.19),Attack=(9,.096),Hit=(5,.065))[name])
    steps.append({'console':'lua for i=1,400 do evt.ClearActorPresentation(i) end\nactor damage last 99999'})
    film('Death',6,.128)
    film('Corpse',1,3.8)
    tour_data,setting=dict(output_dir=str(out),exit=True,steps=steps),'debug.menu_input_tour_path'
tour=out/'tour.yml'
tour.write_text(yaml.safe_dump(tour_data,sort_keys=False))
command=['python3','-B',str(PRIV/'run_game.py'),'--binary',str(PRIV/'openyamm'),'--assets',str(PRIV/'assets'),'--settings',str(PRIV/'settings.ini'),
         'm302-'+run,'--world','mm7','--map','7out01.odm','--position',str(x),str(y-(142 if run in ('melee','sleeve') else 185)),'193','--yaw-radians',str(math.pi/2),
         '--pitch-degrees','-35','--set','video.keep_corpses=true','--set','debug.immortal=false' if combat else 'debug.immortal=true','--set',f'{setting}={tour}','--warmup','2','--seconds','72',
         '--set','video.vsync=true','--set','video.resolution=1280x720']
command+=['--set','gameplay.combat_text=false']
if combat:
    command[2]=str(PRIV/'duel.py')
    command+=['--set','debug.time_scale=0.10','--set','logging.combat_trace=true','--set','gameplay.enemy_health_bars=off']
if run=='baa':command+=['--ruleset','standard:rise_of_baa']
if run in ('melee','sleeve'):command+=['--set','debug.time_scale=0.12']
if run in ('fight','fall'):command+=['--set','debug.time_scale=0.32']
if run not in ('old','oldline'):command+=['--extra-mount',str(P/'work/cand/cooked')]
record = out / 'render.log'
with record.open('w') as stream:
    result = subprocess.run(command, check=False, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'TMPDIR': str(P / 'work/tmp')},
                            stdout=stream, stderr=stream)
match = re.search(r'^Isolated run: (.+)$', record.read_text(), re.M)
if match and (Path(match[1]) / 'game.log').exists():
    shutil.copy2(Path(match[1]) / 'game.log', out / 'game.log')
    if combat:
        shutil.copy2(Path(match[1])/'ai_trace.log',out/'ai_trace.log')
        shutil.copy2(Path(match[1])/'prepare.yml',out/'prepare.yml')
        shots=sorted((Path(match[1])/'output/screenshots').glob('strike_*.png'))
        assert len(shots)==11
        for shot in shots:shot.replace(out/shot.name)
        if (Path(match[1])/'logs/combat_trace.log').exists():
            shutil.copy2(Path(match[1])/'logs/combat_trace.log',out/'combat_trace.log')
    log = (out / 'game.log').read_text(errors='replace')
    assert 'Lua event error:' not in log
    for line in log.splitlines():
        if re.search(r'Screenshot tour console|model.*(refus|fail|error)|\berror\b', line, re.I):
            print(line[:220])
pictures = sorted(out.glob('*.png'))
print(f'exit {result.returncode}, {len(pictures)} pictures in {out}')
assert result.returncode==0 and pictures
