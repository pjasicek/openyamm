"""MM7 Emerald Island and Temple of the Moon, identical private before/after camera marks."""
from common import *
import subprocess,os,yaml,shutil
side,place=sys.argv[1:];dest=ROOT/'review/game'/side/place;dest.mkdir(parents=True,exist_ok=True)
root=ROOT/'work/stage/roots'/side;assert (root/'worlds/mm7/models'/BODY.name).is_file()
outside=place not in ('in','charge');live=place in ('combat','pursuit');moving=place in ('pursuit','gait')
if outside:
    mapname='7out01.odm';camera=[15696,7460,96];yaw=np.pi/2
    spots=[[x,7860 if not live else (9100 if moving else 8160),96] for x in (15475,15696,15917)]
else:
    mapname='7d28.blv';camera=[752,2229,1];yaw=np.pi;spots=[[312,y,1] for y in (2049,2229,2409)]
steps=[]
def console(cmd):steps.append(dict(console=cmd))
def each(cmd):return ('lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=220 and n<=222 and not seen[n] then seen[n]=true '+cmd+' end end assert(seen[220] and seen[221] and seen[222])')
console('render hud off');console('render lod 0')
if outside:console('lua for i=0,499 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMapActorPosition(i,-12000,-12000+4*i,128) evt.SetMonsterBit(i,65536,true) end end')
else:
    console('actor kill 12000');console('lua for i=0,499 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end')
    console('lua evt.ApplyPartyBuff([[TorchLight]],3600)')
if live or place=='gait':console('arena trace on');console('arena anim on')
for k,pos in enumerate(spots):
    n=k+220;console(f'actor spawn {n} 1 '+ ' '.join(map(str,pos))+('' if live else ' friendly'))
    if not moving:console('actor immobile last on')
    console(f'lua for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end')
if live:
    console(each('evt.SetActorTarget(i,[[party]])'))
    console(f'video start {dest}/ranged.mp4 30')
    for i in range(10 if moving else 20):
        steps.extend([dict(wait=1.15 if moving else 2.45),dict(capture=f'combat{i:02}')])
        if i%4==3:console('arena dump 175')
    console('video stop');console('arena dump 220')
elif place=='gait':
    console(f'video start {dest}/gaits.mp4 30')
    for run in (False,True):
        console(each('evt.StopActorMove(i) local x=15340+80*(n-220) local y=7820+75*(n-220) evt.SetMapActorPosition(i,x,y,96) evt.MoveActorTo(i,x+650,y,96,0,'+('true' if run else 'false')+')'))
        for k in range(3):
            steps.append(dict(capture=('jog' if run else 'walk')+str(k)))
            steps.append(dict(wait=.12))
        console('arena dump 180')
    console('video stop')
elif place=='charge':
    for k,t in enumerate((.35,.49,.63,.77,.886,1.02,1.18)):
        console(each('evt.PlayActorClip(i,[[Standing]],true)'))
        console(each(f'evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[Attack]],true)'))
        if t>.35:steps.append(dict(wait=t-.35))
        steps.append(dict(capture=f'palm{k}'))
else:
    for clip,when in [('Standing',.35),('Walk2',.50),('Jog',.42),('Attack',.886),('Fidget',1.30),('Hit',.35),('Death',1.5),('Dead',.35)]:
        console(each(f'evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true)'))
        if when>.35:steps.append(dict(wait=when-.35))
        steps.append(dict(capture=clip.lower()))
    if outside:
        console(each('evt.PlayActorClip(i,[[Standing]],true)'))
        for i in range(4):console(f'render lod {i}');steps.append(dict(capture=f'lod{i}'))
tour=dest/'tour.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(dest),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'a11-{side}-{place}','--world','mm7','--map',mapname,'--assets',root,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-1','--set','debug.actor_models=true','--set','debug.immortal=true','--set','gameplay.enemy_health_bars=off','--set','video.resolution=1280x720','--set','video.shadows=true','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','115']
with (dest/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((dest/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
assert run.is_relative_to(ROOT)
log=(run/'game.log').read_text();(dest/'engine.log').write_text(log)
assert 'Lua failed' not in log and 'Actor model load failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in x for x in steps), str(run)
if (run/'ai_trace.log').exists():shutil.copyfile(run/'ai_trace.log',dest/'ai_trace.log')
save(dest/'receipt.json',dict(run=str(run),sha256=sha(root/'worlds/mm7/models'/BODY.name),map=mapname,actors=[220,221,222],camera=camera,positions=spots))
