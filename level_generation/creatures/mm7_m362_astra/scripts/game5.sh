#!/usr/bin/env bash
# Cook a project candidate in the private play copy. Fresh run prefix per iteration.
set -euo pipefail
p="$(realpath "$(dirname "$0")/..")"
root="$(realpath "$p/../../..")"
s="$p/review/inputs"
pre="$1"
[[ $pre =~ ^[a-z0-9_]+$ ]]
stage=s5
if [[ ${3:-} == s6 ]]; then stage=s6; fi
export TMPDIR="$p/work/$stage" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
w="$TMPDIR/game/cook_$pre"
rel=worlds/mm7/models/mm7_m362.glb
sum=$(sha256sum "$root/assets_dev/$rel" "$root/assets_dev/worlds/mm7/models/actors.yml")
mkdir -p "$TMPDIR/game"
play="$TMPDIR/play"
mkdir -p "$play" "$p/review/$stage/ingame" "$p/review/$stage/inputs"
if [[ ! -e "$play/review" ]]; then ln -s "$p/review/$stage" "$play/review"; fi
test -L "$play/review"
mkdir -p "$w"
mkdir -p "$w/source/worlds/mm7/models" "$w/cooked"
cp "${2:-$p/export/mm7_m362_s5.glb}" "$w/source/$rel"
"$root/tools/heavy.sh" 8 python3 -B "$root/tools/cook_models.py" --profile desktop --source "$w/source" --output "$w/cooked" --only "$rel"
python3 -B "$p/scripts/assets5.py" "$w/cooked" "--$stage"
one() {
    local name="${pre}_$1"
    shift
    timeout 240 python3 -B "$s/lead_ingame_candidate.py" "$play" "$name" --world mm7 --ids "$@" > "$p/review/$stage/ingame/$name.out" 2>&1
    tail -1 "$p/review/$stage/ingame/$name.out"
}
one a 367,368,369 & first=$!
one b 370,371,372 & second=$!
one c 373,374,375 & third=$!
wait "$first"
wait "$second"
wait "$third"
env -C "$play" python3 -B "$s/luma.py" "$pre" --draw | tee "$p/review/$stage/luma_$pre.txt"
if [[ ${3:-} == full || $stage == s6 ]]; then
    one look 367,371,375 --look & first=$!
    one heads 367,371,375 --size 0.74 & second=$!
    wait "$first"
    wait "$second"
fi
if [[ $stage == s5 && ${3:-} == full ]]; then
    python3 -B "$p/scripts/pan5.py" installed & first=$!
    python3 -B "$p/scripts/pan5.py" candidate & second=$!
    wait "$first"
    wait "$second"
fi
echo "$sum" | sha256sum -c -
