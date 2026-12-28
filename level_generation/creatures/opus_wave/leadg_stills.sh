#!/usr/bin/env bash
# leadg_stills.sh <body.glb> <out dir> <clip:frame> <shots> [held.glb=node ...]: large stills (see leadg_stills.py), shots split over three Blender processes in one place of wave_heavy.sh.
# Then body.png (shots without a bone, in a row) and close.png (shots with a bone, three per row).
set -u
D="$(cd "$(dirname "$0")" && pwd)"
if [ -z "${WAVE_HEAVY:-}" ]; then LOCAL=1 exec "$D/wave_heavy.sh" g 6 env MODE="${MODE:-}" SIZE="${SIZE:-1100}" LOD="${LOD:-0}" "$0" "$@"; fi
BL=/snap/bin/blender; [ -x "$BL" ] || BL=blender
G=$1; O=$2; M=$3; IFS=, read -ra S <<< "$4"; shift 4; mkdir -p "$O"
pids=(); r=0
for k in 0 1 2; do
    part=""; for i in "${!S[@]}"; do [ $((i % 3)) = $k ] && part="$part${part:+,}${S[$i]}"; done
    [ -n "$part" ] || continue
    "$BL" -b --factory-startup -t 2 --python-exit-code 1 -P "$D/leadg_stills.py" -- "$G" "$O" "$M" "$part" "$@" > "$O/log$k.txt" 2>&1 & pids+=($!)
done
for p in "${pids[@]}"; do wait "$p" || r=1; done
grep -hE '^(MESHES|BOX|[A-Z][A-Za-z]*Error)' "$O"/log?.txt | sort -u | cut -c1-500
whole=(); near=()
for s in "${S[@]}"; do n=${s%%=*}; c=${s//[^:]/}; if [ ${#c} -ge 3 ]; then near+=("$O/$n.png"); else whole+=("$O/$n.png"); fi; done
[ ${#whole[@]} = 0 ] || montage "${whole[@]}" -tile ${#whole[@]}x1 -geometry x1000+4+0 "$O/body.png" & a=$!
[ ${#near[@]} = 0 ] || montage "${near[@]}" -tile 3x -geometry 800x800+4+4 "$O/close.png" & b=$!
wait $a $b
exit $r
