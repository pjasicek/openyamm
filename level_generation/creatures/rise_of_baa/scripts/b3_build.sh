#!/usr/bin/env bash
# Lane B3 (T2R builds): candidate of a family from its composed paints, as t2r_b1_build.sh (body 2K, optional 1K head
# set) but with the regions and per-skin ramps from b3_regions.py configs (mesh-carried regions, colour-only skins as
# ramps on one paint) instead of l6_regions.py:
#   b3_regions.py per config -> l6_finalize.py (2K body finals) -> apply.py on work/before_texpass/<stem>.glb ->
#   [l6_head_split.py -> TEXPASS=texpass_head.json apply.py (head maps)] -> l6_add_tiers.py -> work/tiers.glb ->
#   optional scripts/post_build.sh <in> <out> (family-specific steps, e.g. the zombie's grip) -> export/rob_<f>.glb.
# Far LODs afterwards: l6_lod.sh.
# Environment: B3_REGIONS="scripts/b3_regions.json [...]" (project-relative configs; default scripts/b3_regions.json).
# Usage: b3_build.sh <family> "<paints>" <a paint> <b paint> <c paint> [<a head> <b head> <c head>]
set -euo pipefail
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
f=$1; PAINTS=$2; PA=$3; PB=$4; PC=$5
HA=${6:-$PA}; HB=${7:-$PB}; HC=${8:-$PC}
P=$C/rob_${f}_claude
OUT=$P/export/rob_$f.glb
HP=rob_head
HEAD=0
if [ -f "$P/texpass_head.json" ]; then
    HEAD=1
    for h in $HA $HB $HC; do [ -f "$P/textures/${HP}_${h}_final_basecolor.png" ] || HEAD=0; done
fi
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
for cfg in ${B3_REGIONS:-scripts/b3_regions.json}; do
    python3 "$S/b3_regions.py" "$f" "$cfg" | tail -1 | cut -c1-200
done
python3 "$S/l6_finalize.py" "$f" $PAINTS | tail -1
cd "$P/scripts"
if [ $HEAD = 1 ]; then
    echo "HEAD SET: heads $HA $HB $HC, body base colour 2K"
    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final" "../work/applied_body.glb" | tail -3
    python3 "$S/l6_head_split.py" "$f" "../work/applied_body.glb" "../work/applied_split.glb" | tail -1
    TEXPASS=texpass_head.json python3 apply.py "../work/applied_split.glb" "../textures/${HP}_${HA}_final" \
        "../work/applied.glb" | tail -3
    python3 "$S/l6_add_tiers.py" "$f" "../work/applied.glb" "../work/tiers.glb" a="$PA" b="$PB" c="$PC" \
        heads="a:$HA,b:$HB,c:$HC" headprefix="$HP" bodyfinal=final
else
    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final" "../work/applied.glb" | tail -3
    python3 "$S/l6_add_tiers.py" "$f" "../work/applied.glb" "../work/tiers.glb" a="$PA" b="$PB" c="$PC"
fi
last=$P/work/tiers.glb
if [ -f "$P/scripts/post_build.sh" ]; then
    bash "$P/scripts/post_build.sh" "$last" "$P/work/tiers_post.glb" | tail -2
    last=$P/work/tiers_post.glb
fi
cp "$last" "$OUT.tmp"
mv "$OUT.tmp" "$OUT"
sha256sum "$OUT"
