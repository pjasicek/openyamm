#!/bin/bash
# all_poses.sh <character row> <out.png> [scratch dir]
# Five game runs (no weapon, sword, sword + small round shield, two-hander, two swords) with doll 1 showing the row,
# the doll cropped from each screenshot, side by side in one image. Windows/MSYS: run from the repo root.
# Several at a time only with a copy of the game under its own name each (BIN=build/game/openyamm_l1.exe): the script
# stops the games it started by their file name.
set -u
BIN=${BIN:-build/game/openyamm.exe}; EXE=$(basename "$BIN")
ROW=$1; OUT=$2; S=${3:-${TMPDIR:-/tmp}/all_poses_$ROW}
mkdir -p "$S"
PY=$(which python)
export PATH=/c/msys64/ucrt64/bin:$PATH
declare -A EQ=([none]="" [sword]="mainhand 2" [shield]="mainhand 2;offhand 1686" [two]="mainhand 6"
               [dual]="mainhand 2;offhand 4")
for k in none sword shield two dual; do
    C="$S/c_$k.txt"
    { echo "doll 1 portrait $ROW"; echo "doll 1 clear"
      IFS=';' read -ra items <<< "${EQ[$k]}"
      for it in "${items[@]}"; do [ -n "$it" ] && echo "doll 1 equip $it"; done
      echo "doll 1 show"; } > "$C"
    PNG="$S/shot_$k.png"; rm -f "$PNG"
    for try in 1 2 3; do
        # On Windows run_game.py's terminate() stops only the stdbuf wrapper: the game keeps running. Stop the
        # openyamm.exe processes this run started (new PIDs with our binary), and nothing else.
        before=$(powershell -NoProfile -c "(Get-Process ${EXE%.exe} -ErrorAction SilentlyContinue).Id" | tr -d '\r')
        "$PY" tools/run_game.py "allposes_${ROW}_$k" --visible --world mm6 --map oute3.odm \
            --binary "$BIN" --warmup 3 --seconds 14 --set debug.startup_console_file="$C" \
            --set debug.screenshot_path="$PNG" --set debug.screenshot_delay_seconds=7 > "$S/run_$k.log" 2>&1
        for pid in $(powershell -NoProfile -c "Get-CimInstance Win32_Process -Filter \"Name='$EXE'\" |
                Where-Object { \$_.CommandLine -like '*build\\game\\$EXE*' } |
                ForEach-Object { \$_.ProcessId }" | tr -d '\r'); do
            if ! grep -qx "$pid" <<< "$before"; then
                powershell -NoProfile -c "Stop-Process -Id $pid -Force"
            fi
        done
        [ -f "$PNG" ] && break
    done
    [ -f "$PNG" ] || echo "no screenshot for $k"
done
"$PY" - "$S" "$OUT" <<'PYEOF'
import sys
from PIL import Image, ImageDraw
s, out = sys.argv[1], sys.argv[2]
names = ['none', 'sword', 'shield', 'two', 'dual']
crops = []
for n in names:
    try:
        crops.append(Image.open(f'{s}/shot_{n}.png').convert('RGB').crop((1740, 150, 2240, 1100)))
    except FileNotFoundError:
        crops.append(Image.new('RGB', (500, 950), (60, 0, 0)))
sheet = Image.new('RGB', (500 * len(crops), 990), (20, 20, 20))
d = ImageDraw.Draw(sheet)
for i, (n, c) in enumerate(zip(names, crops)):
    sheet.paste(c, (500 * i, 40))
    d.text((500 * i + 10, 10), n, fill=(230, 230, 230))
sheet.save(out)
PYEOF
