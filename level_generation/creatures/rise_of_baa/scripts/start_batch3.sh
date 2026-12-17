#!/usr/bin/env bash
# Lane L8 batch 3 (wave 2 T families, ORCHESTRATOR.md §5, the Magog King excepted): start every family
# (start_family.sh: folders, lease, base sha256, summary, preview), then its silhouette sheet against Maestro.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
rob=$repo/level_generation/creatures/rise_of_baa/scripts
while read -r fam rel sets; do
  [ -z "$fam" ] && continue
  echo "== $fam"
  bash "$rob/start_family.sh" "$fam" "$rel" || { echo "START FAILED $fam"; continue; }
  p=$repo/level_generation/creatures/rob_${fam}_claude
  # shellcheck disable=SC2086
  python3 "$rob/silhouette_sheet.py" "$p" "$p/work/base_preview.png" $sets || echo "SHEET FAILED $fam"
done <<'LIST'
corrupted_angel worlds/mm7/models/mm7_m150.glb xm1002w
skeleton worlds/mm7/models/mm7_m398.glb xm1199 xm1200 xm1201
spider worlds/mm6/models/mm6_spi1.glb xm1202 xm1203 xm1204
serpentfly worlds/mm6/models/mm6_drg1.glb xm1028 xm1029 xm1030
griffin worlds/mm7/models/mm7_m258.glb xm1082 xm1083 xm1084
harpy worlds/mm7/models/mm7_m262.glb xm1085 xm1086 xm1087
roc worlds/mm7/models/mm7_m390.glb xm1193 xm1194 xm1195
hydra worlds/mm7/models/mm7_m266.glb xm1088 xm1089 xm1090
djinn worlds/mm6/models/mm6_djn.glb xm1067 xm1068 xm1069
titan worlds/mm7/models/mm7_m414.glb xm1211 xm1212 xm1213
drake worlds/mm8/models/mm8_m560.glb xm1226 xm1227 xm1228
dragon worlds/mm7/models/mm7_m182.glb xm1025 xm1026 xm1027 xm1431 xm1432 xm1262
storm_elemental worlds/mm6/models/mm6_aie1.glb xm1034 xm1035 xm1036
earth_elemental worlds/mm8/models/mm8_m504.glb xm1037 xm1038 xm1039
fire_elemental worlds/mm6/models/mm6_fie1.glb xm1040 xm1041 xm1042
LIST
