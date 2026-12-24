"""bind.py <actors.yml in> <out>: the strides of the six rows of mm8_m416.glb (text edit, everything else untouched). Clip names, looks, sockets, events and attachments stay as they are."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0; RUN = dict(Walking='1.659', Jog2='2.266')
for i, b in enumerate(parts):
    if 'model: worlds/mm8/models/mm8_m416.glb' not in b: continue
    run = re.search(r'(?m)^    run: (\w+)$', b)[1]
    def put(pat, new, need=1):
        global b
        b, k = re.subn(pat, new, b); assert k == need or need is None, (pat, k, b[:300])
    put(r'(?m)^    stride_length: .*$', '    stride_length: 1.346'); put(r'(?m)^    run_stride_length: .*$', '    run_stride_length: ' + RUN[run]); put(r'(?m)^    sprint_stride_length: .*$', '    sprint_stride_length: 3.304', None)
    parts[i] = b; n += 1
print('bound', n); assert n == 6; open(sys.argv[2], 'w').write(''.join(parts))
