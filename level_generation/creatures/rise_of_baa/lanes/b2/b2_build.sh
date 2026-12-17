#!/usr/bin/env bash
# Lane B2 (T->R): candidate of a family from its composed paints (b2_compose.py per paint, then b2_regions.py per
# paint and b2_tier_ramps.py for a colour-only skin), as rise_of_baa/scripts/l6_build.sh's one-primitive path (no head
# set: none of B2's families has one) with the B2 copies that read the layout from the texpass config:
#   b2_finalize.py (2K finals, gutter fill last) -> apply.py on work/before_texpass/<stem>.glb -> l6_add_tiers.py
#   (skin b on paint a takes textures/rob_b_ramps.json) -> export/rob_<family>.glb.
# Far LODs afterwards: l6_lod.sh (through heavyslot).
# Usage: b2_build.sh <family> "<paints>" <a paint> <b paint> <c paint>
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
B=$C/rise_of_baa/lanes/b2
f=$1; PAINTS=$2; PA=$3; PB=$4; PC=$5
P=$C/rob_${f}_claude
OUT=$P/export/rob_$f.glb
mkdir -p "$P/export" "$P/work/before"
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
python3 "$B/b2_finalize.py" "$f" $PAINTS | tail -1
python3 "$P/scripts/apply.py" "$P/work/before_texpass/$stem.glb" "$P/textures/rob_${PA}_final" "$P/work/applied.glb" \
    | tail -3
python3 "$S/l6_add_tiers.py" "$f" "$P/work/applied.glb" "$P/work/tiers0.glb" a="$PA" b="$PB" c="$PC"
# meshes with more primitives on the same paint (the hydra's heads): the same ramps on every primitive
python3 "$B/b2_share_ramps.py" "$f" "$P/work/tiers0.glb" "$P/work/tiers.glb" | tail -n 1
cp "$P/work/tiers.glb" "$OUT.tmp"
mv "$OUT.tmp" "$OUT"
sha256sum "$OUT"
