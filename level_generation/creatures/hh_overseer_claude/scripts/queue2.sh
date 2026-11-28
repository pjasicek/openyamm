#!/usr/bin/env bash
# After the gear layout: Meshy retextures of body, head and gear (each script submits, logs SPENDING, waits,
# downloads), then the weapon layouts, the rod/pistol retextures and every AO bake. Serialised because Meshy calls
# and Blender runs share the project's write lock.
cd /home/pjasicek/github/OpenYAMM
P=level_generation/creatures/hh_overseer_claude; O=output/hesper_hive/C2/overseer
until grep -q "uv_gear exit" $O/uv_all.log; do sleep 10; done
$P/scripts/meshy_job.sh hh_overseer_body_retex_v1 requests/body_retexture_v1.json "body retexture 4K" > $P/work/meshy_body.log 2>&1 &
sleep 90
$P/scripts/meshy_job.sh hh_overseer_head_retex_v1 requests/head_retexture_v1.json "head-only retexture 4K" > $P/work/meshy_head.log 2>&1 &
sleep 90
$P/scripts/meshy_job.sh hh_overseer_gear_retex_v1 requests/gear_retexture_v1.json "plates+sash retexture 4K" > $P/work/meshy_gear.log 2>&1 &
wait
echo "meshy body/head/gear done"
$P/scripts/run_uv_weapons.sh > $O/uv_weapons.log 2>&1
$P/scripts/meshy_job.sh hh_overseer_rod_retex_v1 requests/rod_retexture_v1.json "collar prod retexture 4K" > $P/work/meshy_rod.log 2>&1 &
sleep 90
$P/scripts/meshy_job.sh hh_overseer_pistol_retex_v1 requests/pistol_retexture_v1.json "pistol retexture 4K" > $P/work/meshy_pistol.log 2>&1 &
wait
echo "meshy rod/pistol done"
$P/scripts/run_ao_all.sh > $O/ao_all.log 2>&1
echo "queue2 done"
