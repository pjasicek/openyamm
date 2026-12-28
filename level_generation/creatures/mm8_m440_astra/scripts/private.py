"""Isolated test runs using a private read-only asset tree plus the proposed model overlay."""
from pathlib import Path
import math,os,re,shutil,subprocess,sys,yaml
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
G=P/'work/private_game'
out=P/'review'/os.environ.get('M440_REVIEW','stopB2')/'game'
original=P/'review/ingame'
mount=P/'work/cand/cooked'
def setup():
    assert not G.exists()
    (G/'assets/worlds').mkdir(parents=True)
    for f in ['settings.ini','tools/run_game.py','build/game/openyamm']:
        shutil.copy2(repo/f,G)
    for d in ['engine','worlds/mm6','worlds/mm7','worlds/mm8']:
        subprocess.run(['cp','-al',repo/'assets_dev'/d,G/'assets'/d],check=True)
def shoot(name):
    old=name.startswith('old')
    dark='dark' in name
    fight='fight' in name
    folder=out/name
    folder.mkdir(exist_ok=True,parents=True)
    game_map,world,x,y,z,yaw=('6t5.blv','mm6',0,-2135,125,math.pi/2) if dark else ('out02.odm','mm8',0,-4800,81,math.pi)
    setting='debug.screenshot_tour_path'
    data=yaml.safe_load((original/('before_fight' if fight else 'before')/'tour.yml').read_text())
    data['output_dir']=str(folder)
    if 'level' in name:
        level=int(name[-1])
        setup=['render hud off','render grass off']+data['shots'][0]['commands']
        # At 1600 x 900 and a 60 degree vertical field, use the incoming switch boundaries.
        data['shots']=[]
        for i,px in enumerate([550,220,88]):
            if level not in (i,i+1):continue
            d=round(2.3702*154.3122744*(450*math.sqrt(3)/px+.5))
            # The straight retreat enters the waterfront house at the outermost boundary.
            a=math.radians(28) if px==88 else 0
            data['shots'].append(dict(name=f'bound_{px}',commands=setup if not data['shots'] else [],
                position=[round(-832+d*math.cos(a)),round(y-d*math.sin(a)),z],
                yaw=yaw-a,pitch=-math.atan(64/d),settle_seconds=2 if not data['shots'] else .8))
    elif dark:
        cmds=['render hud off']
        for k in range(3):
            cmds.extend([f'lua local c=evt.SummonMonstersById{{monster={31+k},count=1,radius=0,x={(k-1)*218},y={y+695},z={z},yawDegrees=270,hostile=false}} assert(c==1)','actor immobile last on'])
        data['shots']=[dict(name='close',commands=cmds,position=[0,y+120,z],yaw=yaw,pitch=.018,settle_seconds=3),
                       dict(name='near',position=[0,y,z],yaw=yaw,pitch=-.04,settle_seconds=1.5)]
    elif 'rest' in name:
        setting='debug.menu_input_tour_path'
        steps=[dict(wait=4),dict(console='render hud off'),dict(wait=.2)]
        cmds=[]
        for k in range(3):
            cmds.extend([f'lua local c=evt.SummonMonstersById{{monster={31+k},count=1,radius=0,x=-720,y={y+(k-1)*355},z={z},yawDegrees={k*90},hostile=false}} assert(c==1)',
                         'actor damage last 99999'])
        steps.append(dict(console='\n'.join(cmds)))
        for k in range(14):steps.extend([dict(capture=f'rest_{k:02d}'),dict(wait=.24)])
        steps.extend([dict(wait=3),dict(capture='rest_14')])
        data=dict(exit=True,steps=steps,output_dir=str(folder))
    elif fight:
        setting='debug.menu_input_tour_path'
        steps=[dict(wait=4),dict(console='render hud off'),dict(wait=.2)]
        for st in data['steps'][1:]:
            if 'key' in st:continue
            if 'text' in st:st={'console':st['text']}
            steps.append(st)
        for k in range(13,31):steps.extend([dict(capture=f'fight_{k:02d}'),dict(wait=.12)])
        data['steps']=steps
    else:
        data['shots'][0]['commands'].insert(0,'render hud off')
    tour=folder/'tour.yml'
    tour.write_text(yaml.safe_dump(data,sort_keys=False))
    command=[sys.executable,'-B',G/'run_game.py','--binary',G/'openyamm','--assets',G/'assets',
             '--settings',G/'settings.ini',P.name+'-'+name,'--world',world,'--map',game_map,
             '--position',str(x),str(y),str(z),'--yaw-radians',str(yaw),'--pitch-degrees','-18' if fight else '0',
             '--set','video.model_shadow_quality=3','--set','video.shadows=true','--set','debug.immortal=true','--set','video.vsync=true','--set',f'{setting}={tour}',
             '--warmup','2','--seconds','65']
    if 'level' in name:
        command.extend(['--set',f'debug.model_lod={level}','--set','video.field_of_view=60'])
    if 'rest' in name:
        command[command.index('--pitch-degrees')+1]='-12'
        command.extend(['--set','video.keep_corpses=true','--set','debug.time_scale=0.36'])
    if not old:command.extend(['--extra-mount',mount])
    log=folder/'render.log'
    with log.open('w') as stream:
        result=subprocess.run(command,cwd=G,env=dict(os.environ,SDL_AUDIODRIVER='dummy',OPENYAMM_START_MINIMIZED='1'),
                              stdout=stream,stderr=subprocess.STDOUT)
    run=re.search(r'^Isolated run: (.+)$',log.read_text(),re.M)
    if run and (Path(run[1])/'game.log').exists():shutil.copy2(Path(run[1])/'game.log',folder/'game.log')
    if 'rest' in name:
        assert (folder/'game.log').read_text().count('Actor damaged.')==3
    pictures=list(folder.glob('*.png'))
    print(name,result.returncode,len(pictures),flush=True)
    assert result.returncode==0 and pictures and (folder/'game.log').exists(),log
    assert min(f.stat().st_mtime_ns for f in pictures)>=tour.stat().st_mtime_ns,folder
if not G.exists():setup()
for name in sys.argv[1:]:shoot(name)
