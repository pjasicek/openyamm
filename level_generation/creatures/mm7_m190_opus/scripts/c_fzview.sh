# the pictures of the clips in the freeze round, drawn by the CPU: c_fzview.sh (through heavy3.sh 5)
D=$(dirname $0); source $D/env.sh; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json LP_NUM_THREADS=6; Z=../work/tmp
bash $D/c_view.sh $Z/fz_run zoom=1.5,1.3,.75 Running:front:.07,.2,.4
bash $D/c_view.sh $Z/r_run zoom=1.5,1.1,.75 Running:front:0,.07,.13,.2,.27,.33,.4,.47 Running:left:0,.07,.13,.2,.27,.33,.4,.47 Sprint:front:0,.07,.13,.17,.23,.27,.33,.37 Sprint:left:0,.07,.13,.17,.23,.27,.33,.37
bash $D/c_view.sh $Z/r_oth zoom=1.75,1.4,.9 Attack:front:0,.1,.3,.5,.6,.64,.8,1.1 Attack:left:0,.1,.3,.5,.6,.64,.8,1.1 Death:tqr:.2,.4,.6,.8,1,1.6 Walk2:front:0,.1,.2,.3,.4,.5,.6 Hit:tq:0,.1,.2,.33,.6
