#!/usr/bin/env bash
# Guides (rest renders) of the five weapons, serial in the Hesper slot, then their Codex masters in parallel.
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_nobles_claude
declare -A STEM=([fang]=hes_noble_fang [sidearm]=hes_noble_sidearm [sfang]=hes_ssekh_fang_r [cleaver]=hes_mraal_cleaver [rifle]=hes_xith_storm_rifle)
for w in fang sidearm sfang cleaver rifle; do
  g=$P/references_hd/weapons/$w/guides; mkdir -p $g
  [ -f $g/mesh_tq.png ] || level_generation/projects/hesper_hive/tools/vc2_heavy.sh 16 /snap/bin/blender -b --factory-startup \
    --python $P/scripts/render_views.py -- $P/work/before_texpass/${STEM[$w]}.glb $g/mesh 1024 > $P/work/guides_$w.log 2>&1
  echo "guides $w $(ls $g | wc -l)"
done
for w in fang sidearm sfang cleaver rifle; do python3 $P/scripts/weapon_masters.py codex $w & sleep 2; done
wait
echo WEAPON_MASTERS_DONE
