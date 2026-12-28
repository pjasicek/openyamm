export OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 PYTHONUNBUFFERED=1
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm8_m468_opus; V=$C/claude_shared/gltf_venv/bin/python; G=${GLB:-$P/export/mm8_m468.glb}; L=$P/work/logs
S=$(awk '/^- descriptor/{n++} n==1 && $1 ~ /^(run|sprint|stride_length|run_stride_length|sprint_stride_length|walking):$/ {printf "--set %s=%s ", substr($1,1,length($1)-1), $2}' $P/export/actors_rows.yml); echo "candidate rows: $S"
$V $C/claude_shared/gait_gate.py $G > $L/gait1.txt 2>&1 &
$V $C/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m468.glb --candidate $G $S > $L/gait2.txt 2>&1 &
$V $C/opus_wave/motion_trace/scan.py $G > $L/scan.txt 2>&1 &
/snap/bin/blender -b --factory-startup -t 2 -P $C/opus_wave/see_through.py -- $G LOD0 > $L/see.txt 2>&1 &
wait; tail -40 $L/gait1.txt; tail -30 $L/gait2.txt; tail -40 $L/scan.txt; tail -60 $L/see.txt
