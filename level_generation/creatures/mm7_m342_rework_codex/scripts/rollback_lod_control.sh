#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
project="$PWD";repo=$(cd ../../.. && pwd);arena="$project/review/arena"
export TMPDIR="$project/work/tmp"
python3 - <<'PY'
from pathlib import Path
import yaml,hashlib
p=Path('review/arena')
old=Path('work/before_rework/runtime/mm7_m342.glb')
assert hashlib.sha256(old.read_bytes()).digest()==hashlib.sha256(Path('../../../assets_dev/worlds/mm7/models/mm7_m342.glb').read_bytes()).digest()
tour=yaml.safe_load((p/'forced_lods.yml').read_text())
tour['shots']=[s for s in tour['shots'] if '_349_' in s['name']];tour['output_dir']='before_lod_control'
(p/'before_lod_control.yml').write_text(yaml.safe_dump(tour,sort_keys=False))
PY
"$repo/tools/run_game.sh" --isolated arena-m342-rollback-levels --world mm7 --map 7d05.blv --assets "$repo/assets_dev" --warmup 1 --seconds 45 --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set video.shadows=true --set "debug.ai_arena_path=$arena/arena.yml" --set "debug.screenshot_tour_path=$arena/before_lod_control.yml" >"$arena/before_lod_control.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$arena/before_lod_control.log")
cp "$run/run.json" "$arena/before_lod_run.json"
python3 - <<'PY'
from pathlib import Path
from PIL import Image,ImageDraw
p=Path('review/arena');out=Image.new('RGB',(800,410),'#27292d');draw=ImageDraw.Draw(out)
for lev in range(4):
 for row,(side,root) in enumerate([('rollback','before_lod_control'),('candidate','forced_lods')]):
  im=Image.open(next((p/root).glob(f'*-near_349_lod{lev}.png')))
  x=200*lev;y=row*205;out.paste(im.crop((700,261,900,444)),(x,y+21));draw.text((x+4,y+3),f'{side}  LOD{lev}',fill='white')
out.save(p/'349_levels_before_after.jpg',quality=97)
assert len(list((p/'before_lod_control').glob('*.png')))==8
PY
