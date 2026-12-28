# usage: bash on_doll.sh <n>     work/doll_head_q<n>.png onto the green doll -> work/doll/s<n>, work/doll_s<n>_check.png
mkdir -p work/doll/s$1 && cp work/doll/middle/*.png work/doll/s$1/
python doll_head.py on work/doll/middle work/doll_head_in.png work/doll_head_q$1.png work/doll/s$1/grlbbod.png
python doll_look.py work/doll_s$1.png work/doll/s$1
python - $1 <<'P'
import sys
from PIL import Image
n = sys.argv[1]
b = Image.open(f'work/doll/s{n}/grlbbod.png').crop((10, 0, 130, 150)).resize((960, 1200), Image.LANCZOS)
d = Image.open(f'work/doll_s{n}.png').crop((0, 0, 980, 1150))
o = Image.new('RGB', (1940, 1200), (60, 56, 52))
o.paste(b, (0, 0), b)
o.paste(d, (960, 0))
o.save(f'work/doll_s{n}_check.png')
P
