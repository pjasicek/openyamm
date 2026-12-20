"""Capture live tier bindings at the projected switch distances and compare coarse and fine sunlight shadows."""
from common import *
import subprocess,yaml,numpy as np,shutil
sys.path.insert(0,str(REPO/'tools/mm_export'))
from map_export import parse_odm_file
side,quality=sys.argv[1:];out=P/f'review/game/{side}/sun-shadow-{quality}';out.mkdir(exist_ok=True)
root=P/'work/stage/roots'/side;body=root/'worlds/mm6/models/mm6_spi1.glb'
tiers=json.loads((P/'review/tiers.json').read_text())
ref=next(x for x in json.loads((P/'review/switches.json').read_text()) if x.get('tier')=='A' and x['version']==side and x['clip']=='Standing')
diam=ref['diameter'];start_camera=(-9728,-10955,161);camera=np.array(start_camera)
terrain=np.array(parse_odm_file(REPO/'assets_dev/worlds/mm6/maps/oute3.odm')['payload']['height_map']).reshape(128,128)*32
def height(x,y):
    i,j=x/512+64,64-y/512
    a,b=int(i),int(j)
    return int(round((1-i+a)*((1-j+b)*terrain[b,a]+(j-b)*terrain[b+1,a])+(i-a)*((1-j+b)*terrain[b,a+1]+(j-b)*terrain[b+1,a+1])))
steps=[]
def con(*commands):steps.append(dict(console=list(commands)))
def mark(name):steps.append(dict(capture=name))
con('render hud off','actor kill 12000','lua for i=0,499 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end')
for t in tiers:con(f"actor spawn {t['id']} 1 -9728 -10500 160 friendly",'actor immobile last on')
def pose(px):
    # Three distinct sight lines keep the three unscaled bindings inside the frame.
    if px<=180:
        # Past the village gate the walls hide the outer lanes. These flat, open native cells have no structures.
        camera[:]=[14336,12800,97]
        con('tp 14336 12800 97 1.57079633 -2')
    for i,t in enumerate(tiers):
        scale=t['model_scale'];dist=scale*diam*(.5+(360/np.tan(np.pi/6))/px)
        lateral=(i-1)*(.36 if px<=180 else .52)
        dx,dy=np.array([lateral,1])/np.sqrt(1+lateral**2)*dist
        x,y=np.round(camera[:2]+[dx,dy]).astype(int)
        con(f"lua for i=499,0,-1 do if evt.GetMapActorMonsterId(i)=={t['id']} then evt.SetMapActorPosition(i,{x},{y},{height(x,y)}) evt.FaceActorTo(i,{camera[0]},{camera[1]},{camera[2]}) evt.PlayActorClip(i,[[Standing]],true) break end end")
for px,levels in ((570,range(4)),(450,[0,1]),(180,[1,2]),(72,[2,3])):
    if quality=='1' and px!=570:continue
    pose(px)
    for l in levels:
        con(f'render lod {l}');mark(f'px{px}_lod{l}')
    if px==570:
        con('render lod -1');mark('auto')
tour=out/'tour.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,steps=steps),sort_keys=False))
args=[REPO/'tools/run_game.sh','--isolated',f'a20-spider-lod-{side}-{quality}','--assets',root,'--world','mm6','--map','oute3.odm','--position',*map(str,start_camera),'--yaw-radians','1.57079633','--pitch-degrees','-8','--warmup','0','--seconds','90','--set','video.resolution=1280x720','--set','video.window_mode=windowed','--set','video.shadows=true','--set','video.model_shadow_quality='+quality,'--set','debug.actor_models=true','--set','debug.immortal=true','--set','gameplay.enemy_health_bars=off','--set','debug.menu_input_tour_path='+str(tour)]
with (out/'launch.log').open('w') as f:subprocess.run(args,cwd=REPO,stdout=f,stderr=subprocess.STDOUT,check=True)
run=Path((out/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0])
for f in ['game.log','run.json']:shutil.copyfile(run/f,out/f)
log=(out/'game.log').read_text()
assert 'Lua failed' not in log and 'Actor model load failed' not in log
assert log.count('Menu tour: saved screenshot:')==sum('capture' in x for x in steps)
assert json.loads((out/'run.json').read_text())['assets']==str(root)
save(out/'receipt.json',dict(sha256=sha(body),projection='60 degree vertical field of view, 720 px, Euclidean bounds diameter',tier_ids=[634,635,636],shadow_quality=int(quality),map='oute3.odm',distances='Village approach at 570/450 px, open New Sorpigal ground at 180/72 px' if quality=='3' else 'Village approach',captures={s.name:sha(s) for s in out.glob('*.png')}))
