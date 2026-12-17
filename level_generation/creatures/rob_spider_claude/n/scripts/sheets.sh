#!/usr/bin/env bash
# Montages of a round's viewer shots (r5 layout): review/<tag>_tiers_<view>.png (A, B, C side by side for st_q, st_l,
# st_f, st_b, far_q), <tag>_below.png (the three tiers from below), <tag>_close_abd/_head/_fang, and the clips of the
# two models: <tag>_clips_a.png (rob_spider) and <tag>_clips_w.png (rob_spider_widow, tier B).
set -uo pipefail
tag=$1
n=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/n
M=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_horned_demon_claude/scripts/montage.py
S=$n/review/shots_$tag
for v in st_q st_l st_f st_b far_q; do
  python3 "$M" "$n/review/${tag}_tiers_$v.png" "$S/spider_a/$v.png" "$S/spider_b/$v.png" "$S/spider_c/$v.png"
done
python3 "$M" "$n/review/${tag}_below.png" "$S/spider_a/under.png" "$S/spider_b/under.png" "$S/spider_c/under.png"
python3 "$M" "$n/review/${tag}_close_abd.png" "$S/spider_a/abd_r.png" "$S/spider_b/abd_r.png" "$S/spider_c/abd_r.png"
python3 "$M" "$n/review/${tag}_close_head.png" "$S/spider_a/head_q.png" "$S/spider_b/head_q.png" "$S/spider_c/head_q.png"
python3 "$M" "$n/review/${tag}_close_fang.png" "$S/spider_a/fang_f.png" "$S/spider_b/fang_f.png" "$S/spider_c/fang_f.png"
python3 "$M" "$n/review/${tag}_clips_a.png" "$S/spider_a/run_l.png" "$S/spider_a/att_l.png" "$S/spider_a/die_l.png" "$S/spider_a/dead_q.png"
python3 "$M" "$n/review/${tag}_clips_w.png" "$S/spider_b/run_l.png" "$S/spider_b/att_l.png" "$S/spider_b/die_l.png" "$S/spider_c/dead_q.png"
