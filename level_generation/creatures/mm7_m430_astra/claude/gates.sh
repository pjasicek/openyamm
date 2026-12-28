#!/usr/bin/env bash
# gates.sh <attack|clips|all>: number gates of work/claude/clay.glb -> review/claude/gates/*.txt (light, runs here)
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra; D=$P/work/claude/probes; B=$P/review/claude/gates; G=$P/work/claude/clay.glb; E=$P/work/claude/gate/ready; K=$P/work/claude/mm7_m430_dagger_astra.glb
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2; mkdir -p "$B" "$E"; cp "$G" "$E/mm7_m430.glb"; cp "$K" "$E/mm7_m430_dagger_astra.glb"
python3 "$P/claude/probes.py" "$G" > /dev/null
python3 "$D/energy.py" mm7_m430_astra/work/claude/gate mm7_m430.glb mm7_m430_dagger_astra.glb R .60 Attack Dagger > "$B/energy.txt"
sed "s#mm7_m430_astra/ready#mm7_m430_astra/work/claude/gate/ready#g; s#'mm7_m430_astra'#'mm7_m430_astra/work/claude/gate'#g" "$D/arm_in_body.py" > "$D/arm2.py"; python3 "$D/arm2.py" Attack .60 > "$B/arm.txt" 2>&1
python3 "$D/arm_spin.py" "$G" > "$B/spin.txt"; python3 "$D/scan.py" "$G" > "$B/scan.txt"
python3 "$D/contacts.py" ${2:-Attack} > "$B/contacts_${1}.txt"
if [ "$1" != attack ]; then for q in cloth_motion robe_wobble; do python3 "$D/$q.py" "$G" Standing Walking Jog Sprint Running Fidget Attack Hit Death Dead > "$B/$q.txt"; done; python3 "$D/gait_gate.py" "$G" > "$B/sway.txt"; PYTHONPATH=/home/pjasicek/github/OpenYAMM/tools python3 "$D/check_winding.py" "$G" "$K" > "$B/winding.txt"; python3 "$D/check_glb.py" "$G" "$K" > "$B/check.txt"; fi
echo gates done
