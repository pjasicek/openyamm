"""Use the engine tour with a private cook; retain evidence of the files opened by the running game."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import time
import yaml

P=Path(__file__).resolve().parents[1]
ROOT=P.parents[2]
arena=P/'review/arena_mm7'
stage=P/'work/stage'
dest=arena/'review1'
dest.mkdir(exist_ok=True)
tour=yaml.safe_load((arena/'before.yml').read_text())
tour['output_dir']=str(dest)
spec=arena/'review1.yml'; spec.write_text(yaml.safe_dump(tour,sort_keys=False))
files=sorted((P/'export').glob('mm7_m398*.glb'))
mounts=[stage/'worlds/mm7/models'/f.name for f in files]
for path in mounts:
    assert path.samefile(P/'work/cook-output/worlds/mm7/models'/path.name)
    installed=ROOT/'assets_dev/worlds/mm7/models'/path.name
    assert not installed.exists() or not path.samefile(installed)
trace=dest/'model-opens.txt'
cmd=['strace','-f','-qq','-s','300','-e','trace=openat,openat2','-o',str(trace)]
for path in mounts: cmd+=['-P',str(path)]
cmd += [str(ROOT/'tools/run_game.sh'),'--isolated','a6-review1','--assets',str(stage),'--world','mm7','--map','7d05.blv',
        '--warmup','1','--seconds','50','--set','gameplay.enemy_health_bars=off','--set','debug.actor_models=true',
        '--set','debug.ai_arena_path='+str(arena/'arena.yml'),'--set','debug.screenshot_tour_path='+str(spec)]
started=time.time_ns()
with (dest/'game.log').open('w') as stream:
    subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT,check=True)
opened=trace.read_text()
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
pngs=sorted(dest.glob('*tier_*.png'))
assert len(pngs)==3 and all(f.stat().st_size>10000 and f.stat().st_mtime_ns>=started for f in pngs)
assert all(path.name in opened for path in mounts), opened[-400:]
run=Path((dest/'game.log').read_text().split('Run record: ')[-1].strip())
record=json.loads(run.read_text())
assert record['status']=='completed' and Path(record['request']['assets']).samefile(stage)
opens=[line for line in opened.splitlines() if line.split() and line.split()[0]==str(record['pid']) and re.search(r'= [0-9]+$',line)]
assert all(any(str(path) in line for line in opens) for path in mounts), (record['pid'],opened[-1500:])
evidence=dict(source_sha256={f.name:sha(f) for f in files},mounted_cooked_sha256={f.name:sha(f) for f in mounts},
              capture_sha256={f.name:sha(f) for f in pngs},run_record=str(run.relative_to(P)),
              game_pid=record['pid'],game_sha256=record['binary_sha256'],asset_root=str(stage))
(dest/'receipt.json').write_text(json.dumps(evidence,indent=2)+'\n')
from PIL import Image,ImageDraw,ImageFont
sheet=Image.new('RGB',(1080,820),'#191d21')
labels=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
for row,folder in enumerate((arena/'before',dest)):
    for i,path in enumerate(sorted(folder.glob('*tier_*.png'))):
        with Image.open(path) as shot:
            w,h=shot.size
            crop=shot.crop((int(.32*w),int(.11*h),int(.68*w),int(.84*h)))
            crop.thumbnail((354,380))
            x=360*i+(360-crop.width)//2;y=410*row+27
            sheet.paste(crop,(x,y))
        labels.text((360*i+9,410*row+4),f'Skeleton Warrior {chr(65+i)}   /   '+('Original' if row==0 else 'Candidate'),font=font,fill='white')
sheet.save(dest/'tiers.png')
