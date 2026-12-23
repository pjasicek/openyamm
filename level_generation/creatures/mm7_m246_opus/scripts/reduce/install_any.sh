#!/usr/bin/env bash
# install_any.sh <project> [back] <model> [<model> ...]: installs work/reduce/candidate/<model>.glb (GLB only, never actors.yml) after a checked backup in work/reduce/before/ (source, cooked GLB and its cooked textures); "back" installs the
# sources of before/ again.
set -euo pipefail; H=$(realpath "$(dirname "$0")"); C=$(realpath $H/../../..); G=$(realpath $C/../..); P=$C/$1; shift; W=$P/work/reduce; S=$G/assets_source/worlds/mm7/models; D=$G/assets_dev/worlds/mm7/models; export TMPDIR=$P/work/tmp
from=$W/candidate; [[ $1 == back ]] && { from=$W/before; shift; }
if [[ $from == */candidate ]]; then mkdir -p $W/before/assets_dev
  for m in "$@"; do cmp $S/$m.glb $W/before/$m.glb; cp $D/$m.glb $W/before/assets_dev/$m.glb; cmp $D/$m.glb $W/before/assets_dev/$m.glb; done
  python3 - "$D" "$W/before/assets_dev" "$@" <<'PY'
import filecmp, json, shutil, struct, sys; from pathlib import Path
d, o = map(Path, sys.argv[1:3]); k = 0
for m in sys.argv[3:]:
    b = (d / f'{m}.glb').read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    for i in j.get('images', []):
        if 'uri' in i: t = o / i['uri']; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(d / i['uri'], t); assert filecmp.cmp(d / i['uri'], t, False); k += 1
print('cooked textures in the backup', k)
PY
fi
for m in "$@"; do cp $from/$m.glb $P/export/$m.tmp; mv $P/export/$m.tmp $P/export/$m.glb; $C/opus_wave/heavy3.sh 8 python3 $G/tools/install_model.py $P/export/$m.glb --world mm7; cmp $S/$m.glb $from/$m.glb; sha256sum $S/$m.glb $D/$m.glb; done; python3 $C/opus_wave/cooked_check.py
