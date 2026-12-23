# head, high, low and the face pictures by the CPU: c_try3.sh [low]
D=$(dirname $0); source $D/env.sh; { [ "$1" = low ] || { TAIL=60 B head.py | grep "lids\|HEAD\|rror\|line"; B high.py; }; TAIL=60 B low.py | grep "LOW\|hem\|unfold\|rror\|line"; } > $P/work/logs/fz.log 2>&1; grep "rror\|cheek" $P/work/logs/fz.log
[ -f /usr/share/vulkan/icd.d/lvp_icd.json ] && export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json VK_DRIVER_FILES=/usr/share/vulkan/icd.d/lvp_icd.json LP_NUM_THREADS=4
L=$P/work/low.blend; H=$P/work/high.blend; Z=$P/work/tmp
S $L $Z/z_face.png at=0,-.12,1.10 size=.24 res=900 views=front,tq,left cull=1 & S $H $Z/z_hface.png at=0,-.12,1.10 size=.24 res=900 views=front,tq,left cull=1 & S $L $Z/z_lh.png at=0,-.06,1.08 size=.60 res=900 views=front,tq,left cull=1 & S $H $Z/z_hh.png at=0,-.06,1.08 size=.60 res=900 views=front,tq,left cull=1 & wait
python3 -c "
from PIL import Image
for o,n in (('fa.png',('z_hface','z_face')),('fb.png',('z_hh','z_lh'))):
    im=[Image.open('$Z/'+x+'.png').convert('RGB') for x in n]; c=Image.new('RGB',(im[0].width,im[0].height*2)); [c.paste(q,(0,i*im[0].height)) for i,q in enumerate(im)]; c.save('$Z/'+o)"
