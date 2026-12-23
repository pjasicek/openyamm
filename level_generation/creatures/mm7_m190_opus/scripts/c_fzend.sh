# numbers and pictures of the freeze round, here on this PC by the CPU: clay GLB, its checks, gait gate, corpse, holes, look pictures, clips, freeze board; logs/fzend.log
D=$(dirname $0); source $D/env.sh; cd $P; PY=$P/../claude_shared/gltf_venv/bin/python
{ $PY -W ignore scripts/export_clay.py; python3 ../opus_wave/check_glb.py work/clay.glb; python3 ../claude_shared/postprocess/gait_gate.py --world mm7 --model mm7_m190.glb --candidate work/clay.glb --set sprint=Sprint --set run=Running --set walking=Walk2 | tail -16; $PY -W ignore work/tmp/corpse.py | sed 's/np.str_//g' | tail -1; } > work/logs/fzend.log 2>&1
bash $D/c_fzview.sh
export CYCLES_DEVICE=CPU; /snap/bin/blender --background --factory-startup --threads 5 --python ../claude_shared/look_check.py -- $P/work/clay.glb $P/work/tmp/look.png --turns "0,0;30,0;30,15;30,-15;-30,15;0,15;0,-15;-30,-15" --cols 4 2>&1 | grep -i "error\|saved" >> work/logs/fzend.log
python3 $D/compose_fz.py; ls -la --time-style=+%H:%M work/tmp/{r_run,r_oth,fz_run,look}.png review/freeze_check.png >> work/logs/fzend.log
