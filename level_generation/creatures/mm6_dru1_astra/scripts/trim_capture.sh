#!/usr/bin/env bash
# Round 6 (far trim): in-game captures of the installed model with v7's tours (oute3, monsters 517-519 summoned),
# at forced LOD2, forced LOD3 and normal LOD selection, then actor model validation and the druidess own case.
# Usage: bash trim_capture.sh <version tag, e.g. v8>
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$p/../../..")"
tag="$1"
ingame="$p/review/ingame"
mkdir -p "$ingame/logs"
for kind in lod2 lod3 after; do
    out="$ingame/${kind}_$tag"
    mkdir -p "$out"
    sed "1s|.*|output_dir: $out|" "$ingame/${kind}_v7/tour.yml" > "$out/tour.yml"
    lod=()
    case "$kind" in
        lod2) lod=(--set debug.model_lod=2) ;;
        lod3) lod=(--set debug.model_lod=3) ;;
    esac
    "$root/tools/heavy.sh" 6 "$root/tools/run_game.sh" --isolated "dru1_s6_${kind}_$tag" --world mm6 --map oute3.odm \
        --position -3718 3246 1 --yaw-radians 3.358990865218207 --pitch-degrees 0 --seconds 70 --set video.vsync=true \
        --set debug.immortal=true --set debug.screenshot_tour_path="$out/tour.yml" "${lod[@]}" \
        > "$ingame/logs/${kind}_$tag.log" 2>&1 || echo "$kind run exited with $?"
    ls "$out"
done
"$root/tools/heavy.sh" 6 "$root/build/game/openyamm" --headless-validate-actor-models --all-worlds \
    > "$ingame/logs/validate_$tag.log" 2>&1 || true
grep -E "descriptors|refused" "$ingame/logs/validate_$tag.log" | tail -3
OPENYAMM_REGRESSION_FILTER=mm6_druidess_actor_model_tiers_share_one_size "$root/tools/heavy.sh" 6 \
    "$root/build/game/openyamm" --headless-run-regression-suite actors > "$ingame/logs/own_case_$tag.log" 2>&1 || true
grep -E "PASS|FAIL|summary" "$ingame/logs/own_case_$tag.log" | tail -3
