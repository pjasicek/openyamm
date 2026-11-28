#!/usr/bin/env bash
# V-C2-noble serial heavy queue (one heavy job at a time): silhouette parts first, then the boss shells' layouts and
# guides, then the weapon layouts and guides. Log: work/master_queue.log
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
N=$C/hh_nobles_claude; B=$C/hh_noble_bosses_claude
until grep -q "^RESULT" $N/work/lodrepair.log 2>/dev/null; do sleep 15; done
$N/scripts/queue_parts.sh hh_nobles_claude:gk_halberd hh_nobles_claude:gk_horns hh_nobles_claude:gk_gorget \
  hh_nobles_claude:mr_pauldron hh_nobles_claude:xi_crest hh_nobles_claude:ss_tailcloth \
  hh_noble_bosses_claude:cd_staff hh_noble_bosses_claude:cd_collar hh_noble_bosses_claude:hi_mantle
$B/scripts/prep_shells.sh
for b in conductor hierarch; do [ -f $B/references_hd/$b/01_front.png ] || $B/scripts/shell_masters.sh $b & done
$N/scripts/run_uv_weapons.sh
echo MASTER_QUEUE_DONE
