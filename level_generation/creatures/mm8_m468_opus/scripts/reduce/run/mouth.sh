# mouth.sh <level ...>: mouth of the far levels: shape, charts of the head, bake (head only) -> work/reduce/bake
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_opus; V="$P/../claude_shared/gltf_venv/bin/python -W ignore"
if [ -z "${WAVE_HEAVY:-}" ]; then $V $P/scripts/reduce/mouth.py shape $@ | grep "^LOD"; exec "$P/../opus_wave/wave_heavy.sh" g 8 "$0" "$@"; fi
export TMPDIR=$P/work/reduce/tmp OPENBLAS_NUM_THREADS=3; mkdir -p $TMPDIR; D=$P/work/tmp/r5/bake
for l in $@; do ( /snap/bin/blender -b --factory-startup -t 4 --python-exit-code 1 -P $P/scripts/reduce/uv.py -- $l $P/work/reduce/m$l.npz $P/work/reduce/m${l}_uv.npz Head > $TMPDIR/m$l.txt 2>&1; grep "^UV \|Error\|FALLBACK" $TMPDIR/m$l.txt | cut -c1-300; $V $P/scripts/reduce/mouth.py uv $l; $V $P/scripts/reduce/bake.py $l $P/work/reduce/u$l.npz $D > $TMPDIR/b$l.txt 2>&1; tail -4 $TMPDIR/b$l.txt | cut -c1-300 ) & done; wait
