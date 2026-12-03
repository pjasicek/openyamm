#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
project="$PWD";repo=$(cd ../../.. && pwd);dest="$project/review/walk"
mkdir -p "$dest/live_wander"
python3 - <<'END'
from pathlib import Path
import yaml
p=Path('review/walk')
arena=yaml.safe_load((p/'wander.arena.yml').read_text())
arena['party'].update(position=[3900,3650,1],yaw=1.5708,pitch=-.12)
(p/'wander-camera.arena.yml').write_text(yaml.safe_dump(arena,sort_keys=False))
END
export TMPDIR="$project/work/tmp"
"$repo/tools/run_game.sh" --isolated wander-m372-female-live --world mm7 --map 7d05.blv --assets "$project/work/runtime_root" --warmup 1 --seconds 7 --set gameplay.enemy_health_bars=off --set debug.actor_models=true --set "debug.ai_arena_path=$dest/wander-camera.arena.yml" --set "debug.screenshot_path=$dest/live_wander/wander.png" --set debug.screenshot_delay_seconds=.15 --set debug.screenshot_burst_count=18 --set debug.screenshot_burst_interval_ms=175 >"$dest/game-wander.log" 2>&1
run=$(sed -n 's/^Isolated run: //p' "$dest/game-wander.log")
cp "$run/run.json" "$dest/wander-run.json"
rg -i 'screenshot|main=Walk2|actor model load failed' "$run/game.log" >"$dest/game-wander-capture.log"
test "$(find "$dest/live_wander" -name '*.png'|wc -l)" -eq 18
python3 - <<'PY'
from pathlib import Path
from PIL import Image,ImageDraw
d=Path('review/walk');files=sorted((d/'live_wander').glob('*.png'));out=Image.new('RGB',(3*380,2*270),'#303438')
for i,f in enumerate(files[::3]):
 im=Image.open(f);w,h=im.size;im=im.crop((w//2-475,h//2-200,w//2+475,h//2+200));im.thumbnail((380,246))
 x=i%3*380;y=i//3*270;out.paste(im,(x,y+20));ImageDraw.Draw(out).text((x+4,y+2),f.stem,fill='white')
out.save(d/'game-wander.jpg',quality=96)
PY
