#!/usr/bin/env bash
# Lane B3 (T2R): the shared L6/T2R scripts read work/uv_rob1.npz (body) and work/uv_head1.npz (head) by name. Where the
# chosen layout came from a later run, move that name's rejected run (npz, report, logs, upload GLB) to
# work/rejected_layouts/ and copy the chosen npz under the canonical name (identical bytes; the upload sent to Meshy
# keeps its own name). Then point the texpass config at the canonical name.
# Usage: b3_layout_alias.sh <family> <texpass json> <canonical: uv_rob1|uv_head1> <chosen: e.g. uv_rob4>
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
f=$1; cfg=$2; canon=$3; chosen=$4
P=$C/rob_${f}_claude
R=$P/work/rejected_layouts
mkdir -p "$R"
[[ -f $P/work/$chosen.npz ]] || { echo "no $chosen"; exit 1; }
for x in "work/$canon.npz" "work/${canon}_report.json" "work/$canon.log" "work/${canon}_blender.log" \
         "texturing/${canon}_body_upload.glb"; do
    if [[ -f $P/$x ]]; then
        mv "$P/$x" "$R/"
        echo "moved $x"
    fi
done
cp "$P/work/$chosen.npz" "$P/work/$canon.npz"
cp "$P/work/${chosen}_report.json" "$P/work/${canon}_report.json"
python3 "$C/rise_of_baa/scripts/b3_texpass_layout.py" "$P/$cfg" "$canon" "$chosen"
sha256sum "$P/work/$canon.npz" "$P/work/$chosen.npz" | cut -c1-16
