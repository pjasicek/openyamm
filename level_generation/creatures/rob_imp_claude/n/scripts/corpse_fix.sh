#!/usr/bin/env bash
# Audit fix lane F2 (2026-12-12) corpse fix for the imp: Maestro's dead imp (xm1076xa*) lies face down, flat, wings
# spread; ours lay on its back with both arms up. Dead: the body pitched 180 deg over its head (turn_body about
# the hips' left-right axis; a roll about the spine swept a wing through the floor and death_lift then hopped the
# body 30 cm mid-fall, a new pelvis_max FAIL), the torso grounded, arms, wings and the left leg lifted out of the
# floor, the right leg and tail lowered onto it, the left calf
# folded down (lift_chain / lower_chain), the left arm swung 20 deg in, off the folded left wing; Death eases every
# joint into it from 0.3 to 1.2 s (the left arm from 0.6 s, so the hand does not pass through the wing), the roots
# turning about Bip01 Spine1 (match_dead), lifted where a foot would cut the floor (death_lift). Writes the
# solved keys of scripts/corpse_fix_keys.json (corpse_fix.py solve <pre-fix glb> scripts/corpse_fix_spec.json
# scripts/corpse_fix_keys.json) into a copy. Idempotent. finish_runtime.sh runs it. Usage: corpse_fix.sh <in> <out>
set -euo pipefail
here=$(dirname "$(readlink -f "$0")")
S=$(readlink -f "$here/../../../rise_of_baa/scripts")
python3 "$S/corpse_fix.py" apply "$1" "$2" "$here/corpse_fix_keys.json"
