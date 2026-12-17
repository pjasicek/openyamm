#!/usr/bin/env bash
# Crossbowman (lane L6b, "helmets + crossbow"): the body's clips for the crossbow, from the gated candidate saved in
# work/before/rob_crossbowman_pre_xb.glb (sha bfeb9340...). Steps:
#  1. the crossbow, its tiller and grip proxies (xb_crossbow.py);
#  2. the clips (xb_clips.py: retarget, right fist from the base, wrists clamped, floor);
#  3. the right thumb re-solved round the crossbow's longer grip (fist_solve_rob.py --fingers 0; the base's bow
#     thumb lay over the end of a shorter handle);
#  4. the left hand closed on the tiller (fist_solve_rob.py --virtual, support_hand_rob.py), as a support grip:
#     a first pass of support_hand_rob.py shows where the clip's hand lands round the tiller; xb_roll.py turns the
#     hand about its handle line so the palm lies under the stock (wrist 215 deg round the section from the far
#     side); xb_lgrip.py fits the fingers to the octagonal section (curled under and round the far side, thumb along
#     the near side, fist_L_grip.json); support_hand_rob.py locks that hand; xb_twist.py rekeys the forearm twist
#     bone from the final hand (the coordinator's review 2026-12-11: flat palm, straight fingers, loose thumb);
#  5. gates without Blender: grip gate on both hands (right on the grip proxy, left on the tiller proxy, on the clips
#     where the left hand holds: Death lets go as he falls, Fidget is the base's one-handed carry), the hands' tiller
#     clearance, quaternion sign flips.
# Usage: xb_build.sh <out glb>      (logs in work/l6b/build/)
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/rob_crossbowman_claude
S=$R/level_generation/creatures/rise_of_baa/scripts
G=$R/level_generation/creatures/claude_shared/gltf_venv/bin/python
OUT=$1
W=$P/work/l6b/build
mkdir -p "$W"
python3 "$P/scripts/xb_crossbow.py"
python3 "$P/scripts/xb_clips.py" "$P/work/before/rob_crossbowman_pre_xb.glb" "$W/clips.glb" | tee "$W/clips.txt"
python3 "$S/fist_solve_rob.py" "$W/clips.glb" "$P/work/l6b/grip_proxy.glb" "$W/clips_thumb.glb" --socket Bow \
  --radius 0.0165 --grip=-0.065,0.10 --side R --fingers 0 --clip Standing | tee "$W/thumb_R.txt"
if [ ! -f "$P/work/l6b/fist_L.glb.fist.json" ] || [ "${XB_REFIST:-0}" = 1 ]; then
  python3 "$S/fist_solve_rob.py" "$W/clips_thumb.glb" "$P/export/rob_crossbowman_crossbow.glb" "$P/work/l6b/fist_L.glb" \
    --socket Bow --radius 0.017 --grip=-0.06,0.06 --side L --virtual --virtual-tilt=-8 --place --wrap --pack \
    --gap 0.2 --palm-clear 0.2 --clip Standing | tee "$W/fist_L.txt"
fi
SUP=(--props "$P/work/l6b/tiller_proxy.glb" --socket Bow --side L --clips Standing,Walking,Running,Attack,Hit,Death,Dead
     --s-range=-0.31,-0.24 --shaft-r 0.03 --on 0.18 --fps 120)
python3 "$S/support_hand_rob.py" "$W/clips_thumb.glb" "$W/clips_sup.glb" --fist "$P/work/l6b/fist_L.glb.fist.json" \
  "${SUP[@]}" | tee "$W/support.txt"
python3 "$P/scripts/xb_roll.py" "$W/clips_thumb.glb" "$W/clips_sup.glb" "$P/work/l6b/fist_L.glb.fist.json" \
  "$W/clips_roll.glb" | tee "$W/roll.txt"
python3 "$S/support_hand_rob.py" "$W/clips_roll.glb" "$W/clips_sup_r.glb" --fist "$P/work/l6b/fist_L.glb.fist.json" \
  "${SUP[@]}" | tee -a "$W/support.txt"
python3 "$P/scripts/xb_lgrip.py" "$W/clips_sup_r.glb" "$P/work/l6b/fist_L.glb.fist.json" "$P/work/l6b/fist_L_grip.json" \
  | tee "$W/lgrip.txt"
python3 "$S/support_hand_rob.py" "$W/clips_roll.glb" "$W/clips_sup2.glb" --fist "$P/work/l6b/fist_L_grip.json" \
  "${SUP[@]}" | tee -a "$W/support.txt"
python3 "$P/scripts/xb_twist.py" "$W/clips_sup2.glb" "$OUT" | tee "$W/twist.txt"
set +e
"$G" "$S/grip_audit_gate.py" "$OUT" --side R --prop "$P/work/l6b/grip_proxy.glb" --node Bow \
  --axis-hint 0,1,0 --json "$W/grip_R.json" | tee "$W/grip_R.txt"
"$G" "$S/grip_audit_gate.py" "$OUT" --side L --prop "$P/work/l6b/tiller_proxy.glb" --node Bow \
  --clips Standing,Walking,Running,Attack,Hit --json "$W/grip_L.json" | tee "$W/grip_L.txt"
python3 "$P/scripts/xb_handclear.py" "$OUT" | tee "$W/handclear.txt"
python3 "$P/scripts/xb_flips.py" "$OUT" | tail -1 | tee "$W/flips.txt"
echo "XB_BUILD done $OUT"
