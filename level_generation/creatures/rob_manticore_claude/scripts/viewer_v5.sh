#!/usr/bin/env bash
# Review viewer for runtime candidate v5: one baked copy per tier (variants resolved, ramps baked), the viewer, its
# check and the viewer shots per tier (review/sheet_<t>_v5.png).
set -euo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
p=$c/rob_manticore_claude
G=$c/claude_shared/gltf_venv/bin/python
mkdir -p "$p/work/viewer"
for t in a b c; do
  "$G" "$p/scripts/viewer_bake.py" "$p/export/rob_manticore.glb" "ma_$t" "$p/work/viewer/$t.glb" | tail -1
done
python3 "$p/scripts/make_viewer.py" v5 "Rise of Baa Manticore (candidate v5)" \
  "Venom (A), Corrupted (B), Dread (C) Manticore: runtime candidate v5, not installed" \
  a="$p/work/viewer/a.glb" b="$p/work/viewer/b.glb" c="$p/work/viewer/c.glb" | tail -1
python3 /home/pjasicek/github/OpenYAMM/tools/run_creature_review.py --project "$p" --token 0e618d825fd44190b8cd010bea517f0a check \
  > "$p/work/check_viewer_v5.json" 2>&1 || true
grep -E '"switched"|"failed"|consoleErrors' "$p/work/check_viewer_v5.json" | tr -d '\n '; echo
for t in a b c; do
  bash "$c/rob_blooddrinker_claude/scripts/shots.sh" "$p" 0e618d825fd44190b8cd010bea517f0a "$t" v5 \
    sf:Standing:0:front:body sq:Standing:0.5:quarter:body sr:Standing:0:right:body sb:Standing:0:rear:body \
    hd:Standing:0:quarter:head wk:Walking:0.4:right:body rn:Running:0.3:quarter:body at:Attack:0.6:quarter:body \
    hi:Hit:0.25:quarter:body dt:Death:0.8:quarter:body dd:Dead:0.5:quarter:body dr:Dead:0.5:right:body wf:Standing:0:front:skirt wr:Standing:0:rear:skirt | tail -1
done
