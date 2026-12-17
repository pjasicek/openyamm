#!/usr/bin/env bash
# Review viewer of the water spirit candidate v2 (fluke grown, B's hip fins grown) with all three tiers, its check, and
# every tier's viewer shots (review/sheet_{a,b,c}_v2.png): the v1 set plus the fluke from the side and 3/4, the Fidget
# coil and the hips from behind.
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
W=$c/rob_water_spirit_claude
tok=99637be3a5b7436b91728608806479cf
python3 "$W/scripts/make_viewer.py" v2 "Rise of Baa Water spirit (candidate v2)" \
  "Murky Elemental (A), Abyssal Elemental (B), Sea Witch (C): runtime candidate v2 (fluke grown to Maestro's size)" \
  a="$W/export/rob_water_spirit_a.glb" b="$W/export/rob_water_spirit_b.glb" c="$W/export/rob_water_spirit_c.glb" | tail -1
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$W" --token "$tok" check \
  > "$W/work/check_viewer_v2.json" 2>&1 || true
grep -E '"switched"|"failed"|consoleErrors' "$W/work/check_viewer_v2.json" | tr -d '\n '; echo
for t in a b c; do
  bash "$c/rob_blooddrinker_claude/scripts/shots.sh" "$W" "$tok" "$t" v2 sf:Standing:0:front:body \
    sq:Standing:0.5:quarter:body sr:Standing:0:right:body sb:Standing:0:back:body hd:Standing:0:quarter:head \
    hs:Standing:0:right:head wk:Walking:0.4:quarter:body at:Attack:0.6:front:body hi:Hit:0.3:quarter:body \
    dt:Death:1.0:quarter:skirt dd:Dead:0.5:right:skirt fd:Fidget:1.0:right:body fl:Standing:0:right:feet \
    fq:Standing:0:quarter:feet fr:Standing:0:rear:feet hp:Standing:0:back:arms | tail -1
done
