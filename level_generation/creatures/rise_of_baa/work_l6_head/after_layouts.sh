#!/usr/bin/env bash
# Waits for layout_all.sh, then the servant/devotee AO rerun, then the review builds with the real head paints
# (servant, devotee, prophet, recruit) and the crossbowman's stand-in dry run (its real paints use the same script
# with L6_HEAD_MODE=meshy once downloaded), one heavy job at a time.
W=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l6_head
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
until grep -q "== done" $W/layout_all.log; do sleep 20; done
echo "== layouts done $(date +%T)"
bash $W/ao_rerun.sh > $W/ao_rerun.log 2>&1
echo "== AO rerun done $(date +%T)"
for f in servant devotee prophet; do
    echo "== $f meshy $(date +%T)"
    L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh "$f" a a a a a 2>&1 | tail -40
done
echo "== recruit meshy $(date +%T)"
L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh recruit "a b c" a b c "a b c" 2>&1 | tail -50
if [ -f $C/rob_crossbowman_claude/meshy/retexture_head_c_v1/texture_urls_0_base_color.png ] && \
   [ -f $C/rob_crossbowman_claude/meshy/retexture_head_b_v1/texture_urls_0_base_color.png ] && \
   [ -f $C/rob_crossbowman_claude/meshy/retexture_head_a_v1/texture_urls_0_base_color.png ]; then
    echo "== crossbowman meshy $(date +%T)"
    L6_HEAD_MODE=meshy $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh crossbowman "a b c" a b c "a b c" 2>&1 | tail -50
else
    echo "== crossbowman standin $(date +%T)"
    $S/heavyslot.sh 16 bash $S/l6_head_dryrun.sh crossbowman "a b c" a b c "a b c" 2>&1 | tail -50
fi
echo "== done $(date +%T)"
