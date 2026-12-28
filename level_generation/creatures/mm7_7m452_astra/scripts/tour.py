"""One private HUD-free tour. Always replace the directory entry of linked data."""
import hashlib,math,sys,os,re,subprocess,shutil,yaml
from pathlib import Path
P=Path(__file__).resolve().parents[1]
R=P.parents[2]
run=sys.argv[1]
out=P/'work/film'/run
out.mkdir(parents=True,exist_ok=True)
PRIV=P/'work/private_game'
before=run.startswith('old')
def replace(src,rel):
    path=PRIV/'assets'/rel
    tmp=PRIV/'fresh'
    shutil.copyfile(src,tmp)
    tmp.replace(path)
for rel,key in [('worlds/mm7/models/actors.yml','actors'),('engine/layers/rise_of_baa/actors.yml','baa')]:
    replace(R/'assets_dev'/rel if before else P/f'work/{key}.yml',rel)
for name in ['mm7_7m452.glb','mm7_7m452_billhook_astra.glb']:
    rel='worlds/mm7/models/'+name
    if not before or name=='mm7_7m452.glb':
        replace(R/'assets_dev'/rel if before else P/'ready'/name,rel)
if not before:
    assets=PRIV/'assets/worlds/mm7/models'
    (out/'glbs.txt').write_text(''.join(hashlib.sha256((assets/name).read_bytes()).hexdigest()+'  '+name+'\n'
                                        for name in ['mm7_7m452.glb','mm7_7m452_billhook_astra.glb']))
x=12552
y=1420
z=193
mapfile='7out01.odm'
dungeon=run.startswith('dungeon')
if dungeon:x,y,z,mapfile=-5169,-2320,0,'7d29.blv'
distance=280
pitch=-11
if run=='day':y=1930
def spawn(mid,offset=0,angle=270):
    return [f'lua local c=evt.SummonMonstersById{{monster={mid},count=1,radius=0,x={x+offset},y={y},z={z},yawDegrees={angle%360},hostile=false}} assert(c==1)','actor immobile last on']
setup=['render hud off','render lod 0']
combat=run in ('ai','baa')

if combat:
    y=1613
    distance=185
    pitch=-17
    # Give the isolated scenario an unequipped level-one target instead of the default high-level hero.
    runner=(PRIV/'run_game.py').read_text()
    line="new_game = {'start_map': args.map}"
    assert runner.count(line)==1
    (PRIV/'duel.py').write_text(runner.replace(line,line+"""
        new_game['party']={'gold':0,'food':10,'members':[{'name':'Ann','class':'Knight','level':1,'skills':[],'equipment':{}}]}"""))
    mid=446 if run=='ai' else 14252
    arrival=1.77 if run=='ai' else 1.80
    arena=out/'arena.yml'
    arena.write_text(yaml.safe_dump(dict(name=run,map='7out01.odm',trace=True,trace_animation=True,
        party=dict(position=[x,y-185,193],yaw_degrees=90,pitch_degrees=-17,invulnerable=False),
        monsters=[dict(monster_id=mid,position=[x,y+655,193],yaw_degrees=270,hostile=True)],
        events=[dict(at=arrival+.04,party_walk=dict(to=[x,1590,193],seconds=.37))])))
    if run=='ai':
        # The assets are hard links. Replace only this private directory entry with a fresh file.
        table=PRIV/'assets/engine/data_tables/monster_data.txt'
        lines=(P.parents[2]/'assets_dev/engine/data_tables/monster_data.txt').read_bytes().splitlines(True)
        idx,=[i for i,line in enumerate(lines) if line.startswith(b'446\t')]
        assert lines[idx].split(b'\t')[11]==b'Wimp'
        lines[idx]=lines[idx].replace(b'\tWimp\t',b'\tNormal\t')
        fresh=out/'monster_data.txt'
        fresh.write_bytes(b''.join(lines))
        fresh.replace(table)
    steps=[{'wait':4},{'console':'\n'.join(setup+[f'arena load {arena}','arena overlay off','hp show'])}]
    # Each console step takes 350 ms of wall time before the next step.
    for i,t in enumerate([arrival-.59,arrival-.12,arrival+.29,arrival+.46,arrival+.659,None,None,None,None,None,arrival+1.22],1):
        if t:
            steps.append({'wait':(t-prev)/.10-.35 if i>1 else t/.10-.35})
            prev=t
        else:prev+=.035
        steps.append({'console':f'arena dump 8\nhp show\nscreenshot strike_{i:02d}'})
    steps.append({'wait':.6})
    tour_data,setting=dict(output_dir=str(out),exit=True,steps=steps),'debug.menu_input_tour_path'
