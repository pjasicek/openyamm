#!/usr/bin/env bash
# Lane L9: copy an installed base GLB (and its props) into a rob_<family>_claude project under the base's lease, then
# hand the project back to its family lease. Never writes into a base project or assets_dev.
#   l9_copy_base.sh <family> <base identity world:name> <installed glb> <source export glb (must equal the installed)> \
#       [extra file to copy into base/ ...]
# Writes <project>/work/before/<stem>.glb, base/<stem>.glb, work/before_texpass/<stem>.glb, base/SHA256SUMS and the
# extra files into base/; the new family lease (token) goes to <project>/work/LEASE.txt.
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
fam=$1; base_id=$2; inst=$3; src=$4; shift 4
p=$repo/level_generation/creatures/rob_${fam}_claude
cw="python3 $repo/tools/creature_workspace.py"
stem=$(basename "$inst" .glb)
a=$(sha256sum "$inst" | cut -c1-64); b=$(sha256sum "$src" | cut -c1-64)
[[ "$a" == "$b" ]] || { echo "source export $src differs from the installed $inst" >&2; exit 1; }
mkdir -p "$p/work/before" "$p/work/before_texpass" "$p/base"
lease=$($cw claim --project "$p" --identity "$base_id" --owner rob_L9 --state work/base_lease.json)
tok=$(python3 -c "import json,sys;print(json.loads(sys.argv[1])['token'])" "$lease")
cp -p "$inst" "$p/work/before/$stem.glb"
cp -p "$src" "$p/base/$stem.glb"
cp -p "$src" "$p/work/before_texpass/$stem.glb"
for f in "$@"; do cp -rp "$f" "$p/base/"; done
sha256sum "$p/work/before/$stem.glb" "$p/base/$stem.glb" > "$p/base/SHA256SUMS"
$cw release --project "$p" --token "$tok"
$cw claim --project "$p" --identity "engine:rob_${fam}" --owner rob_L9 > "$p/work/LEASE.txt"
cat "$p/base/SHA256SUMS" "$p/work/LEASE.txt"
