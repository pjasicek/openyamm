#!/usr/bin/env bash
# H-62 second pass (2026-11-25), inside ONE hive slot: egg sac maps with the membrane glow (eggs/props.json
# `membrane`) -> sac export -> socket bake (pitch 38) -> sac death keys on the accepted far-LOD body -> sac gate.
# Then, outside the slot: kc_apply.py build/install hh_brood.glb; install_model.py export/hh_brood_eggsac.glb.
set -u
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_brood_claude
LR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/lod_repair_claude
RUN=${LOD_RUN:-k7b_brood_h61b}
cd "$P/eggs"
scripts/finish_inslot.sh hh_brood_eggsac --from maps
cd "$P"
step=$(grep -oP 'RESULT hh_brood \K\S+(?= accepted)' work/lod_repair.log)
python3 scripts/make_sac_attachment.py
python3 scripts/sac_death_keys.py $LR/work/$RUN/hh_brood/$step.glb export/hh_brood_eggsac.glb export/hh_brood.glb
python3 scripts/sac_check.py export/hh_brood.glb export/hh_brood_eggsac.glb --json work/sac_check.json | tail -1
echo CHAIN6_DONE
