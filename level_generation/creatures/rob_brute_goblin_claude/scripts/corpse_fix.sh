#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the brute goblin. The corpse (as the base MM7 Goblin's, mm7_m246) lay
# propped on its topknot with the torso 12 cm, the pelvis 23 cm and the feet 13-17 cm up, the flail held up at 53 cm,
# its chain swinging through Dead and the right arm jumping 20 cm from Death's end into Dead. Now: the head rolls 60 deg
# to its left (the topknot off the floor), the body pitches 18 deg about the chest so the hips come down, torso and
# pelvis on the floor and the legs lowered. The upper arm turns outward and rolls about the elbow axis. The wrist
# pivots in place, the arm clears the floor, and the hand starts settling at 0.88 s before the rest at 1.4 s.
# death_lift. Then the chain is simulated again for Death and Dead only (flail_keys.py with FLAIL_CLIPS=Death,Dead
# FLAIL_REST=Death:Dead): it comes to rest over Death's last 0.6 s and Dead holds it, the ball's spikes on the floor.
# Keys: scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb> scripts/corpse_fix_spec.json
# scripts/corpse_fix_keys.json). A glb that already carries the body keys is copied unchanged (no second chain pass).
# Run it on the export after flail_build.sh and the F1 fist solve. Usage: corpse_fix.sh <in glb> <out glb>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../rise_of_baa/scripts")
tmp=$(mktemp --suffix=.glb)
trap 'rm -f "$tmp"' EXIT
log=$(python3 "$S/corpse_fix.py" apply "$1" "$tmp" "$here/corpse_fix_keys.json")
echo "$log"
if [[ "$log" == *"already carries the keys"* ]]; then
    cp "$1" "$2"
    exit 0
fi
FLAIL_CLIPS=Death,Dead FLAIL_REST=Death:Dead python3 "$here/flail_keys.py" "$tmp" "$2" \
    "$here/../review/flail_keys_corpse.json" | tail -3
