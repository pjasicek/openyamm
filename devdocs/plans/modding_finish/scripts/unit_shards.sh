#!/usr/bin/env bash
# Full unit suite in 12 parallel doctest shards. Usage: unit_shards.sh [build dir]
set -u -o pipefail
root=/home/pjasicek/github/OpenYAMM
build="${1:-$root/build}"
bin="$build/tests/openyamm_unit_tests"
# One folder per run: several agents run this at once, and shared logs mixed their exit lines (2026-12-20).
out=/home/pjasicek/github/OpenYAMM/output/modding_finish_checks/shards_$(date +%Y%m%d_%H%M%S)_$$
mkdir -p "$out"
echo "shard logs: $out"
total=$("$bin" --count 2>/dev/null | grep -o -E "[0-9]+" | tail -1)
if [ -z "$total" ] || [ "$total" -eq 0 ]; then
    echo "no test cases found in $bin"
    exit 1
fi
shards=12
per=$(( (total + shards - 1) / shards ))
pids=()
for i in $(seq 0 $((shards - 1))); do
    first=$(( i * per + 1 ))
    last=$(( (i + 1) * per ))
    ( cd "$root" && "$bin" --order-by=rand --rand-seed=7 --first=$first --last=$last > "$out/shard_$i.log" 2>&1; echo "exit $?" >> "$out/shard_$i.log" ) &
    pids+=($!)
done
for pid in "${pids[@]}"; do
    wait "$pid"
done
echo "total test cases: $total"
grep -h "^exit" "$out"/shard_*.log | sort | uniq -c
grep -h -A12 "^TEST CASE:" "$out"/shard_*.log | head -150
grep -h "ERROR:\|FATAL\|Segmentation\|terminate" "$out"/shard_*.log | head -20
# Fail unless every shard wrote "exit 0".
passed=$(grep -h -c "^exit 0$" "$out"/shard_*.log | awk '{s+=$1} END {print s}')
if [ "$passed" -ne "$shards" ]; then
    echo "unit shards: $passed of $shards passed"
    exit 1
fi
exit 0
