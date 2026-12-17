#!/usr/bin/env bash
# Review-viewer GLBs (prop merged rigid on Xbase, viewer_rob.py) for the grip gate, for the installed body and v2,
# without leaving the review viewer changed: review/viewer/ is copied to work/before/viewer_pre_grip/ first and
# restored at the end. Output: review/grip_audit/viewer_glb/<body tag>_<tier>.glb (a = spear, b = glaive).
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude
V=$P/review/viewer
B=$P/work/before/viewer_pre_grip
O=$P/review/grip_audit/viewer_glb
mkdir -p "$O"
if [ ! -d "$B" ]; then cp -a "$V" "$B"; fi
for tag in installed v2; do
    if [ "$tag" = installed ]; then body=$P/export/rob_soldier.glb; else body=$P/export/rob_soldier_v2.glb; fi
    python3 "$P/scripts/viewer_rob.py" "$body" a=export/rob_soldier_spear.glb b=export/rob_soldier_glaive.glb \
        > "$O/viewer_$tag.log" 2>&1
    for t in a b; do
        f=$(grep -o "^VIEWER rob_soldier_${t}_[A-Za-z0-9_]*\.glb" "$O/viewer_$tag.log" | head -1 | cut -d' ' -f2)
        cp "$V/$f" "$O/${tag}_${t}.glb"
    done
done
# restore the review viewer exactly as it was
cp -a "$B"/. "$V"/
for f in "$V"/rob_soldier_*.glb; do
    [ -e "$B/$(basename "$f")" ] || rm -f -- "$f"
done
ls -la "$O"
diff -r "$B" "$V" && echo "viewer restored"
