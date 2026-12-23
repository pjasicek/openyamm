#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# run6.sh: everything from the body to the rigged game mesh, garments side by side. FROM=body|parts|low; PARTS="torso ..." to limit.
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus; B=$P/scripts/b.sh; F=${FROM:-body}; export LIMIT=1200 TAIL=${TAIL:-6}
if [[ $F == body ]]; then $B "seq.py body.py${SUIT- + suit.py + suit.py legs}" || exit 1; F=parts; fi
if [[ $F == parts ]]; then J=(); for p in ${PARTS:-torso trousers boots head sleeves_L sleeves_R}; do case $p in sleeves_*) J+=("sleeves.py ${p#sleeves_}");; *) J+=("$p.py");; esac; done; $B "${J[@]}" || exit 1; fi
TAIL=30 $B "seq.py high.py + low.py + rig_mesh.py"
