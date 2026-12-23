# the turned head: numbers (lookgate.py) and pictures (look_check.py, work/tmp/look.png), by the CPU
D=$(dirname $0); source $D/env.sh; cd $P; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json
$P/../claude_shared/gltf_venv/bin/python -W ignore scripts/export_clay.py; B lookgate.py > work/logs/look.log
/snap/bin/blender --background --factory-startup --threads 5 --python ../claude_shared/look_check.py -- $P/work/clay.glb $P/work/tmp/look.png --turns "30,15;-30,15;0,15;30,0;30,-6;-30,-6;0,-6;0,-15" --cols 4 2>&1 | grep -i "error"
