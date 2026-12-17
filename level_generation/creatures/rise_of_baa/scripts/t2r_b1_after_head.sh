#!/usr/bin/env bash
# T -> R phase, lane B1: after head jobs: wait for each tier's head download (meshy/retexture_head_<t>_<ver>/
# texture_urls_0_base_color.png) and the head AO (textures/tp_head_ao_1k.png, l6_head_layout.sh), then
# l6_head_paint.sh per tier and the full candidate (t2r_b1_candidate.sh). Gives up after 3 hours of waiting.
# Usage: t2r_b1_after_head.sh <family> "<tiers>" <head job version, e.g. v1> <candidate label> <build args...>
set -uo pipefail
f=$1; tiers=$2; ver=$3; label=$4; shift 4
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
ready() {
    [ -f "$P/textures/tp_head_ao_1k.png" ] || return 1
    for t in $tiers; do [ -f "$P/meshy/retexture_head_${t}_$ver/texture_urls_0_base_color.png" ] || return 1; done
}
for i in $(seq 1 720); do ready && break; sleep 15; done
ready || { echo "head paints or head AO missing"; exit 1; }
for t in $tiers; do
    echo "== head paint $t $(date +%H:%M:%S)"
    bash "$S/l6_head_paint.sh" "$f" "$t" "meshy/retexture_head_${t}_$ver" 2>&1 \
        | grep -E "COMPOSED|TOUCH|FINAL|Error|Traceback" | cut -c1-220
done
echo "== candidate $label $(date +%H:%M:%S)"
bash "$S/t2r_b1_candidate.sh" "$f" "$label" "$@"
grep -E "^==|failed|rc |IDENTICAL|DIFFER" "$P/work/t2r_candidate_$label.log"
