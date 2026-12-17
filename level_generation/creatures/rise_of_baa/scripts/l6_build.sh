#!/usr/bin/env bash
# Lane L6 (R families after the soldier pilot): candidate from the composed paints (l6_compose.py per paint first):
# regions + ramps per paint, final maps with gutter fill, apply (new layout, LOD1 projected, far maps of skin a's
# paint), per-skin materials, export/rob_<family>.glb. Far LODs are repaired afterwards (l6_lod.sh).
# Optional scripts/cut_pieces.txt cuts base pieces after the paint (l6_cut_pieces.py).
# Optional 1K head set (only when the project has texpass_head.json AND textures/<L6_HEAD_PREFIX>_<h>_final_basecolor.png
# for every skin's head paint h; l6_head_paint.sh writes them): the body base colour drops to 1K (l6_finalize.py
# --body-1k writes textures/rob_<p>_final1k_*, the 2K rob_<p>_final_* stay untouched); body apply, then l6_head_split.py on the applied GLB, then TEXPASS=texpass_head.json apply.py with skin a's
# head maps (head layout work/uv_head1.npz, LOD1 head projected, far head maps transferred), then l6_add_tiers.py
# heads=... (per-skin head maps, the body's ramps). Without them the build is exactly the one-primitive build.
# Environment (all optional; unset = the normal build):
#   L6_HEADS="<h a> <h b> <h c>"   head paint per skin (default: the skins' body paints)
#   L6_HEAD_PREFIX=rob_head          head map prefix in textures/ (a stand-in dry run uses its own)
#   L6_TAG=<suffix>                  work file suffix (work/applied<tag>.glb, tiers<tag>.glb, ...), for side builds
#   L6_OUT=<path>                    output GLB instead of export/rob_<family>.glb
#   L6_CUT_REPORT=<path>             cut report instead of review/cut_pieces_report.json
# Optional scripts/grip_fix.sh <in glb> <out glb> (grip fixes: clip channels, socket translation, finger weights; owned
# by the grip work, only called here) runs last, after the cut and before the copy to the output, so a rebuild from
# before_texpass keeps the grip. Optional scripts/corpse_fix.sh <in glb> <out glb> (audit lane F2: the Death and Dead
# keys solved by rise_of_baa/scripts/corpse_fix.py) runs after it.
# Usage: l6_build.sh <family> "<paints, e.g. a or b c>" <a paint> <b paint> <c paint>
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
f=$1; PAINTS=$2; PA=$3; PB=$4; PC=$5
P=$C/rob_${f}_claude
TAG=${L6_TAG:-}
OUT=${L6_OUT:-$P/export/rob_$f.glb}
HP=${L6_HEAD_PREFIX:-rob_head}
read -r HA HB HC <<< "${L6_HEADS:-$PA $PB $PC}"
HEAD=0
if [ -f "$P/texpass_head.json" ]; then
    HEAD=1
    for h in $HA $HB $HC; do [ -f "$P/textures/${HP}_${h}_final_basecolor.png" ] || HEAD=0; done
fi
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
for p in $PAINTS; do python3 "$S/l6_regions.py" "$f" "$p" | tail -3; done
if [ $HEAD = 1 ]; then
    echo "HEAD SET: heads $HA $HB $HC ($HP), body base colour 1K"
    python3 "$S/l6_finalize.py" --body-1k "$f" $PAINTS | tail -1
else
    python3 "$S/l6_finalize.py" "$f" $PAINTS | tail -1
fi
cd "$P/scripts"
if [ $HEAD = 1 ]; then
    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final1k" "../work/applied_body$TAG.glb" | tail -3
    python3 "$S/l6_head_split.py" "$f" "../work/applied_body$TAG.glb" "../work/applied_split$TAG.glb" | tail -1
    TEXPASS=texpass_head.json python3 apply.py "../work/applied_split$TAG.glb" "../textures/${HP}_${HA}_final" \
        "../work/applied$TAG.glb" | tail -3
    python3 "$S/l6_add_tiers.py" "$f" "../work/applied$TAG.glb" "../work/tiers$TAG.glb" a="$PA" b="$PB" c="$PC" \
        heads="a:$HA,b:$HB,c:$HC" headprefix="$HP" bodyfinal=final1k
else
    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final" "../work/applied$TAG.glb" | tail -3
    python3 "$S/l6_add_tiers.py" "$f" "../work/applied$TAG.glb" "../work/tiers$TAG.glb" a="$PA" b="$PB" c="$PC"
fi
# optional: LOD0 pieces to cut after the paint (scripts/cut_pieces.txt: dump piece numbers, see l6_cut_pieces.py)
if [ -f cut_pieces.txt ]; then
    python3 "$S/l6_cut_pieces.py" "$f" "../work/tiers$TAG.glb" "../work/tiers_cut$TAG.glb" $(grep -v '^#' cut_pieces.txt) | tail -1
    last=$P/work/tiers_cut$TAG.glb
else
    last=$P/work/tiers$TAG.glb
fi
if [ -f grip_fix.sh ]; then
    bash "$P/scripts/grip_fix.sh" "$last" "$P/work/tiers_grip$TAG.glb" | tail -2
    last=$P/work/tiers_grip$TAG.glb
fi
if [ -f corpse_fix.sh ]; then
    bash "$P/scripts/corpse_fix.sh" "$last" "$P/work/tiers_corpse$TAG.glb" | tail -2
    last=$P/work/tiers_corpse$TAG.glb
fi
cp "$last" "$OUT"
sha256sum "$OUT"
