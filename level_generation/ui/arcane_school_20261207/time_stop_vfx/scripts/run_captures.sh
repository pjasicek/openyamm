#!/bin/bash
# Runs the Time Stop capture tours (write_tours.py) one after the other, each through tools/heavy.sh (game cap 6 GB),
# then cuts the frames and previews (extract_frames.py). Pass tour names to run only those (outdoor, indoor).
R=/home/pjasicek/github/OpenYAMM
D=$R/level_generation/ui/arcane_school_20261207/time_stop_vfx
export TMPDIR=$R/build/tmp_arcane/vfx/tmp
mkdir -p "$TMPDIR"
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
    names=(outdoor indoor)
fi
python3 -I "$D/scripts/write_tours.py"
done_names=()
for name in "${names[@]}"; do
    case "$name" in
        outdoor) place=(--world mm6 --map oute3.odm --position -9728 -11319 161 --yaw-radians 1.5708 --pitch-degrees -6) ;;
        indoor) place=(--world mm6 --map 6d01.blv --position 672 6912 192 --yaw-radians -1.5708 --pitch-degrees 0) ;;
    esac
    "$R/tools/heavy.sh" 6 "$R/tools/run_game.sh" --isolated "timestop_vfx_$name" "${place[@]}" \
        --set "debug.menu_input_tour_path=$D/tours/$name.yml" --seconds 90 > "$D/captures/$name/run.log" 2>&1
    status=$?
    echo "$name run exit $status"
    if [ $status -eq 0 ]; then
        done_names+=("$name")
    fi
done
if [ ${#done_names[@]} -gt 0 ]; then
    python3 -I "$D/scripts/extract_frames.py" "${done_names[@]}"
fi
