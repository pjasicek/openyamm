set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/${NATF_REPORT:-stop_a}"
B="$S/../${NATF_DIR:-export}/mm6_natf.glb"
blender_check(){
    /snap/bin/blender --background --factory-startup -t 6 --python-exit-code 1 --python "$S/checks/$1.py" -- "$B" "${@:2}"
}
blender_check see_through > "$D/see_through.txt" 2>&1
blender_check look_check "$S/../work/tmp/look_check.png" --size 344 --cols 4 --turns='-25,-12;25,-12;-25,12;25,12' > "$S/../work/look.log" 2>&1
