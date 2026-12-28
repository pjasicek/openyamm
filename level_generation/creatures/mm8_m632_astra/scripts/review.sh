#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts
r=$p/review/a
f=$p/export/mm8_m632.glb
if [[ "$s/pose.py" -nt "$f" || "$s/model.py" -nt "$f" ]]
then
    bash "$s/round.sh" base where
    /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$s/touch.py" -- where > "$r/contact.log"
    if grep "^first at" "$r/contact.log"; then exit 2; fi
fi
blenderStudy() {
    /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$s/$1" -- "${@:2}"
}
for part in "$@"
do
    case "$part" in
        detail) bash "$s/detail.sh" ;;
        fingers) blenderStudy finger_check.py > "$r/finger.log" ;;
        contact) blenderStudy touch.py > "$r/contact.log" ;;
        film) python3 "$s/film.py" ;;
        portrait) python3 "$s/proof.py" ;;
        blend) blenderStudy studio.py > "$r/blender.log" ;;
        look) blenderStudy checks/look_check.py "$f" "$r/look.png" --size 376 --turns '25,15;25,-15;-25,15;-25,-15' > "$r/look.log" ;;
        see) if [[ ! -s "$r/contact.log" || "$f" -nt "$r/contact.log" ]] || ! grep -q '^Dead keys' "$r/contact.log"
             then
                 blenderStudy touch.py > "$r/contact.log"
             fi
             blenderStudy checks/see_through.py "$f" LOD0 > "$r/holes.log" ;;
        gates) python3 "$s/checks/wax_probe.py" > "$r/wax.log"
               python3 "$s/stride.py" > "$r/stride.log"
               bash "$s/gates.sh" ;;
        *) exit 1 ;;
    esac
    echo "$part done"
done
