#!/bin/bash
# sheets.sh: the grey pictures of STOP A in review/claude/grey (game mesh and dense mesh)
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm7_7m452_astra; K=$P/scripts/claude; PY=$C/claude_shared/gltf_venv/bin/python; O=$P/review/claude/grey; W1=$P/work/claude; mkdir -p $O; export OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2
$PY $K/overlay.py $W1/rig.npz $W1/bill.npz $W1/clips.npz $O/five_views_beside_sprite.png &
$PY $K/posed.py $O/five_views_game_mesh.png Standing:0 900 5 0:2:0:0:.93:1.95,45:2:0:0:.93:1.95,90:2:0:0:.93:1.95,135:2:0:0:.93:1.95,180:2:0:0:.93:1.95 &
$PY $K/posed.py $O/five_views_dense_mesh.png Standing:0 900 5 0:2:0:0:.93:1.95,45:2:0:0:.93:1.95,90:2:0:0:.93:1.95,135:2:0:0:.93:1.95,180:2:0:0:.93:1.95 high &
wait
H=0:0:B_Head:.5,45:5:B_Head:.5,90:0:B_Head:.5,135:5:B_Head:.5,180:0:B_Head:.5,225:5:B_Head:.5,270:0:B_Head:.5,315:5:B_Head:.5
$PY $K/posed.py $O/head_game_mesh.png Standing:0 800 4 $H & $PY $K/posed.py $O/head_dense_mesh.png Standing:0 800 4 $H high &
N=0:15:B_L_Hand:.3,45:10:B_L_Hand:.3,180:10:B_L_Hand:.3,0:70:B_L_Hand:.3,330:10:B_R_Hand:.3,270:10:B_R_Hand:.3,200:10:B_R_Hand:.3,0:70:B_R_Hand:.3
$PY $K/posed.py $O/hands_game_mesh.png Standing:0 700 4 $N & $PY $K/posed.py $O/hands_dense_mesh.png Standing:0 700 4 $N high &
wait
G=0:5:.14:0:1.30:.5,45:5:.14:0:1.30:.5,90:5:.14:0:1.30:.5,180:5:0:0:1.30:.7,0:5:0:0:.98:.5,90:5:0:0:.98:.5,180:5:0:0:.98:.5,0:5:0:0:.82:.55
$PY $K/posed.py $O/fleece_belt_game_mesh.png Standing:0 700 4 $G nobill & $PY $K/posed.py $O/fleece_belt_dense_mesh.png Standing:0 700 4 $G nobill high &
B=0:5:.17:0:.24:.55,90:5:.17:0:.24:.55,180:5:.17:0:.24:.55,0:45:.17:0:.35:.6,0:5:-.42:-.25:1.18:.75,180:5:-.42:-.25:1.18:.75,60:15:-.42:-.25:1.18:.75,320:-15:-.42:-.25:1.18:.75
$PY $K/posed.py $O/boots_billhook_game_mesh.png Standing:0 700 4 $B & $PY $K/posed.py $O/boots_billhook_dense_mesh.png Standing:0 700 4 $B high &
wait; ls -la $O
