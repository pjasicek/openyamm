set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
url='http://127.0.0.1:8912/level_generation/creatures/mm8_m404_rework_codex/review/viewer/?t=0.56684&role=attack_melee&view=three-quarter#mm8_m404'
bash "$p/scripts/browser.sh" "$p/../claude_shared/check_viewer.mjs" "$url" 100 > "$p/review/viewer-check.json"
bash "$p/scripts/browser.sh" "$p/scripts/shots.mjs" > "$p/work/shots.log"
bash "$p/scripts/browser.sh" "$p/scripts/movie.mjs" > "$p/work/movie.log"
ffmpeg -v error -y -framerate 24 -i "$p/work/movie/%04d.jpg" -vf 'pad=ceil(iw/2)*2:ceil(ih/2)*2' -threads 3 -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart "$p/review/motion.mp4"
