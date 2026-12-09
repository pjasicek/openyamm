"""Measure live colour and cascade selections in the privately linked desktop game."""
import argparse
import hashlib
import struct
import json
import math
import os
import shutil
import subprocess
from pathlib import Path
import yaml

project = Path(__file__).resolve().parents[2]
repo = project.parents[2]
review = project / 'review/review1'
camera = (-9728, -11319, 161)
parser = argparse.ArgumentParser()
parser.add_argument('version', choices=['before', 'after', 'mobile','signed'])
parser.add_argument('tier', type=int)
parser.add_argument('quality', type=int)
parser.add_argument('--probe', action='store_true')
parser.add_argument('--shadow',action='store_true')
parser.add_argument('--matched',action='store_true')
parser.add_argument('--final',action='store_true')
parser.add_argument('--edges',choices=['near','far'])
parser.add_argument('--contact',action='store_true')
parser.add_argument('--sweep',action='store_true')
parser.add_argument('--refine-edges',action='store_true')
parser.add_argument('--shadow-pair', action='store_true')
parser.add_argument('--texel-sweep', action='store_true')
args = parser.parse_args()
name = f"{args.version}-{args.tier}-q{args.quality}" + ('-held-probe' if args.probe else '')
if args.shadow:name+='-shadow'
if args.matched:name+='-matched'
if args.final:name+='-final'
if args.edges:name+='-edges-'+args.edges
if args.contact:name+='-contact'
if args.sweep:name+='-sweep'
if args.refine_edges:name+='-refined'
if args.shadow_pair:name+='-shadow-pair'
if args.texel_sweep:name+='-256-sweep'
out = review / 'game' / name
out.mkdir(parents=True, exist_ok=True)
steps = []
def console(command):
    steps.append({'console': command})
def capture(label):
    steps.append({'capture': label})
console('render hud off')
console('actor kill 12000')
console('lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end')
x,y,z = camera
console(f'actor spawn {args.tier} 1 {x} {y+550} {z} friendly')
console('actor immobile last on')
actor = f'for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={args.tier} then '
console(f'lua {actor}evt.PlayActorClip(i,[[Standing]],[[hold]]) break end end')
steps.append({'wait':3.0})
def move(distance, role=None, heading='front'):
    tx = x if heading=='front' else x+300
    ty = y if heading=='front' else y+distance+350
    play=f'evt.PlayActorClip(i,[[{role}]],true)' if role else ''
    console(f'lua {actor}evt.SetMapActorPosition(i,{x},{y+distance},{z}) evt.FaceActorTo(i,{tx},{ty},0) {play} break end end')
if args.probe:
    for dist in [350,550,1100,2600,5000]:
        move(dist)
        capture(f'probe-{dist}')
elif args.contact:
    dist=420
    for role,heading in [('Walking','back'),('Attack','front'),('Cast','front'),('Dead','back')]:
        move(dist,role,heading)
        console(f'lua {actor}local x,y,z=evt.GetMapActorPosition(i) local f=assert(evt.FloorHeight(x,y,z)) evt.SetMapActorPosition(i,x,y,f) print([[HRP_CONTACT]],i,x,y,f) break end end')
        if role in ('Attack','Cast'):steps.append({'wait':(1.181 if role=='Attack' else 1.09)-.7})
        console('render freeze on')
        capture(role+'-grounded')
        console(f'lua {actor}local x,y,z=evt.GetMapActorPosition(i) local f=assert(evt.FloorHeight(x,y,z)) print([[HRP_GROUND_CHECK]],i,z,f) assert(math.abs(z-f)<1) break end end')
        console('render freeze off')
elif args.shadow_pair:
    for role,heading in [('Standing','back'),('Attack','front'),('Dead','back')]:
        move(3350,role,heading)
        if role=='Attack':steps.append({'wait':1.181-.35})
        console('render freeze on')
        capture(role+'-auto')
        console('render lod 3')
        capture(role+'-L3')
        console('render lod -1')
        console('render freeze off')
elif args.edges:
    # Screen aspect changes the native orthographic cascade fit. Native actor scale stays 100.
    stations=[350] if args.edges=='near' else [1150,3350,3750]
    if args.refine_edges:stations=[350,420] if args.edges=='near' else [1150,1240]
    for dist in stations:
        for i,(role,dx,dy) in enumerate([('Walking',0,-400),('Running',350,350),('Death',-350,350),('Attack',0,-400),('Standing',350,-350)]):
            console(f'lua {actor}evt.SetMapActorPosition(i,{x},{y+dist},{z}) evt.FaceActorTo(i,{x+dx},{y+dist+dy},0) evt.PlayActorClip(i,[[{role}]],true) break end end')
            steps.append({'wait':1.9})
            capture(f'{role}-{dist}-{i}')
elif args.shadow:
    # Each active orthographic cascade supplies its own texel density independently of camera LOD.
    for dist in [420,1050,2300]:
        for role,heading in [('Walking','back'),('Attack','front'),('Cast','front'),('Death','back'),('Dead','back')]:
            move(dist,role,heading)
            if role in ('Attack','Cast'):
                steps.append({'wait':(1.181 if role=='Attack' else 1.09)-.35})
            console('render freeze on')
            capture(f'{role}-{heading}-{dist}')
            console('render freeze off')
            if role in ('Walking','Death') and args.version=='after':steps.append({'wait':2.2})
