"""Frame each native tier in the centre of one locked camera; drive the actual mounted model and tier binding."""
from pathlib import Path
import os,json,shutil,subprocess,yaml
P=Path(__file__).resolve().parents[1];repo=P.parents[2]
for version in (os.environ.get('A19_VERSION','after,before')).split(','):
 for place in os.environ.get('A19_PLACES','indoor,low,outdoor').split(','):
    out=P/f'review/game/{place}_{version}';out.mkdir(exist_ok=True)
    if place=='indoor':
        mapfile='6d02.blv';camera=[16000,-17750,752];yaw=0;pos=[16380,-17750,752];park=[15820,-17750,752]
    elif place=='low':
        mapfile='6d02.blv';camera=[-23025,-9352,-2201];yaw=0;pos=[-22715,-9352,-2201];park=[-23375,-9352,-2201]
    else:
        mapfile='oute3.odm';camera=[-9728,-11319,161];yaw=1.570796327;pos=[-9728,-10930,161];park=[-9728,-11890,161]
    steps=[{'console':'render hud off'},{'console':'actor kill 12000'},{'console':'lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'}]
    if place!='outdoor':steps.append({'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'})
    for n in range(481,484):
        steps.extend([{'console':f'actor spawn {n} 1 {pos[0]} {pos[1]} {pos[2]} friendly'},{'console':'actor immobile last on'}])
    for n in range(481,484):
        steps.append({'console':f'lua local found={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=481 and n<=483 and not found[n] then found[n]=true evt.SetMonsterBit(i,65536,n~={n}) if n=={n} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) else evt.SetMapActorPosition(i,{park[0]},{park[1]},{park[2]}) end end end assert(found[481] and found[482] and found[483])'})
        for clip,delay in [('Fly',.20),('Attack',.393),('Hit',.18),('Dead',.25)]:
            # At the low station place the live actor at the collision top stop. The corpse uses the real floor.
            z=-1947-[56,73,89][n-481] if place=='low' and clip!='Dead' else pos[2]
            steps.append({'console':f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{z}) evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true) break end end'})
            if delay>.35:steps.append({'wait':delay-.35})
            steps.append({'capture':f'{n}-{clip}'})
            if place=='outdoor' and clip=='Fly':
                steps.extend([{'console':'render lod 2'},{'capture':f'{n}-forced2'},{'console':'render lod -1'}])
    steps.extend([{'console':f'actor spawn 481 1 {pos[0]} {pos[1]} {pos[2]}'},{'wait':.65},{'capture':'encounter'},{'console':'actor kill 1200'},{'wait':1.2},{'capture':'settled'}])
    path=out/'tier-tour.yml';path.write_text(yaml.safe_dump(dict(exit=True,steps=steps,output_dir=str(out)),sort_keys=False))
    args=[repo/'tools/run_game.sh','--isolated',f'a19-bat-{version}-{place}','--assets',P/'work/stage/roots'/version,'--world','mm6','--map',mapfile,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','0','--set','video.shadows=true','--set','video.model_shadow_quality='+os.environ.get('A19_SHADOW','2'),'--set','video.resolution=1600x900','--set','debug.immortal=true','--set','debug.actor_models=true','--set','gameplay.enemy_health_bars=off','--set',f'debug.menu_input_tour_path={path}','--warmup','0','--seconds','90']
    log=out/'tier-launcher.log'
    with log.open('w') as f:subprocess.run(args,cwd=repo,stdout=f,stderr=subprocess.STDOUT,check=True)
    run=Path(log.read_text().split('Isolated run: ')[1].splitlines()[0])
    engine=(run/'game.log').read_text();assert 'Lua failed' not in engine and 'Invalid monster id' not in engine and 'Actor model load failed' not in engine and all((out/(x['capture']+'.png')).is_file() for x in steps if 'capture' in x)
    shutil.copyfile(run/'game.log',out/'tier-game.log');shutil.copyfile(run/'run.json',out/'tier-run.json')
