# all pictures of STOP A drawn by the CPU (lavapipe), for when the graphics card is full: soft.sh [arm]
D=$(dirname $0); source $D/env.sh; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json LP_NUM_THREADS=6
[ "$1" = arm ] && { time bash $D/c_arm.sh; exit 0; }
cd $P; TAIL=80 B see_through.py $P/work/clay.glb > work/logs/see.log; bash $D/c_stopa.sh > work/logs/stopa.log 2>&1
bash $D/c_view.sh skirt_check zoom=.95,1.15,.62 Sprint:front:.27,.30,.333,.367 Sprint:tqr:.27,.30,.333,.367 Running:front:0,.23,.467,.50 Walk2:front:.03,.1,.4,.5 Attack:tqr:.64,.75,.85,.95 Death:front:.70,.767,.833,.867 > $P/work/logs/skirtview.log 2>&1
bash $D/c_extra.sh; bash $D/c_arm.sh; true
