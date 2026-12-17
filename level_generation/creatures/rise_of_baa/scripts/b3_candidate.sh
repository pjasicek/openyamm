#!/usr/bin/env bash
# Lane B3 (T2R): after b3_build.sh: l6_lod.sh (far LODs, heavyslot 16) -> LOD1 UV fit -> b3_viewer.py ->
# b3_after_shots.sh (shots, before/after and vs-Maestro sheets) -> b3_gates.sh (heavyslot 16).
# Each step's output in work/b3_candidate.log. Usage: b3_candidate.sh <family> [skip-lod]
set -uo pipefail
f=$1
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
L=$P/work/b3_candidate.log
: > "$L"
mkdir -p "$P/work/before"
step() { echo "== $* $(date +%H:%M:%S)" | tee -a "$L"; }
if [[ ${2:-} != skip-lod ]]; then
    step lod
    bash "$S/heavyslot.sh" 16 bash "$S/l6_lod.sh" "$f" >> "$L" 2>&1 || { echo "lod failed" | tee -a "$L"; exit 1; }
fi
# The Earth Elemental's separate body and rubble pass also needs this fit.
# Preserve the first Drake build, approved before the UV correction pass.
case "$f" in
    skeleton|zombie|earth_elemental|dragon)
        step lod1
        out="$P/work/rob_${f}_lod1_fit.glb"
        model="$P/export/rob_$f.glb"
        "$C/../../tools/heavy.sh" 6 env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 \
            python3 "$S/../lanes/b2/b2_lod1.py" "$f" "$model" "$out" >> "$L" 2>&1 ||
            { echo "lod1 failed" | tee -a "$L"; exit 1; }
        mv "$out" "$model" || exit 1
        ;;
esac
step viewer
python3 "$S/b3_viewer.py" "$f" >> "$L" 2>&1 || { echo "viewer failed" | tee -a "$L"; exit 1; }
step shots
bash "$S/b3_after_shots.sh" "$f" >> "$L" 2>&1 || { echo "shots failed" | tee -a "$L"; exit 1; }
step gates
bash "$S/heavyslot.sh" 16 bash "$S/b3_gates.sh" "$f" >> "$L" 2>&1
step done
sha256sum "$P/export/rob_$f.glb" | tee -a "$L"
