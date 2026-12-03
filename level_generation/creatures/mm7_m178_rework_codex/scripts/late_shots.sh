set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
cd "$p/work"
export TMPDIR="/proc/$$/cwd/tmp"
node "$p/scripts/shots.mjs" --worst > "$p/review/logs/worst-shots.txt"
