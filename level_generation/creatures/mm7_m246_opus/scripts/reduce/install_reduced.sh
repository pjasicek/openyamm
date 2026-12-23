#!/usr/bin/env bash
# install_reduced.sh [back]: installs work/reduce/candidate/mm7_m246{,_sword}.glb (body and sword only, no actors.yml); "back" installs the sources of work/reduce/before/ again.
set -euo pipefail; G=/home/pjasicek/github/OpenYAMM; P=$G/level_generation/creatures/mm7_m246_opus; W=$P/work/reduce; H=$P/../opus_wave/heavy3.sh; S=$G/assets_source/worlds/mm7/models; D=$G/assets_dev/worlds/mm7/models; export TMPDIR=$P/work/tmp
from=$W/candidate; [[ ${1:-} == back ]] && from=$W/before
if [[ ${1:-} != back ]]; then
  sha256sum --quiet -c $W/before/SHA256SUMS
  for m in mm7_m246 mm7_m246_sword; do cmp $S/$m.glb $W/before/$m.glb; cmp $D/$m.glb $W/before/assets_dev/$m.glb; cmp $P/export/$m.glb $W/before/export/$m.glb; done
  echo "2832f5ec38a95eaea91f5fad007104c345a5b33e97ebdd5fa46d32fb14f898e6  $from/mm7_m246.glb
d636834b23d5f40ab553c015228f009739bdae6ac9d70eb31c78c4d09ad44753  $from/mm7_m246_sword.glb" | sha256sum -c
  python3 - "$D" "$W/before/assets_dev" <<'PY'
import json, shutil, struct, sys; from pathlib import Path
d, o = map(Path, sys.argv[1:]); k = 0
for m in ('mm7_m246', 'mm7_m246_sword'):
    b = (d / f'{m}.glb').read_bytes(); j = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    for i in j.get('images', []):
        if 'uri' in i: t = o / i['uri']; t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(d / i['uri'], t); k += 1
print('cooked textures in the backup', k)
PY
fi
for m in mm7_m246 mm7_m246_sword; do cp $from/$m.glb $P/export/$m.tmp; mv $P/export/$m.tmp $P/export/$m.glb; $H 8 python3 $G/tools/install_model.py $P/export/$m.glb --world mm7; done
sha256sum $S/mm7_m246.glb $S/mm7_m246_sword.glb $D/mm7_m246.glb $D/mm7_m246_sword.glb; python3 $P/../opus_wave/cooked_check.py
