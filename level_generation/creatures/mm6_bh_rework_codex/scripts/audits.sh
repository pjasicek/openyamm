#!/bin/bash
set -eu
c=../claude_shared
for version in "${@:-after}"; do
  dir=export; if [[ $version == before ]]; then dir=work/before_rework; fi
  python3 "$c/motion_audit.py" "$dir/mm6_bh.glb" --out "review/$version"
  python3 "$c/texture_quality.py" "$dir/mm6_bh.glb" --json "review/$version/texture.json" > "review/logs/texture_$version.log"
done
