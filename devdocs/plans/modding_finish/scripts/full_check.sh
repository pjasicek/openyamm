#!/usr/bin/env bash
# Builds unit tests + game, runs the focused content mod tests, the full unit suite in shards, and the mod scenarios.
# Logs go to output/modding_finish_checks/. Usage: bash devdocs/plans/modding_finish/scripts/full_check.sh
set -u -o pipefail
here=$(cd "$(dirname "$0")" && pwd)
s=/home/pjasicek/github/OpenYAMM/output/modding_finish_checks
mkdir -p "$s"
bash "$here/build_all.sh" > "$s/build_all.out" 2>&1
status=$?
tail -4 "$s/build_all.out"
if [ $status -ne 0 ]; then
    grep -E "error" "$s/build_all.log" | head -30
    exit $status
fi
bash "$here/unit_shards.sh"
units=$?
bash "$here/mod_scenarios.sh"
scenarios=$?
echo "full check: unit shards exit $units, mod scenarios exit $scenarios"
if [ $units -ne 0 ] || [ $scenarios -ne 0 ]; then
    exit 1
fi
exit 0
