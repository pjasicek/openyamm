#!/usr/bin/env bash
# T -> R phase, lane B1: candidate of a family from its composed paints (l6_compose.py, l6_chart_level.py,
# l6_skin_smooth.py per paint, and l6_head_paint.sh for the head set), as rise_of_baa/scripts/l6_build.sh with the
# 1K head set but the body base colour kept at 2K (T2R_PLAN_20261212.md: "body 2K, separate 1K head set"):
#   l6_regions.py per paint -> l6_finalize.py (2K body finals) -> apply.py on work/before_texpass/<stem>.glb (the
#   staged source: base, or base + the T export's weights, rests and clips by t2r_carry_t.py) -> l6_head_split.py ->
#   TEXPASS=texpass_head.json apply.py (head maps) -> l6_add_tiers.py heads=... bodyfinal=final -> export.
# Without texpass_head.json or the head finals it is the one-primitive build. Far LODs afterwards: l6_lod.sh.
# Usage: t2r_b1_build.sh <family> "<paints>" <a paint> <b paint> <c paint> [<a head> <b head> <c head>]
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
for p in $PAINTS; do python3 "$S/l6_regions.py" "$f" "$p" | tail -3; done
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
cp "$P/work/tiers.glb" "$OUT.tmp"
mv "$OUT.tmp" "$OUT"
sha256sum "$OUT"
