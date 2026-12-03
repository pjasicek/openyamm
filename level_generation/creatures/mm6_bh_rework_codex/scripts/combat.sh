#!/bin/bash
set -eu
p="$PWD"; repo=$(cd ../../.. && pwd); bin="$repo/build/game/openyamm"
root="$p/work/roots/after"; fixture="$p/work/roots/xeen_cast_fixture"
if [[ ! -d "$fixture" ]]; then cp -al "$root" "$fixture.new"; mv "$fixture.new" "$fixture"; fi
# This private probe gives the otherwise spell-less Xeen B the native B spell, with deterministic choice.
python3 - <<'PY'
from pathlib import Path
a=Path('work/roots/after/worlds/xeen/data_tables/monster_data.txt')
b=Path('work/roots/xeen_cast_fixture/worlds/xeen/data_tables/monster_data.txt')
# Refresh the fixture's model after every candidate recook.
src=Path('work/roots/after/worlds/mm6/models/mm6_bh.glb'); dst=Path('work/roots/xeen_cast_fixture/worlds/mm6/models/mm6_bh.glb')
tmp=dst.with_suffix('.a15'); tmp.write_bytes(src.read_bytes()); tmp.replace(dst)
lines=a.read_bytes().splitlines(keepends=True)
for i,line in enumerate(lines):
    if line.startswith(b'11571\t'):
        fields=line.split(b'\t'); assert fields[24:26]==[b'0',b'0']
        fields[24:26]=[b'100',b'"Fireball,N,8"'];lines[i]=b'\t'.join(fields);break
else: raise ValueError('Missing Xeen Eye B')
tmp=b.with_suffix('.a15');tmp.write_bytes(b''.join(lines));tmp.replace(b)
PY
for label in mm6 xeen xeen_cast_fixture; do
  w=${label%%_*}; r="$root"; if [[ $label == xeen_cast_fixture ]]; then r="$fixture"; fi
  cd "$p/work/checks"
  "$bin" --asset-root "$r" --world "$w" --headless-run-scenario "$p/review/game/$label/combat.yml" --scenario-no-color > "$p/review/logs/combat_$label.log" 2>&1 || failed=1
done
exit "${failed:-0}"
