#!/bin/bash
# Runs the Arcane Missiles capture tours (write_tours.py) one after the other, each through tools/heavy.sh (game cap
# 6 GB), then cuts frames and sheets (extract_frames.py).
# bash run_captures.sh <label> [outdoor_party] [outdoor_solo] [indoor_party] [outdoor_cross]
R=/home/pjasicek/github/OpenYAMM
D=$R/level_generation/ui/arcane_school_20261207/missiles_v2_20261209
# The dark indoor backdrop (from the scout): map, camera x y z, yaw, and the view direction on the floor.
INDOOR_MAP=6d05.blv
INDOOR_POS=(1664 -1920 0)
INDOOR_YAW=3.1416
INDOOR_FACING=(-1 0)
label=$1
shift
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    names=(outdoor_party outdoor_solo indoor_party outdoor_cross)
fi
python3 -I "$D/scripts/write_tours.py" "$label" "${INDOOR_POS[@]}" "${INDOOR_FACING[@]}" || exit 1
done_names=()
for name in "${names[@]}"; do
    case "$name" in
        outdoor_party) place=(--world mm6 --map oute3.odm --position -9728 -11319 161 --yaw-radians 1.5708 --pitch-degrees -4) ;;
        outdoor_cross) place=(--world mm6 --map oute3.odm --position -9728 -11319 161 --yaw-radians 1.5708 --pitch-degrees 2) ;;
        outdoor_solo) place=(--world mm6 --map oute3.odm --ruleset maw:solo --position -9728 -11319 161 --yaw-radians 1.5708 --pitch-degrees -4) ;;
        indoor_party) place=(--world mm6 --map "$INDOOR_MAP" --position "${INDOOR_POS[@]}" --yaw-radians "$INDOOR_YAW" --pitch-degrees 0) ;;
    esac
    "$R/tools/heavy.sh" 6 "$R/tools/run_game.sh" --isolated "missiles_v2_${label}_$name" "${place[@]}" \
        --set "debug.menu_input_tour_path=$D/tours/${label}_$name.yml" --seconds 150 \
        > "$D/captures/$label/$name/run.log" 2>&1
    status=$?
    echo "$name run exit $status"
    done_names+=("$name")
done
python3 -I "$D/scripts/extract_frames.py" "$label" "${done_names[@]}"
