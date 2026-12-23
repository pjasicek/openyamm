#!/usr/bin/env bash
# lodview.sh <out.png> <LOD number> spec ... : one LOD of export/mm6_lch.glb, see lodview.py. TIER=1..2 shows a colour variant
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; export TMPDIR=$P/work/tmp; o=$1; l=$2; shift 2
python3 - $P/export/mm6_lch.glb $P/work/tmp/lod$l.glb $l <<'Q' || exit 1
import sys, json, struct
b = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); rest = b[20 + n:]; N = {x.get('name'): x for x in d['nodes']}
N['Lich']['mesh'] = next(i for i, m in enumerate(d['meshes']) if m['name'] == 'Lich' + ('' if sys.argv[3] == '0' else '_LOD' + sys.argv[3])); j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(rest)) + struct.pack('<I4s', len(j), b'JSON') + j + rest)
Q
$P/../opus_wave/heavy3.sh 6 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python $P/scripts/lodview.py -- $P/work/tmp/lod$l.glb $o Lich "$@" > $P/work/logs/lodview_$l.log 2>&1 || tail -5 $P/work/logs/lodview_$l.log
