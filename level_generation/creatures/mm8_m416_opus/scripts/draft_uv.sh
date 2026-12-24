#!/bin/bash
# draft of the unwrap and the normal bake (nothing frozen): draft_uv.sh <Head|Body>
P=$(cd "$(dirname "$0")/.." && pwd); export TMPDIR=$P/work/tmp; B="/snap/bin/blender --background --factory-startup"
$B --python $P/scripts/uv.py -- $1 && $B --python $P/scripts/bake.py -- $1
