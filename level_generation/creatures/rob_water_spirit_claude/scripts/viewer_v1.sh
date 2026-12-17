#!/usr/bin/env bash
# Review viewer of the water spirit candidate v1 with all three tiers (one file per tier), its check, and tier C's
# viewer shots (review/sheet_c_v1.png; A and B were shot when they were built).
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=$c/rob_water_spirit_claude
tok=99637be3a5b7436b91728608806479cf
python3 "$W/scripts/make_viewer.py" v1 "Rise of Baa Water spirit (candidate v1)" \
  "Murky Elemental (A), Abyssal Elemental (B), Sea Witch (C): runtime candidate v1, not installed" \
  a="$W/export/rob_water_spirit_a.glb" b="$W/export/rob_water_spirit_b.glb" c="$W/export/rob_water_spirit_c.glb" | tail -1
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$W" --token "$tok" check \
  > "$W/work/check_viewer_v1.json" 2>&1 || true
grep -E '"switched"|"failed"|consoleErrors' "$W/work/check_viewer_v1.json" | tr -d '\n '; echo
bash "$c/rob_blooddrinker_claude/scripts/shots.sh" "$W" "$tok" c v1 sf:Standing:0:front:body sq:Standing:0.5:quarter:body \
  sr:Standing:0:right:body sb:Standing:0:back:body hd:Standing:0:quarter:head hs:Standing:0:right:head \
  hb:Standing:0:back:head wk:Walking:0.4:quarter:body at:Attack:0.6:front:body hi:Hit:0.3:quarter:body \
  dt:Death:1.0:quarter:skirt dd:Dead:0.5:right:skirt fl:Standing:0:right:feet | tail -1
ls -la "$W/review/sheet_c_v1.png"
