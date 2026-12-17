#!/usr/bin/env bash
# Lane L6, wave-1 R families: copy each installed base (and its installed props) into the family project's base/ and
# work/before/, record sha256, and run texture_quality.py on the base's UVs. Read only on assets_source; never writes
# into a base project. Usage: l6_copy_bases.sh <family> [...]   (servant devotee prophet recruit crossbowman)
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
c=$repo/level_generation/creatures
declare -A WORLD=([servant]=mm7 [devotee]=mm6 [prophet]=mm7 [recruit]=mm7 [crossbowman]=mm7)
declare -A STEM=([servant]=mm7_m274 [devotee]=mm6_sor1 [prophet]=mm7_m174 [recruit]=mm7_m226 [crossbowman]=mm7_m154)
for f in "$@"; do
  p=$c/rob_${f}_claude
  w=${WORLD[$f]}
  s=${STEM[$f]}
  mkdir -p "$p/base" "$p/work/before" "$p/review/uv_base"
  for g in "$repo/assets_source/worlds/$w/models/$s"*.glb; do
    cp -p "$g" "$p/base/"
    cp -p "$g" "$p/work/before/"
  done
  (cd "$p/base" && sha256sum ./*.glb > SHA256SUMS)
  echo "== $f ($w/$s)"
  cat "$p/base/SHA256SUMS"
  python3 "$c/claude_shared/texture_quality.py" "$p/base/$s.glb" --json "$p/review/uv_base/texq_base.json" \
      --heatmap "$p/review/uv_base/base" > "$p/review/uv_base/texq_base.log"
  cat "$p/review/uv_base/texq_base.log"
done