elif run in ('old','new','far','shade','oldref','newref'):
    shots=[]
    def shoot(label,commands,dx=0,distance=300,pitch=-.19):
        shots.append(dict(name=label,commands=commands,position=[x+dx,y-distance,z],yaw=math.pi/2,pitch=pitch,settle_seconds=2.2 if not shots else .65))
    if run in ('old','new'):
        for i in range(9):setup+=spawn(439+i,(i-4)*165)
        for i in range(9):
            shoot(f'body{i}',setup if not shots else [],(i-4)*165)
            shoot(f'face{i}',[],(i-4)*165,110,-.02)
        for i,angle in enumerate([315,0]):
            ofs=-900-200*i
            shoot(f'turn{i}',spawn(446,ofs,angle),ofs)
            shoot(f'head{i}',[],ofs,110,-.02)
        shoot('bar',spawn(404,902),902)
    elif run.endswith('ref'):
        for level in range(4):
            shoot(f'level{level}',(setup+spawn(446,-108)+spawn(404,108) if level==0 else [])+[f'render lod {level}'],distance=300)
        shoot('close',['render lod 0'],-108,114,-.025)
        shoot('standard',[],108,114,-.025)
        if not before:
            shoot('rear',spawn(446,-380,90),-380,152,-.33)
            shoot('boots',[], -380,154,-.60)
    elif run=='shade':
        shoot('shade',setup+spawn(446),distance=249)
        shots[-1]['time']='19:30'
        shoot('dark',[],distance=215)
        shots[-1]['time']='21:00'
    else:
        for i in range(9):setup+=spawn(439+i,(i-4)*132)
        for l in range(4):
            for i in range(3):shoot(f'lod{l}_{i}',(setup if not shots else [])+[f'render lod {l}'],(i-1)*396,296)
        for i,angle in enumerate([180,90,0]):setup=spawn(446,-850-i*130,angle) if i==0 else setup+spawn(446,850+i*130,angle)
        for l in (2,3):shoot(f'back{l}',(setup if l==2 else [])+[f'render lod {l}'],-980,296)
    tour_data,setting=dict(output_dir=str(out),exit=True,shots=shots),'debug.screenshot_tour_path'
else:
    steps=[{'wait':3},{'console':'\n'.join(setup+spawn(446))},{'wait':.6}]
    def film(name,count,delay):
        for i in range(count):
            steps.extend([{'wait':delay},{'capture':f'{name}_{i+1:02d}'}])
    for name in ['Walking','Jog','Fidget','Hit','Attack']:
        steps.append({'console':f'lua for i=400,0,-1 do if evt.GetMapActorMonsterId(i)==446 then evt.PlayActorClip(i,[[{name}]],true,true) break end end'})
        if name=='Fidget':steps.append({'wait':5.1})
        film(name,*dict(Walking=(4,.75),Jog=(4,.48),Fidget=(2,.57),Attack=(8,.49),Hit=(4,.37))[name])
    steps.append({'console':'lua for i=400,0,-1 do if evt.GetMapActorMonsterId(i)==446 then evt.ClearActorPresentation(i) break end end\nactor damage last 6'})
    film('Death',6,.56)
    film('Corpse',1,5.2)
    tour_data,setting=dict(output_dir=str(out),exit=True,steps=steps),'debug.menu_input_tour_path'
tour=out/'tour.yml'
tour.write_text(yaml.safe_dump(tour_data,sort_keys=False))
command=['python3','-B',str(PRIV/'run_game.py'),'--binary',str(PRIV/'openyamm'),'--assets',str(PRIV/'assets'),'--settings',str(PRIV/'settings.ini'),
         '452-'+run,'--world','mm7','--map',mapfile,'--position',str(x),str(y-distance),str(z),'--yaw-radians',str(math.pi/2),
         '--pitch-degrees',str(pitch),'--set','video.keep_corpses=true','--set','debug.immortal=false' if combat else 'debug.immortal=true','--set',f'{setting}={tour}','--warmup','2','--seconds','110',
         '--set','video.vsync=true','--set','video.resolution=960x540']
command+=['--set','gameplay.combat_text=false']
if combat:
    command[2]=str(PRIV/'duel.py')
    command+=['--set','debug.time_scale=0.10','--set','logging.combat_trace=true','--set','gameplay.enemy_health_bars=off']
if run=='baa':command+=['--ruleset','standard:rise_of_baa']
if run in ('day','dungeon'):command+=['--set','debug.time_scale=0.28','--set','gameplay.enemy_health_bars=off']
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
