#!/usr/bin/env bash
# The two whole-content scans the unit shards skip (slow, minutes): every shipped and example map through the
# hardened map readers, every shipped model, cooked texture and image through the asset limits. Run after changing a
# reader limit and before a release (README.md, "Release criterion"). Prints the revision and one line per scan.
# Usage: tests/fuzz/hardening_scans.sh [build dir]
set -u -o pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
build="${1:-$root/build}"
bin="$build/tests/openyamm_unit_tests"
log=$(mktemp -t openyamm_hardening_scans.XXXXXX)
status=0
echo "revision $(git -C "$root" rev-parse --short HEAD)$(git -C "$root" diff --quiet || echo ' (with local changes)')"
# Names as doctest filters: a comma separates filters, so each name stops before its first comma.
for scan in "file reader hardening: every shipped and example map still loads" \
    "asset reader hardening: every shipped model*"; do
    start=$(date +%s)
    "$root/tools/heavy.sh" 6 "$bin" --no-skip --test-case="$scan" > "$log" 2>&1
    code=$?
    # A name that matches no case runs nothing and exits 0.
    if [ $code -eq 0 ] && ! grep -q -E "test cases: +1 \| +1 passed" "$log"; then
        code=1
    fi
    echo "$scan: exit $code, $(( $(date +%s) - start )) s"
    if [ $code -ne 0 ]; then
        status=1
        tail -30 "$log"
    fi
done
rm -f "$log"
exit $status
