"""Run an isolated engine tour and pin the render process's successful file open to its private cook."""
from pathlib import Path
import sys,subprocess,re,json,os,hashlib,yaml
P=Path(__file__).resolve().parents[1];root=P.parents[2]
tag=sys.argv[1];dest=P/'review/game'/tag;dest.mkdir(parents=True,exist_ok=True)
stage=P/'work'/('before_root' if tag in ('before','native') else 'runtime_root')
model=stage/'worlds/mm7/models/mm7_m372.glb'
args=[root/'tools/run_game.sh','--isolated','m372-'+tag,'--assets',stage,'--warmup','0','--seconds','130',
      '--set','debug.immortal=true','--set','gameplay.enemy_health_bars=off','--set','debug.actor_models='+('false' if tag=='native' else 'true')]
file_to_trace=stage/'engine/sprites/m372sa0.bmp' if tag=='native' else model
trace=dest/'opens.log';args=['strace','-f','-qq','-s','400','-e','trace=openat,openat2','-P',file_to_trace,'-o',trace,*args]
if tag in ('before','after','native','levels','levels_before'):
    if tag=='levels_before':
        stage=P/'work/before_root';model=stage/'worlds/mm7/models/mm7_m372.glb'
        args[args.index('-P')+1]=model;args[args.index('--assets')+1]=stage
    src='forced_lods' if tag.startswith('levels') else 'after'
    data=yaml.safe_load((P/f'review/arena/{src}.yml').read_text())
    data.update(output_dir=str(dest),settle_seconds=.24 if tag.startswith('levels') else .55)
    args+=['--world','mm7','--map','7d05.blv','--set','debug.ai_arena_path='+str(P/'review/arena/arena.yml')]
    cfg='screenshot_tour_path'
else:
    world='xeen' if tag in ('princess','town') else 'mm7'
    mapfile={'princess':'xeen_dd09.blv','town':'xeen_x4.odm','emerald':'7out01.odm'}[tag]
    camera,actor,num,yaw={'princess':([8512,1080,640],51,11905,1.5708),'town':([3328,3166,1272],15,376,1.5708),'emerald':([15696,7460,96],None,376,1.5708)}[tag]
    steps=[dict(console='render hud off'),dict(console='lua evt.ApplyPartyBuff([[TorchLight]],3600)')]
    if actor is None:
        steps+=[dict(console='actor spawn 376 1 15696 7800 96 friendly'),dict(console='actor immobile last on')]
    pick=(f'local i={actor} assert(evt.GetMapActorMonsterId(i)=={num})' if actor is not None else 'local i=399 while i>=0 and evt.GetMapActorMonsterId(i)~=376 do i=i-1 end assert(i>=0)')
    steps.extend([dict(console=f'lua {pick} evt.SetMonsterBit(i,65536,true) evt.FaceActorTo(i,{camera[0]},{camera[1]},0)'),
                  dict(wait=.25),dict(capture=tag+'_standing'),dict(console=f'lua {pick} evt.PlayActorClip(i,[[Walk2]],true)'),dict(wait=.28),dict(capture=tag+'_walk')])
    data=dict(steps=steps,output_dir=str(dest),exit=True);cfg='menu_input_tour_path'
    args+=['--world',world,'--map',mapfile,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-5']
tour=dest/'tour.yml';tour.write_text(yaml.safe_dump(data,sort_keys=False));args+=['--set','debug.'+cfg+'='+str(tour)]
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
before=sha(model)
with (dest/'launch.log').open('w') as stream:
    subprocess.run(args,cwd=root,env=dict(os.environ,TMPDIR=str(P/'work/tmp')),stdout=stream,stderr=subprocess.STDOUT,check=True)
recordpath=Path((dest/'launch.log').read_text().split('Run record: ')[-1].strip());record=json.loads(recordpath.read_text())
opens=[l for l in trace.read_text().splitlines() if l.split()[0]==str(record['pid']) and re.search(r'= [0-9]+$',l)]
log=(recordpath.parent/'game.log').read_text()
assert 'lua failed' not in log.lower() and record['status']=='completed'
assert before==sha(model) and opens,(record['pid'],opens)
imgs=sorted(dest.glob('*.png'));assert len(imgs)==(len(data['shots']) if 'shots' in data else sum('capture' in x for x in data['steps']))
(dest/'receipt.json').write_text(json.dumps(dict(asset_root=str(stage),model_sha256=before,game_pid=record['pid'],engine=record['binary_sha256'],map=record['loaded_map'],game_record=str(recordpath),opened_asset=str(file_to_trace if tag!='levels_before' else model),opened_sha256=sha(file_to_trace if tag!='levels_before' else model),opens=opens,images={f.name:sha(f) for f in imgs}),indent=1))