else:
    ref = json.loads((review / 'calibration.json').read_text())['after' if args.matched else args.version]
    def distance(px):
        # Account for the measured, range-dependent posed bounds at each probe station.
        from numpy import interp
        stations=[350,550,1100,2600,5000]
        d=ref['diameter']
        for _ in range(5):
            dist=math.sqrt(max(1,(d*(.5+ref['focal']/px))**2-ref['cross2']))-ref['along']
            d=interp(dist,stations,[row[0] for row in ref['observations']])
        return round(dist)
    if args.sweep:
        stations={180:(205,199,193,187,181,175,169,163),72:(89,85,81,77,73,69,65,61)}
        for px,values in stations.items():
            for value in values:
                move(distance(value))
                capture(f'sweep-{px}-{value}-auto')
        for px,values in stations.items():
            near=1 if px==180 else 2
            for value in values:
                move(distance(value))
                console('render freeze on')
                for level in [near,near+1]:
                    console(f'render lod {level}')
                    capture(f'sweep-{px}-{value}-L{level}')
                console('render lod -1')
                console('render freeze off')
    else:
        for direction, boundaries in [('down', [(450,0),(180,1),(72,2)]),('up',[(88,2),(220,1),(550,0)])]:
            if args.version=='signed' and direction=='up':continue
            for px, near in boundaries:
                for side in ['pre','post']:
                    sign = (1 if direction=='down' else -1)*(1 if side=='pre' else -1)
                    move(distance(px*(1+(.055 if px==72 else .035)*sign)))
                    console('render freeze on')
                    prefix=f'{direction}-{px}-{side}'
                    capture(prefix+'-auto')
                    if side=='post':
                        for level in [near,near+1]:
                            console(f'render lod {level}')
                            capture(prefix+f'-L{level}')
                        # Restore the actual post-crossing level before handing state back to auto.
                        console(f"render lod {near+(direction=='down')}")
                        console('render lod -1')
                    console('render freeze off')
        for role,heading in [('Walking','back'),('Attack','front'),('Cast','front'),('Dead','back')]:
            if args.version=='signed':continue
            move(distance(470),role,heading)
            if role in ('Attack','Cast'):
                steps.append({'wait':(1.181 if role=='Attack' else 1.09)-.35})
            console('render freeze on')
            for level in range(4):
                console(f'render lod {level}')
                capture(f'{role}-{heading}-L{level}')
            console('render lod -1')
            console('render freeze off')
tour = out / 'tour.yml'
tour.write_text(yaml.safe_dump(dict(exit=True,steps=steps,output_dir=str(out)),sort_keys=False))
binary = project/'work/review1/instrument/openyamm'
root = project/'work/roots'/('after' if args.version in ('mobile','signed') else args.version)
mounted={'mobile':'android','signed':'signed-cook'}
extra=project/'work/review1'/mounted[args.version] if args.version in mounted else None
textures=(extra or root)/'worlds/mm6/models' 
def sha(path):
    with path.open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
model=(extra if args.version=='signed' else root)/'worlds/mm6/models/mm6_hrp.glb'
with model.open('rb') as stream:
    length=struct.unpack_from('<I',stream.read(20),12)[0]
    doc=json.loads(stream.read(length))
source=project/('work/before_rework/mm6_hrp.glb' if args.version=='before' else 'export/mm6_hrp.glb')
if args.version=='signed':source=project/'work/review1/signed.glb'
receipt=dict(root=str(root),extra=str(extra) if extra else None,cook=sha(model),source=sha(source),binary=sha(binary),actor_binding=sha(root/'worlds/mm6/models/actors.yml'),
             textures={i['uri']:sha(textures/i['uri']) for i in doc['images']})
(out/'input.json').write_text(json.dumps(receipt,indent=2))
cmd = [repo/'tools/run_game.sh','--isolated','hrp-'+name,'--binary',binary,'--assets',root,'--world','mm6',
       '--map','oute3.odm','--position',*map(str,camera),'--yaw-radians','1.570796327','--pitch-degrees','0',
       '--warmup','0','--seconds','160']
resolution={'near':'1800x900','far':'1664x900'}.get(args.edges,'1600x900')
if args.shadow_pair:resolution='1664x900'
if args.texel_sweep:resolution='1872x900'
if args.refine_edges:resolution={'near':'1832x900','far':'1696x900'}[args.edges]
for setting in ['video.resolution='+resolution,'video.shadows='+('false' if args.shadow_pair and args.quality==0 else 'true'),f'video.model_shadow_quality={max(1,args.quality)}',
                'debug.immortal=true','debug.actor_models=true','video.surface_materials=true',
                'gameplay.enemy_health_bars=off',f'debug.menu_input_tour_path={tour}']:
    cmd += ['--set', setting]
if extra:cmd += ['--extra-mount',extra]
env=os.environ.copy()
if not args.sweep and args.tier==558 and args.quality==2 and args.version in ('signed','mobile','after'):
    cmd[cmd.index('--binary')+1]=Path(__file__).with_name('trace_textures.sh')
    env['A10_TEXTURE_OPEN_LOG']=str(out/'texture-opens-all.log')
with (out/'launcher.log').open('w') as stream:
    process=subprocess.run(cmd,cwd=repo,stdout=stream,stderr=subprocess.STDOUT,env=env)
run=Path((out/'launcher.log').read_text().split('Isolated run: ')[1].splitlines()[0])
for f in ['game.log','run.json','launch-settings.ini']:
    if (run/f).exists(): shutil.copyfile(run/f,out/f)
process.check_returncode()
engine=(out/'game.log').read_text()
assert 'Lua failed' not in engine and 'Actor model load failed' not in engine
assert all((out/(s['capture']+'.png')).exists() for s in steps if 'capture' in s)

raw=out/'texture-opens-all.log'
if raw.exists():
    entries=[l for l in raw.read_text().splitlines() if str(textures/'textures') in l and '.oytex' in l and '= -1' not in l]
    (out/'texture-opens.log').write_text('\n'.join(entries)+'\n')
    assert entries,'No file-open evidence for the requested asset mount'
    raw.unlink()
