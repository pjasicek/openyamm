# waits for a tunic newer than $1 (epoch), then garments -> low -> rig -> clips -> strips
export TMPDIR=$(dirname "$(dirname "$(readlink -f "$0")")")/work/tmp; P=$(dirname $(dirname $(readlink -f $0))); while [ ! -s $P/work/tunic.blend ] || [ $(stat -c %Y $P/work/tunic.blend) -lt ${1:-0} ]; do sleep 3; done
bash $P/scripts/chain.sh && OMP_NUM_THREADS=6 $P/../claude_shared/gltf_venv/bin/python $P/scripts/clips.py 2>&1 | tail -30
