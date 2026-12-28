"""Private screenshots. Replace links atomically. Held frames live only in the temporary game copy."""
import math,os,subprocess,yaml,sys
from pathlib import Path
from tiers import P,A,R,path,rows
from glblib import Glb
G=P/'work/private_game'
out=P/'work/film'
models=G/'assets/worlds/mm6/models'
actors=models/'actors.yml'
env=dict(os.environ,SDL_AUDIODRIVER='dummy',OPENYAMM_START_MINIMIZED='1',TMPDIR=str(P/'work/tmp'))
def replace(target,data):
    temp=G/'change'
    temp.write_bytes(data)
    temp.replace(target)
moments=dict(raise_arm=('Attack',.4),slash=('Attack',.543),cast=('Cast',.43),hit=('Hit',.233),fall=('Death',.8),
             corpse=('Dead',0),walk=('Walk2',.2),run=('Sprint',.43))
def setup(kind):
    if kind.startswith('live_'):
        replace(actors,(A/path).read_bytes())
        replace(models/'mm6_natf.glb',(A/path).with_name('mm6_natf.glb').read_bytes())
        return
    replace(actors,rows().encode())
    for glb in R.glob('*.glb'):
        if glb.name=='mm6_natf.glb' and kind in ('day','dark','fall_day','fall_dark'):
            g=Glb(glb)
            g.freeze({'Still_'+k:v for k,v in moments.items()} if not kind.startswith('fall_') else {'Airborne':('Death',.5)})
            g.write(G/'still.glb')
            (G/'still.glb').replace(models/glb.name)
        else:replace(models/glb.name,glb.read_bytes())
def regression():
    key='mm6_peasant_f4_actor_model_tiers_share_the_native_height'
    log=P/'review/stop_b/height.log'
    with log.open('w') as f:
        p=subprocess.run([G/'openyamm','--asset-root',G/'assets','--world','mm6','--headless-run-regression-suite','actors'],cwd=G,env=dict(env,OPENYAMM_REGRESSION_FILTER=key),stdout=f,stderr=f,timeout=140)
    print('height',p.returncode,flush=True)
    assert p.returncode==0 and '[PASS] '+key in log.read_text()
