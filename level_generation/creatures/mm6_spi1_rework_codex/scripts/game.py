"""One fixed camera in 6d02. Record three mounted actors with the engine's fixed-step, 1× recorder."""
from common import *
import yaml,subprocess,shutil,os,re
side=sys.argv[1]
out=P/'review/game'/side
out.mkdir(exist_ok=True)
root=P/'work/stage/roots'/side
body=root/'worlds/mm6/models/mm6_spi1.glb'
assert Glb(body).json['asset']['extras']['openyamm_cooked']['source_sha256']==sha(OLD if side=='before' else OUT)
steps=[]
def con(*c):steps.append({'console':list(c)})
def each(code):
    return 'lua local seen={} for i=499,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>=634 and n<=636 and not seen[n] then seen[n]=true local px,py,pz=evt.GetMapActorPosition(i) '+code+' end end assert(seen[634] and seen[635] and seen[636])'
def spawn(x,spacing,friendly):
    commands=[f'actor spawn {n} 1 {x} {-17750+(635-n)*spacing} 752'+(' friendly' if friendly else '') for n in range(634,637)]
    con(*commands,each(f'evt.SetMapActorPosition(i,{x},-17750+(635-n)*{spacing},752)'))
def hide():
    con('lua for i=0,499 do if evt.GetMapActorMonsterId(i) then evt.SetMonsterBit(i,65536,true) end end')
def mark(label):
    con(each(f'print([[A20_{label}]],n,i,px,py,pz)'))
con('render hud off','loc','arena trace on','arena anim on','arena overlay off','lua evt.ApplyPartyBuff([[TorchLight]],3600)')
con('actor kill 12000')
hide()
spawn(16530,185,True)
con(each('evt.FaceActorTo(i,16000,-17750,752)'))
# Allow native friendly AI to choose its wander cycle. Record the actor positions as well as the video.
con(f'video start {out}/encounter.mp4 30','video status')
mark('WANDER_START')
for i in range(15):
    steps.append({'wait':1.});mark(f'WANDER_{i+1}')

con('video status')
hide()
spawn(16900,210,False)
con('video status')
mark('CHASE_START')
for i in range(3):
    steps.append({'wait':.48});mark(f'CHASE_{i+1}')

steps.append({'wait':1.0});con('video status','video stop','arena dump 500')
steps.append({'wait':.7})
hide()
for n in range(634,637):
    con(f'actor spawn {n} 1 16435 {-17750+(635-n)*155} 752 friendly','actor immobile last on')
con(each('evt.SetMapActorPosition(i,16435,-17750+(635-n)*155,752)'))
for c,delay in [('Standing',0),('Walk2',0),('Attack',.092),('Hit',0),('Dead',0)]:
    con(each(f'evt.FaceActorTo(i,16000,-17750,752) evt.PlayActorClip(i,[[{c}]],true)'))
    if delay:steps.append({'wait':delay})
    steps.append({'capture':c.lower()})
tour=out/'tour.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated','a20-spider-'+side,'--assets',root,'--world','mm6','--map','6d02.blv','--position','16000','-17750','752','--yaw-radians','0','--pitch-degrees','-4','--warmup','0','--seconds','150',
    '--set','video.resolution=1280x720','--set','video.window_mode=windowed','--set','debug.time_scale=1','--set','debug.actor_models=true','--set','debug.immortal=true','--set','video.shadows=true','--set','video.model_shadow_quality=3','--set','gameplay.enemy_health_bars=off','--set','debug.menu_input_tour_path='+str(tour)]
with (out/'launch.log').open('w') as f:subprocess.run(args,cwd=REPO,stdout=f,stderr=subprocess.STDOUT,check=True)
run=Path((out/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
for name in ['game.log','run.json']:shutil.copyfile(run/name,out/name)
log=(out/'game.log').read_text();assert 'Lua failed' not in log and 'Actor model load failed' not in log
assert json.loads((out/'run.json').read_text())['assets']==str(root)
# Use one recording session so the readback drain cannot swallow the second video start.
counts=[int(n) for n in re.findall(r'Menu tour console: > video status\nMenu tour console: [^\n]*?([0-9]+) frames written',log)]
assert len(counts)==4,counts
for label,(first,last) in zip(('wander','chase'),[counts[:2],counts[2:]]):
    assert last-first>25
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(out/'encounter.mp4'),'-vf',f'trim=start_frame={first}:end_frame={last},setpts=PTS-STARTPTS','-c:v','libx264','-threads','2','-crf','16','-movflags','+faststart',str(out/(label+'.mp4'))],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',str(min(.65,(last-first)/60)),'-i',str(out/(label+'.mp4')),'-frames:v','1','-threads','1',str(out/(label+'.png'))],check=True)
for name in ['wander.mp4','chase.mp4']+[s['capture']+'.png' for s in steps if 'capture' in s]:assert (out/name).stat().st_size>10000,name
save(out/'receipt.json',dict(mount_sha256=sha(body),source_sha256=sha(OLD if side=='before' else OUT),map='6d02.blv',tiers=[634,635,636],captures={f.name:sha(f) for f in out.iterdir() if f.suffix in {'.png','.mp4','.yml','.log','.json'} and f.name not in {'receipt.json','gait-rates.json'}}))
