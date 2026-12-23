# raised arms close, back faces culled, drawn by the CPU: c_arm.sh -> review/armpits.png
D=$(dirname $0); source $D/env.sh; [ -f /usr/share/vulkan/icd.d/lvp_icd.json ] && export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json LP_NUM_THREADS=6; B armview.py | grep -i "rror\|line"
