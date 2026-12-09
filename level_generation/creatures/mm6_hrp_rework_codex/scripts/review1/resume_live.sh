#!/usr/bin/env bash
set -u
d=$(cd "$(dirname "$0")" && pwd); p=$(realpath "$d/../.."); w="$p/work/review1"
run() {
    name=$1; shift
    if rg -qx "$name 0" "$p/review/review1/live-status.tsv"; then return; fi
    rc=0; "$@" > "$w/$name.log" 2>&1 || rc=$?
    echo "$name $rc" >> "$p/review/review1/live-status.tsv"
}
for tier in 556 557 558; do
    run "cross-$tier" python3 "$d/crossings.py" after "$tier" 2 --final
    run "prior-$tier" python3 "$d/crossings.py" before "$tier" 2 --matched
    run "v1-$tier" python3 "$d/crossings.py" signed "$tier" 2 --matched
    for q in 1 3; do run "sun-$tier-$q" python3 "$d/crossings.py" after "$tier" "$q" --shadow --final; done
    run "mobile-$tier" python3 "$d/crossings.py" mobile "$tier" 2 --shadow --final
done
run indoor-confirm python3 "$d/indoor_final.py"
run capture-report python3 "$d/capture_report.py"
run material-final python3 "$d/material_check.py"
run edge-near python3 "$d/crossings.py" after 556 1 --edges near --final
run edge-far python3 "$d/crossings.py" after 556 3 --edges far --final
run capture-final python3 "$d/capture_report.py"
run result-summary python3 "$d/result_metrics.py"
for tier in 556 557 558; do
    for q in 1 3; do run "contact-$tier-$q" python3 "$d/crossings.py" after "$tier" "$q" --contact --final; done
done
run contact-report python3 "$d/capture_report.py"
run all-metrics python3 "$d/result_metrics.py"
run witch-crossing-sweep python3 "$d/crossings.py" after 558 2 --sweep --final
run sweep-report python3 "$d/capture_report.py"
run sweep-summary python3 "$d/result_metrics.py"
run shadow-all-pairs python3 "$d/posed_shadow.py" "$w/december.glb" "$p/export/mm6_hrp.glb"
run final-metrics python3 "$d/result_metrics.py"
run near-texel-crossings python3 "$d/crossings.py" after 556 1 --edges near --refine-edges --final
# Both 192-texel crossings were measured at 1664x900.                                           
run final-frames python3 "$d/capture_report.py"
run confirmed-summary python3 "$d/result_metrics.py"
run natural-sheets python3 "$d/natural_sheets.py"
