#!/bin/bash
set -eu
p=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra
s=$p/scripts/checks
f=$p/${M632_DIR:-export}/mm8_m632.glb
r=$p/review/${M632_FINAL:-a}
clips="Standing Walking Walk2 Running Sprint Attack Hit Fidget Death Dead"
python3 "$s/check_glb.py" "$f" "$p/${M632_DIR:-export}/mm8_m632_crossbow_astra.glb" > "$r/check.log"
python3 "$s/scan.py" "$f" > "$r/scan.log"
python3 "$s/gait_gate.py" "$f" > "$r/sway.log"
strideGate() {
    python3 "$s/postprocess/gait_gate.py" --world mm8 --model mm8_m632.glb --candidate "$f" \
        --set stride_length=1.375 --set run_stride_length=2.565 --set sprint_stride_length=2.740 "$@"
}
strideGate > "$r/gait.log"
strideGate --set walking=Walking > "$r/legacy.log"
python3 "$s/attack_energy.py" mm8_m632_astra mm8_m632.glb mm8_m632_crossbow_astra.glb R 1.05 Attack Crossbow > "$r/attack.log"
python3 "$s/arm_spin.py" > "$r/spin.log"
python3 "$s/energy.py" > "$r/energy.log"
python3 "$s/robe_wobble.py" "$f" $clips > "$r/wobble.log"
python3 "$s/cloth_motion.py" "$f" $clips > "$r/cloth.log"
for clip in $clips
do
    python3 "$s/arm_in_body.py" "$clip" 1.05
done > "$r/arm.log"
python3 "$p/scripts/summary.py" > "$r/summary.log"
/snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P "$p/scripts/grip.py" > "$r/grip.log"
