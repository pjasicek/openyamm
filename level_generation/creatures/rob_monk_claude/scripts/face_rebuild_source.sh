#!/usr/bin/env bash
# T2R face graft: rebuild work/source_mm6_mnk1.glb from the base: LOD0 face (the accepted face_graft.py call), LOD1
# face, then the shadow copies. Prints the sha256 after each write.
set -euo pipefail
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude
S=$P/scripts
python3 $S/face_graft.py --scale 0.9 --lift -0.025 --back -0.01 --chin 1.452 --eye-cut 0.002 --target 850 --write \
    | tail -1
python3 $S/face_lod1.py --write | tail -1
sha256sum $P/work/source_mm6_mnk1.glb
python3 $S/face_shadow.py
sha256sum $P/work/source_mm6_mnk1.glb
