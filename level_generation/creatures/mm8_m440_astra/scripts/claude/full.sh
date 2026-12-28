# body to grey GLB: skin, hip, cloth, gear, reduction, export. full.sh [skin triangles]
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; C=$P/scripts/claude; export OMP_NUM_THREADS=3 OPENBLAS_NUM_THREADS=3; set -e
python3 $C/body.py; python3 $C/cloth.py rig; python3 $C/hipline.py; python3 $C/cloth.py rig; python3 $C/cloth.py sim | sort | cut -c1-90; bash $P/work/c/low.sh ${1:-4430} 850 | grep -v "  "; python3 $C/settle.py; EXPORT=c python3 $C/export.py | tail -1; python3 $C/gap.py
