#!/usr/bin/env bash
# head_picture.sh: the detailed head for the lead (review/b_head.png): front, both three-quarters, profile, head turned 40 degrees; colour above, clay below. After high_rig.py.
D=$(dirname "$(realpath "$0")"); P=$(dirname "$D"); H="mesh=high cols=5 at=B_Head zoom=.34,.34,.0 off=0,0,.005 px=4000"; V="Standing:front:@0 Standing:tq:@0 Standing:-35/0:@0 Standing:left:@0 Standing+40:front:@0"
bash "$D/bl.sh" "strip.py work/tmp/bh_c.png $V $H" -- "strip.py work/tmp/bh_g.png $V $H clay=1" && "$P/../claude_shared/gltf_venv/bin/python" -c "
import sys; from PIL import Image
a, b = (Image.open(sys.argv[1] + f'/work/tmp/bh_{k}.png').convert('RGB') for k in 'cg'); o = Image.new('RGB', (a.width, a.height * 2)); o.paste(a, (0, 0)); o.paste(b, (0, a.height)); o.save(sys.argv[1] + '/review/b_head.png')" "$P"