def shoot(kind):
    setup(kind)
    if kind=='height':
        regression()
        return
    dark=kind.endswith('dark')
    looks=kind.split('_')[0] in ('looks','sprite','live')      # the three rows, the candidate / the original sprites / the installed model, same place and light
    level=int(kind[-1]) if kind.endswith(('2','3')) else 0
    world,x0,y0,z0,angle=('6t5.blv',0,-2135,125,90) if dark else ('oute3.odm',-3718,3246,1,192.456)
    yaw=math.radians(angle)
    def pos(d,s):
        return [round(x0+math.cos(yaw)*d-math.sin(yaw)*s),round(y0+math.sin(yaw)*d+math.cos(yaw)*s),z0]
    commands=['render hud off']
    shots=[]
    def spawn(actor,side,turn=0,d=520):
        x,y,z=pos(d,side)
        commands.extend([f'lua local c=evt.SummonMonstersById{{monster={actor},count=1,radius=0,x={x},y={y},z={z},yawDegrees={round((angle+180+turn)%360)},hostile=false}} assert(c==1)','actor immobile last on'])
    def shot(key,dist,side,pitch,cmd=(),d=520):
        shots.append(dict(name=kind+'_'+key,commands=(commands if not shots else [])+list(cmd),position=pos(d-dist,side),yaw=yaw,pitch=pitch,settle_seconds=3.0 if not shots else 1.15))
    if level:
        for i in range(3):spawn(604+i,175*(i-1))
        d=[0,0,710,1770][level]
        shot('range',d,0,-68/d)
        shot('detail',311,0,-.224)
    elif looks:
        if kind.startswith('sprite'):commands.append('render original_sprites x1')
        if dark:commands.append('lua evt.ApplyPartyBuff([[TorchLight]],3600)')
        n=[604,605,606]; step=150 if dark else 188
        for i in range(3):spawn(n[i],step*(i-1))
        if not dark:
            spawn(605,step*2,45); spawn(605,step*3,90); spawn(605,step*4,180); spawn(617,-step*2)
        shot('row',420,0,-.17)
        for i in range(3):shot(str(n[i]),232,step*(i-1),-.292)
        if not dark:
            for i,k in enumerate(('quarter','side','back')):shot(k,232,step*(2+i),-.292)
            shot('natm',260,-step*1.5,-.27)
            shot('face',62,0,-.015)
    elif kind in ('new','old'):
        for i in range(3):spawn(604+i,188*(i-1))
        spawn(605,376,43)
        spawn(605,564,90)
        if kind=='new':spawn(617,-376)
        for i in range(3):shot(str(604+i),232,188*(i-1),-.292)
        for i,x in enumerate([0,376,564]):shot('face'+str(i),62,x,[-.193,-.014,.196][i])
        if kind=='new':
            shot('family',239,-282,-.286)
            shot('male',232,-376,-.292)
    elif kind in ('day','dark'):
        if dark:commands.append('lua evt.ApplyPartyBuff([[TorchLight]],3600)')
        park=','.join(map(str,pos(4,110)))
        x,y,z=pos(520,0)
        first=118 if dark else 255
        for j,name in enumerate(moments):
            cmd=[f'lua assert(evt.SetMapActorPosition({first+j-1},{park}))'] if j else []
            cmd+=[f'lua local c,ids=evt.SummonMonstersById{{monster=606,count=1,radius=0,x={x},y={y},z={z},yawDegrees={round((angle+180)%360)},peaceful=true}} assert(c==1 and ids[1]=={first+j}) evt.PlayActorClip(ids[1],[[Still_{name}]],true)','actor immobile last on']
            pitch={'slash':-.31,'raise_arm':-.20,'cast':-.225,'fall':-.43,'corpse':-.494}.get(name,-.28)
            shot(name,267,0,pitch,cmd)
    elif kind.startswith('fall_'):
        if dark:commands.append('lua evt.ApplyPartyBuff([[TorchLight]],3600)')
        spawn(606,0)
        shot('early',267,0,-.31,[f'lua evt.PlayActorClip({118 if dark else 255},[[Airborne]],true)'])
    elif kind=='dusk':
        spawn(605,0)
        shot('shade',140,0,-.113,['time set 05:12'])
    elif kind=='shade':
        for i,turn in enumerate([0,75,160]):spawn(605,(i-1)*195,turn)
        for i in range(3):shot(str(i),140,(i-1)*195,-.113)
    else:raise ValueError(kind)
    tour=P/f'work/tmp/{kind}.yml'
    tour.write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,shots=shots),sort_keys=False))
    args=['python3','-B',str(G/'run_game.py'),'--binary',str(G/'openyamm'),'--assets',str(G/'assets'),'--settings',str(G/'settings.ini'),
          'natf-astra-'+kind,'--world','mm6','--map',world,'--position',str(x0),str(y0),str(z0),'--yaw-radians',str(yaw),'--pitch-degrees','0',
          '--set','debug.immortal=true','--set','video.model_shadow_quality=3','--set','video.vsync=true','--set',f'debug.model_lod={level}','--set','gameplay.enemy_health_bars=off',
          '--set',f'debug.screenshot_tour_path={tour}','--warmup','2','--seconds','85']
    with (P/f'work/{kind}.log').open('w') as log:
        subprocess.run(args,cwd=G,env=env,stdout=log,stderr=log,check=True)
    for j,item in enumerate(shots):assert (out/('%02d-'%(j+1)+item['name']+'.png')).stat().st_mtime>tour.stat().st_mtime,item['name']
    print(kind,'done',flush=True)
for task in sys.argv[1:]:shoot(task)
