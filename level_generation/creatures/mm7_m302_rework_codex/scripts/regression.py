"""Private desktop cook, binding test and minimized MM7/Xeen tours, with actual engine open receipts."""
import hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
version=sys.argv[1] if len(sys.argv)>1 else 'candidate'
distance=sys.argv[2:]==['distance']
tours=sys.argv[2:]==['tours']
assert not sys.argv[2:] or distance or tours
models=Path('worlds/mm7/models')
original=repo/'assets_source'/models
source={'original':P/'work/before_rework','v1':P/'work/review1_before/export','candidate':P/'export'}[version]
private=P/'work/private'/version
src=private/'source'; cooked=private/'cooked'; assets=private/'assets_dev'
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
dest=P/'review/game'/version
dest.mkdir(parents=True,exist_ok=True)
(src/models).mkdir(parents=True,exist_ok=True)
names=['mm7_m302.glb','mm7_m302_club.glb']
for name in names:
    body=source/name
    shutil.copyfile(body if body.exists() else original/name,src/models/name)
subprocess.run(['python3',repo/'tools/cook_models.py','--profile','desktop','--source',src,'--output',cooked,'--only',
                str(models/'mm7_m302*.glb')],check=True)
actors=yaml.safe_load((repo/'assets_dev'/models/'actors.yml').read_text())
rows=yaml.safe_load((source/('actors_entries.yml' if version=='original' else 'actors.fragment.yml')).read_text())
rows={a['descriptor']:a for a in rows}
assert len(rows)==9
for i,a in enumerate(actors['actors']):
    if a['descriptor'] in rows:
        new=rows.pop(a['descriptor'])
        assert new == a | {'animation':a['animation'] | {f:new['animation'][f] for f in ('stride_length','run_stride_length')}}
        actors['actors'][i]=new
assert not rows
def mount(parent,relative=Path()):
    out=assets/relative;out.mkdir(parents=True,exist_ok=True)
    for entry in parent.iterdir():
        rel=relative/entry.name;link=assets/rel
        if entry.is_dir():mount(entry,rel)
        elif rel==models/'actors.yml':
            if link.exists():link.unlink()
            link.write_text(yaml.safe_dump(actors,sort_keys=False))
        else:
            origin=cooked/rel if (cooked/rel).is_file() else entry
            if link.exists() and not link.samefile(origin):link.unlink()
            if not link.exists():os.link(origin,link)
mount(repo/'assets_dev')
for path in cooked.rglob('*'):
    if path.is_file():
        link=assets/path.relative_to(cooked);link.parent.mkdir(parents=True,exist_ok=True)
        if not link.exists():os.link(path,link)
        assert link.samefile(path)
if version=='candidate' and not distance and not tours:
    out=private/'user';out.mkdir(exist_ok=True)
    with (P/'review/regression.log').open('w') as log:
        subprocess.run([repo/'build/game/openyamm','--world','mm7','--asset-root',assets,'--user-data',out,
           '--headless-run-regression-suite','actors'],cwd=out,check=True,stdout=log,stderr=subprocess.STDOUT,
           env=os.environ|{'OPENYAMM_START_MINIMIZED':'1','OPENYAMM_REGRESSION_FILTER':'mm6_mm7_mm8_actor_models_build_every_binding'})
for world in (['mm7'] if distance else ['mm7','xeen']):
    sub=dest/('distance' if distance else world);sub.mkdir(exist_ok=True)
    arena={'name':'dwarf_cohorts','world':'mm7','map':'7d05.blv','party':dict(position=[3840,3900,1],yaw_degrees=90,invulnerable=True),'monsters':[]}
    shots=[]
    for group,x in enumerate((2540,3840,5140)):
        for i in range(3):
            arena['monsters'].append(dict(monster_id=322+3*group+i,position=[x+(i-1)*95,4250,1],yaw_degrees=270,hostile=False,overrides=dict(hold_post='true',post_leash_radius='0')))
        shots.append(dict(name='cohort_'+chr(97+group),position=[x,3970,1],yaw=1.5708,pitch=-.12,commands=['render lod 0']))
    if world=='mm7':
        if distance:
            arena['monsters']=arena['monsters'][3:6]
            for i,actor in enumerate(arena['monsters']):
                actor.update(position=[3840,3970+(i-1)*95,1],yaw_degrees=0)
        arena_file=sub/'arena.yml';arena_file.write_text(yaml.safe_dump(arena,sort_keys=False))
        shots.extend(dict(name='lod_'+str(i),position=[3840,4050,1],yaw=1.5708,pitch=-.16,commands=['render lod '+str(i)]) for i in range(4))
        if version=='candidate':
            for group,x in enumerate((2540,3840,5140)):
                for level in (2,3):
                    shots.append(dict(name=f'far_{chr(97+group)}_{level}',position=[x,3970,1],yaw=1.5708,pitch=-.12,commands=['render lod '+str(level)]))
    else:
        shots=[dict(name='stock_322',position=[-1088,450,1],yaw=1.5708,pitch=-.42),dict(name='stock_322_side',position=[-910,520,1],yaw=2.921,pitch=-.28),dict(name='stock_325',position=[-160,1232,1],yaw=3.14159,pitch=-.15)]
    if distance:
        shots=[dict(name='distance_'+lod,position=[5140,3970,1],yaw=3.14159,pitch=-.06,
                    commands=[] if lod=='auto' else ['render lod '+lod]) for lod in ['auto','0','3']]
    for shot in shots:shot['commands']=['render hud off']+shot.get('commands',[])
    spec=sub/'tour.yml';spec.write_text(yaml.safe_dump(dict(output_dir=str(sub),settle_seconds=.60,exit=True,shots=shots),sort_keys=False))
    trace=sub/'model_opens.txt';cmd=['strace','-f','-qq','-s','400','-e','trace=openat,openat2','-o',str(trace)]
    for name in names:cmd+=['-P',str(assets/models/name)]
    cmd += [str(repo/'tools/run_game.sh'),'--isolated','dwarf-'+version+'-'+world,'--assets',str(assets),'--world',world,'--map',
            '7d05.blv' if world=='mm7' else 'xeen_dd25.blv','--warmup','1','--seconds','60','--set','gameplay.enemy_health_bars=off','--set','debug.actor_models=true',
            '--set','debug.screenshot_tour_path='+str(spec)]
    if world=='mm7':cmd+=['--set','debug.ai_arena_path='+str(arena_file)]
    started=time.time_ns()
    with (sub/'launch.log').open('w') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
    record=Path((sub/'launch.log').read_text().split('Run record: ')[-1].strip())
    r=json.loads(record.read_text());assert r['status']=='completed' and Path(r['request']['assets']).samefile(assets)
    images=sorted(f for f in sub.glob('*.png') if f.stat().st_mtime_ns>=started)
    assert len(images)==len(shots),(sub,len(images))
    opens=[s for s in trace.read_text().splitlines() if s.split() and s.split()[0]==str(r['pid']) and re.search(r'= [0-9]+$',s)]
    receipt=dict(source={n:sha(src/models/n) for n in names},desktop={n:sha(cooked/models/n) for n in names},
                 rendered={n:sha(assets/models/n) for n in names},engine_open={n:any(str(assets/models/n) in l for l in opens) for n in names},
                 shots={f.name:sha(f) for f in images},record=str(record.relative_to(P)),pid=r['pid'],root=str(assets))
    assert receipt['desktop']==receipt['rendered']
    (sub/'receipt.json').write_text(json.dumps(receipt,indent=2))
    assert all(receipt['engine_open'].values()),receipt
    print(world,receipt['engine_open'],flush=True)
