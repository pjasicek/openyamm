set -eu
p=level_generation/creatures/mm7_m178_rework_codex
python3 "$p/scripts/viewer.py"
bash "$p/scripts/browser.sh"
cd "$p/work"
export TMPDIR="/proc/$$/cwd/tmp"
node ../scripts/shots.mjs --revision > ../review/revision1/pose-shots.log
python3 ../scripts/ribbons.py
python3 ../scripts/tier_pixels.py
