#!/usr/bin/env bash
# Based on the M352 isolated cook. Replace a private hard link atomically, never write through it.
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
t="$p/work/output"
pre="$1"
w="$t/cook_$pre"
file=worlds/mm7/models/mm7_m342.glb
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$t"
if [[ ! -d "$t/assets_dev" ]]; then cp -al "$root/assets_dev" "$t/assets_dev"; fi
mkdir "$w"
mkdir -p "$w/source/worlds/mm7/models" "$w/cooked"
sum=$(sha256sum "$root/assets_dev/$file")
cp "${2:-$p/export/mm7_m342.glb}" "$w/source/$file"
"$root/tools/heavy.sh" 8 python3 -B "$root/tools/cook_models.py" --profile desktop --source "$w/source" --output "$w/cooked" --only "$file"
while read -r src; do
    dst="$t/assets_dev/${src#"$w/cooked/"}"
    mkdir -p "$(dirname "$dst")"
    cp "$src" "$w/replacement"
    mv -f "$w/replacement" "$dst"
done < <(find "$w/cooked" -type f)
test ! "$t/assets_dev/$file" -ef "$root/assets_dev/$file"
one() {
    timeout 240 python3 -B "$s/candidate_game.py" "$p" "$pre"_"$1" --world mm7 --ids "$2" "${@:3}"
}
one a 349,350,351
one b 352,353,354
one c 355,356,357
python3 -B "$p/review/inputs/luma.py" "$pre" --draw | tee "$p/review/s4/luma_$pre.txt"
if [[ $# == 1 ]]; then
    python3 -B "$s/brightness.py" "$pre"
    for level in 1 2 3; do one "lod$level" 349,353,357 --lod "$level"; done
    one look 349,353,357 --look
fi
echo "$sum" | sha256sum -c -
