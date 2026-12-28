#!/usr/bin/env bash
# shadows.sh: films of each shadow mesh alone under LOD0 (one_shadow.py) and the sheet work/reduce/shadows.png
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m604_opus; cd $P; PY="../claude_shared/gltf_venv/bin/python -B -W ignore"; sed -i 's/^shadows=.*/shadows=true/; s/^model_shadow_quality=.*/model_shadow_quality=3/' work/private_game/settings.ini
S=""; for px in 550 220 88; do for v in sf wk at sp; do S="$S,1:$px:$v"; done; done
for s in 0 1 2 3; do $PY scripts/reduce/one_shadow.py work/reduce/mm8_m604.glb $s work/reduce/os$s.glb; LOCAL=1 python3 -B scripts/reduce/film.py mm8_m604 os$s work/reduce/os$s.glb weapon=$P/work/reduce/mm8_m604_sword_opus.glb shadows=1 shots=${S#,} 2>&1 | tail -2; done; $PY scripts/reduce/shadow_sheet.py work/reduce/shadows.png; echo DONE_S
