#!/bin/bash
# unwrap of one set on the server, else here: uv_run.sh <Head|Body>
P=$(cd "$(dirname "$0")/.." && pwd); O=$P/../opus_wave; export TMPDIR=$P/work/tmp; C="/snap/bin/blender --background --factory-startup --python $P/scripts/uv.py -- $1"
CAP=8 bash $O/on_server.sh $C; [ $? = 75 ] && bash $O/heavy3.sh 8 $C
