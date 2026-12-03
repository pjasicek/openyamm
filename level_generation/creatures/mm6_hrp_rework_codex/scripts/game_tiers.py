"""Frame each native tier in the centre of one locked camera; drive the actual mounted model and tier binding."""
from pathlib import Path
import os,json,shutil,subprocess,yaml
P=Path(__file__).resolve().parents[1];repo=P.parents[2]
for version in (os.environ.get('A10_VERSION','after,before')).split(','):
 for place in ('indoor','outdoor'):
    out=P/f'review/game/{place}_{version}';out.mkdir(exist_ok=True)
    if place=='indoor':
        mapfile='6d19.blv';camera=[1672.832,-2938.578,-46.896];yaw=3.132;pos=[1223,-2935,-47];park=[2190,-2935,-47]
    else:
        mapfile='oute3.odm';camera=[-9728,-11319,161];yaw=1.570796327;pos=[-9728,-10770,161];park=[-9728,-11890,161]
    steps=[{'console':'render hud off'},{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'}]
    if place=='indoor':steps.append({'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'})
    for n in range(556,559):
        steps.extend([{'console':f'actor spawn {n} 1 {pos[0]} {pos[1]} {pos[2]} friendly'},{'console':'actor immobile last on'}])
    for n in range(556,559):
        steps.append({'console':f'lua local found={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=556 and n<=558 and not found[n] then found[n]=true if n=={n} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) else evt.SetMapActorPosition(i,{park[0]},{park[1]},{park[2]}) end end end assert(found[556] and found[557] and found[558])'})
        for clip,delay in [('Standing',.35),('Walking',.35),('Attack',1.181),('Hit',.48),('Cast',1.09),('Dead',.35)]:
            steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) break end end'})
            if delay>.35:steps.append({'wait':delay-.35})
            steps.append({'capture':f'{n}-{clip}'})
        if version=='after' and place=='outdoor':
            for lod in range(4):
                steps.extend([{'console':f'render lod {lod}'},{'capture':f'{n}-folded-lod{lod}'}])
                for role in ('Standing','Dead'):
                    steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.PlayActorClip(i,[[{role}]],true) break end end'})
                    if role=='Standing':steps.append({'capture':f'{n}-flight-lod{lod}'})
            steps.append({'console':'render lod -1'})
    path=out/'tier-tour.yml';path.write_text(yaml.safe_dump(dict(exit=True,steps=steps,output_dir=str(out)),sort_keys=False))
    args=[repo/'tools/run_game.sh','--isolated',f'a10-native-{version}-{place}','--assets',P/'work/roots'/version,'--world','mm6','--map',mapfile,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','4','--set','video.resolution=1600x900','--set','debug.immortal=true','--set','debug.actor_models=true','--set','gameplay.enemy_health_bars=off','--set',f'debug.menu_input_tour_path={path}','--warmup','0','--seconds','90']
    log=out/'tier-launcher.log'
    with log.open('w') as f:subprocess.run(args,cwd=repo,stdout=f,stderr=subprocess.STDOUT,check=True)
    run=Path(log.read_text().split('Isolated run: ')[1].splitlines()[0])
    engine=(run/'game.log').read_text();assert 'Lua failed' not in engine and all((out/(x['capture']+'.png')).is_file() for x in steps if 'capture' in x)
    shutil.copyfile(run/'game.log',out/'tier-game.log');shutil.copyfile(run/'run.json',out/'tier-run.json')
