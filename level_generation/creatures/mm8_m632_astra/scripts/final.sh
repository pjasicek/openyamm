#!/bin/bash
set -eu
export M632_FINAL=b M632_DIR=ready
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
r=$p/review/b
f=$p/ready/mm8_m632.glb
blenderStudy() {
    /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$s/$1" -- "${@:2}"
}
for part in "$@"; do
    case "$part" in
        finish)
            python3 "$s/scope.py" > "$r/scope.log"
            python3 "$s/finish_check.py" > "$r/finish.log"
            python3 "$s/checks/texture_quality.py" "$f" > "$r/quality.log"
            python3 "$s/checks/wax_probe.py" > "$r/wax.log"
            python3 "$s/metrics.py" > "$r/metrics.log"
            python3 "$s/checks/scan.py" "$f" > "$r/scan.log"
            python3 "$s/checks/cloth_motion.py" "$f" Fidget > "$r/cloth_c.log"
            python3 "$s/checks/robe_wobble.py" "$f" Fidget > "$r/wobble_c.log"
            blenderStudy studio.py > "$r/studio.log"
            blenderStudy finger_check.py Fidget > "$r/finger_c.log"
            blenderStudy touch.py where > "$r/contact.log"
            if grep '^first at' "$r/contact.log"; then exit 2; fi ;;
        studies)
            python3 "$s/paint_review.py"
            python3 "$s/film.py" Fidget Attack
            python3 "$s/level_review.py" body > "$r/levels_c.log"
            python3 "$s/run_skirt.py" >> "$r/levels_c.log"
            python3 "$s/silhouette.py" ;;
        stroke)
            python3 "$s/checks/texture_quality.py" "$p/work/ready_stop_b2/mm8_m632.glb" > "$r/quality_b2.log"
            python3 "$s/checks/arm_in_body.py" Fidget 1.05 L > "$r/arm_c.log"
            blenderStudy checks/look_check.py "$f" "$r/look.png" --size 376 --turns '25,15;25,-15;-25,15;-25,-15' > "$r/look.log" ;;
        light)
            python3 "$s/pairs.py"
            python3 "$s/tone.py" > "$r/tone.log" ;;
        gates)
            python3 "$s/finish_check.py" > "$r/finish.log"
            python3 "$s/metrics.py" > "$r/metrics.log"
            python3 "$s/checks/wax_probe.py" > "$r/wax.log"
            python3 "$s/stride.py" > "$r/stride.log"
            bash "$s/gates.sh"
            blenderStudy finger_check.py > "$r/finger.log"
            blenderStudy touch.py where > "$r/contact.log"
            if grep '^first at' "$r/contact.log"; then exit 2; fi
            blenderStudy checks/look_check.py "$f" "$r/look.png" --size 376 --turns '25,15;25,-15;-25,15;-25,-15' > "$r/look.log" ;;
        seals) python3 "$s/seals.py" > "$r/seals.log" ;;
        see) blenderStudy checks/see_through.py "$f" > "$r/holes.log" ;;
        proof) python3 "$s/paint_review.py" ;;
        film) python3 "$s/film.py" ;;
        lod) python3 "$s/level_review.py" > "$r/levels.log"
             python3 "$s/run_skirt.py" >> "$r/levels.log"
             python3 "$s/silhouette.py" ;;
        *) exit 1 ;;
    esac
    echo "$part done" >> "$r/jobs.log"
done
