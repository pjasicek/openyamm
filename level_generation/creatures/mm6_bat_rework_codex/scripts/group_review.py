"""One mounted scene for all three native bat IDs. Frame the floor, ceiling, and body with the same camera per pair."""
from common import *
import subprocess,os,yaml,shutil
death_only='--death' in sys.argv
sites=[('after','temple',3)] if death_only else [('before','temple',3),('after','temple',3),('before','ceiling',3),('after','ceiling',3),
                            ('before','field',3),('after','field',3),('after','field',1)]
for version,site,quality in sites:
    folder=P/'review/death_revision/game' if death_only else P/'review/game'/f'{version}-{site}-q{quality}';folder.mkdir(exist_ok=True)
    root=P/f'work/stage/roots/{version}';body=root/'worlds/mm6/models/mm6_bat.glb'
    receipt=json.loads((P/f'review/{version}/cook.json').read_text())
    assert sha(body)==receipt['runtime_sha256']
    if (folder/'capture-receipt.json').is_file():
        prior=json.loads((folder/'capture-receipt.json').read_text())
        if prior['cook']==sha(body) and 'belly.png' in prior['shots']:continue
    if site=='temple':camera=[16000,-17750,752];yaw=0;pos=[16380,-17750,752]
    elif site=='ceiling':camera=[-23225,-9352,-2201];yaw=0;pos=[-22715,-9352,-2201]
    else:camera=[-9728,-11445,161];yaw=1.570796327;pos=[-9728,-10930,161]
    mapname='oute3.odm' if site=='field' else '6d02.blv'
    steps=[{'console':['render hud off','actor kill 12000','lua for i=0,499 do if evt.GetMapActorMonsterId(i) then evt.SetMonsterBit(i,65536,true) end end']}]
    if site!='field':steps.append({'console':'lua evt.ApplyPartyBuff([[TorchLight]],3600)'})
    for i,id in enumerate([481,482,483]):
        x=pos[0]+((i-1)*150 if site=='field' else 0);y=pos[1]+((1-i)*150 if site!='field' else 0)
        z=-1947-[56,73,89][i] if site=='ceiling' else pos[2]
        steps.append({'console':[f'actor spawn {id} 1 {x} {y} {z} friendly','actor immobile last on']})
    def command(clip,heading='front'):
        face=(str(camera[0])+','+str(camera[1])) if heading=='front' else ('x+350,y+160' if heading=='left' else 'x-350,y-160')
        return 'lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=481 and n<=483 and not seen[n] then seen[n]=true local x,y,z=evt.GetMapActorPosition(i) '+f'evt.FaceActorTo(i,{face},0) evt.PlayActorClip(i,[[{clip}]],true) end end assert(seen[481] and seen[482] and seen[483])'
    for name,clip in [('flight','Fly'),('strike','Attack'),('hit','Hit')]:
        steps.append({'console':command(clip)})
        if clip=='Attack':steps.append({'wait':.043})
        steps.append({'capture':name})
    if site=='field':
        for side in ['left','right']:
            steps.extend([{'console':command('Fly',side)},{'capture':side}])
        for level in range(4):
            steps.extend([{'console':[f'render lod {level}',command('Dead')]},{'capture':f'floor-lod{level}'}])
        steps.append({'console':'render lod -1'})
        if version=='after':
            # The precise switch bench is switches.py. These are native automatic-LOD distance checks.
            for distance in [480,990,2100]:
                for side in ['left','right']:
                    steps.extend([{'console':[f'tp {camera[0]} {pos[1]-distance} {camera[2]} {yaw} 0',command('Fly',side)]},
                                  {'capture':f'distance-{distance}-{side}'}])
            steps.append({'console':f'tp {camera[0]} {camera[1]} {camera[2]} {yaw} 0'})
    # Hold the bound Dead clip at the floor before measuring the normal engine death and sink.
    floor_command=command('Dead').replace('evt.FaceActorTo',f'evt.SetMapActorPosition(i,x,y,{pos[2]}) evt.FaceActorTo')
    steps.extend([{'console':floor_command},{'capture':'belly'},{'console':command('Fly')}])
    steps.extend([{'console':'lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=481 and n<=483 and not seen[n] then seen[n]=true evt.ClearActorPresentation(i) end end'},
        {'console':['actor damage last 999','actor damage last-1 999','actor damage last-2 999']},
        {'capture':'fall'},{'capture':'landing'},{'capture':'rest'},{'wait':.6},{'capture':'corpse'}])
    tour=folder/'tour.yml';tour.write_text(yaml.safe_dump(dict(exit=True,steps=steps,output_dir=str(folder)),sort_keys=False))
    args=[REPO/'tools/run_game.sh','--isolated',f'a19-final-{site}-{version}-q{quality}','--assets',root,'--world','mm6','--map',mapname,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','0','--set','debug.immortal=true','--set','debug.actor_models=true','--set','video.shadows=true','--set',f'video.model_shadow_quality={quality}','--set','video.resolution=1280x720','--set',f'debug.menu_input_tour_path={tour}','--warmup','0','--seconds','40']
    log=folder/'launch.log'
    with log.open('w') as f:subprocess.run(args,cwd=REPO,stdout=f,stderr=subprocess.STDOUT,check=True)
    run=Path(log.read_text().split('Isolated run: ')[1].splitlines()[0])
    engine=(run/'game.log').read_text()
    assert not any(e in engine for e in ['Invalid monster','Actor model load failed','Lua failed','Unknown command','Invalid actor']),run
    assert engine.count('Actor damaged.')>=3 and engine.count('Monsters spawned.')>=3
    images=[s['capture']+'.png' for s in steps if 'capture' in s]
    for name in images:assert (folder/name).is_file() and f'saved screenshot: {folder/name}' in engine
    shutil.copyfile(run/'game.log',folder/'engine.log')
    shutil.copyfile(run/'run.json',folder/'run.json')
    save(folder/'capture-receipt.json',dict(source=receipt['receipt']['source_sha256'],cook=sha(body),run_json_sha=sha(run/'run.json'),
         actual_ids=[481,482,483],site=site,quality=quality,shots={name:sha(folder/name) for name in images}))
    print(folder.name,len(images),flush=True)
