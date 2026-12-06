#!/usr/bin/env bash
set -eu
p=$(cd "$(dirname "$0")/.." && pwd)
for check in validate mm6_mm7_mm8_actor_models_build_every_binding; do
    out="$p/review/game/$check.launcher.log"
    A20_CHECK=$check tools/run_game.sh --isolated "a20-spider-$check" --menu --assets "$p/work/stage/roots/after" --world mm6 --binary "$p/scripts/regression-entry.sh" --warmup 0 --seconds 0 > "$out" 2>&1 || true
    run=$(sed -n 's/^Isolated run: //p' "$out")
    cp "$run/run.json" "$p/review/game/$check.run.json"
    cp "$run/game.log" "$p/review/game/$check.log"
    if [[ $check == validate ]]; then
        rg -q '0 refused' "$p/review/game/$check.log"
    else
        rg -q '647 descriptors on 185 models, 0 failed' "$p/review/game/$check.log"
        rg -q 'passed=1 failed=0' "$p/review/game/$check.log"
    fi
done
python3 - "$p" <<'PY'
from pathlib import Path
import sys,json,hashlib
p=Path(sys.argv[1]);out=p/'review/game';root=p/'work/stage/roots/after';ck=root/'worlds/mm6/models/mm6_spi1.glb'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
result={}
for c in ['validate','mm6_mm7_mm8_actor_models_build_every_binding']:
    run=json.loads((out/(c+'.run.json')).read_text())
    assert Path(run['assets'])==root
    result[c]=dict(configuration=sha(out/(c+'.run.json')),log=sha(out/(c+'.log')),mount=sha(ck))
assert sha(ck)==json.loads((p/'review/after/cook.json').read_text())['runtime_sha256']
(out/'regression-receipt.json').write_text(json.dumps(result,indent=2)+'\n')
PY
