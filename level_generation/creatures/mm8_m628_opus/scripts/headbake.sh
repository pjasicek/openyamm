#!/usr/bin/env bash
# headbake.sh: head normals as a numbered shard, joined, then all renders for the paint; one heavy job
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus
[ -n "${WAVE_HEAVY:-}" ] || exec "$P/../opus_wave/wave_heavy.sh" g 10 "$0"
bash $P/scripts/blv.sh bake.py Head 0/1 && bash $P/scripts/g.sh flat.py Head && bash $P/scripts/blv.sh repaint_views.py; echo HEADBAKE DONE
