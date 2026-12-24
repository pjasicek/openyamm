"""standing_as.py <actors.yml> <out> <clip>: the vampire rows with another clip in the standing role, for moving.sh only."""
import re, sys
s = open(sys.argv[1]).read(); n = 0
def row(m):
    global n; t = m[0]
    if 'mm7_m422.glb' not in t: return t
    n += 1; return re.sub(r'(?<=\n    standing: )\w+', sys.argv[3], t)
s = re.sub(r'- descriptor:.*?(?=\n- descriptor:|\n# |\Z)', row, s, flags=re.S); assert n == 3, n; open(sys.argv[2], 'w').write(s)
