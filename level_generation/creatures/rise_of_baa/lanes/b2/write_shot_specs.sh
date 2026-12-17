#!/usr/bin/env bash
# Lane B2: scripts/shots_t2r.txt for griffin, roc, hydra and serpentfly (the T review's shot names and clips:
# roc from its README, hydra Walking, serpentfly from its build notes, griffin flies like the roc).
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
fly() {
  printf '%s\n' "# T2R review shots (the T review's names and clips); b2_round.sh" \
    standing_front:Fly:0:front:body standing_quarter:Fly:0:quarter:body standing_right:Fly:0:right:body \
    walk_quarter:Fly:0.5:quarter:body attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body \
    die_quarter:Death:0.6:quarter:body head_quarter:Fly:0:quarter:head head_front:Fly:0:front:head
}
fly > "$c/rob_griffin_claude/scripts/shots_t2r.txt"
fly > "$c/rob_roc_claude/scripts/shots_t2r.txt"
printf '%s\n' "# T2R review shots (the T review's names and clips); b2_round.sh" \
  standing_front:Standing:0:front:body standing_quarter:Standing:0:quarter:body standing_right:Standing:0:right:body \
  walk_quarter:Walking:0.5:quarter:body attack_quarter:Attack:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body \
  die_quarter:Death:1.0:quarter:body head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head \
  > "$c/rob_hydra_claude/scripts/shots_t2r.txt"
printf '%s\n' "# T2R review shots (the T review's names and clips); b2_round.sh" \
  standing_front:Standing:0:front:body standing_quarter:Standing:0:quarter:body standing_right:Standing:0:right:body \
  walk_quarter:Walking:0.5:quarter:body attack_quarter:AttackMelee:0.6:quarter:body hit_quarter:Hit:0.3:quarter:body \
  die_quarter:Death:1.0:quarter:body head_quarter:Standing:0:quarter:head head_front:Standing:0:front:head \
  > "$c/rob_serpentfly_claude/scripts/shots_t2r.txt"
echo done
