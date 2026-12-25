#!/bin/bash
# hangs, then gates, clip by clip side by side on this PC (the lead allows heavy3.sh); logs in work/tmp. hangall.sh [clips]
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; P=$C/mm6_bar1_opus; T=$P/work/tmp; V=$C/claude_shared/gltf_venv/bin/python; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 TMPDIR=$T
if [[ ${1:-} == inner ]]; then shift; L=${*:-Walking Jog Sprint Attack Cast Hit Fidget Death}
    "$V" -W ignore "$P/scripts/hang.py" Standing > "$T/hang_Standing.log" 2>&1 || exit 1
    for c in $L; do [[ $c == Standing ]] || "$V" -W ignore "$P/scripts/hang.py" "$c" > "$T/hang_$c.log" 2>&1 & done; wait
    "$V" -W ignore "$P/scripts/hang.py" merge > "$T/hang_merge.log" 2>&1
    for c in Standing Walking Jog Sprint Attack Cast Hit Fidget Death Dead; do "$V" -W ignore "$P/scripts/gates.py" "$c" > "$T/gate_$c.log" 2>&1 & done; wait
else
    bash "$C/opus_wave/heavy3.sh" 10 bash "$P/scripts/hangall.sh" inner "$@"
    if grep -l Error "$T"/hang_[A-Z]*.log; then echo HANG FAILED, numbers are old; exit 1; fi
    grep -hv "loop gap\|lifted" "$T"/hang_[A-Z]*.log | cut -c1-400
    for c in Standing Walking Jog Sprint Attack Cast Hit Fidget Death Dead; do grep -v "lifted\|self-test" "$T/gate_$c.log"; done
fi
