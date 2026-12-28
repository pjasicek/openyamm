#!/usr/bin/env bash
# both.sh <out name> <part files> <grey.py args>: detailed and game mesh, one above the other -> work/tmp/v_<name>.png
P=$(dirname "$(dirname "$(realpath "$0")")"); n=$1; f=$2; shift 2
bash $P/scripts/bl.sh "grey.py work/tmp/a_$n.png $f which=high $*" "grey.py work/tmp/b_$n.png $f which=low $*" | grep -E "TRI|rror"
$P/../claude_shared/gltf_venv/bin/python -c "
import sys; from PIL import Image; a=[Image.open(f'$P/work/tmp/{k}_$n.png') for k in 'ab']; o=Image.new('RGB',(a[0].width,sum(x.height for x in a))); o.paste(a[0],(0,0)); o.paste(a[1],(0,a[0].height)); o.save('$P/work/tmp/v_$n.png'); print('$P/work/tmp/v_$n.png',o.size)"
