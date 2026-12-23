export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
D=$(dirname "$(realpath "$0")"); P=$(realpath $D/..); PY=$D/../../claude_shared/gltf_venv/bin/python
"$D/chain.sh" 8 skin.py headgear.py armour.py high.py low.py rig_mesh.py || { echo CDONE; exit 1; }
$PY $D/peekpose.py k1 Attack 0 B_R_Hand .34 300:10 270:0 240:20 180:10 & $PY $D/peekpose.py k2 Attack 57 B_R_Hand .34 330:20 285:25 255:-10 200:30 & $PY $D/peekpose.py strap Standing 0 0,.02,1.55 .55 330:35 30:35 150:35 210:35 & wait; echo CDONE
