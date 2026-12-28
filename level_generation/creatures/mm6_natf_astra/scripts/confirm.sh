set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/${NATF_REPORT:-stop_a}"
B="$S/../${NATF_DIR:-export}/mm6_natf.glb"
awk '$2!=0 || n[$1]++ {bad=1} END{exit bad || NR!=36}' "$D/gates.txt"
while read -r label result; do
    test -s "$D/$label.txt"
    test "$D/$label.txt" -nt "$B"
done < "$D/gates.txt"
grep -q 'SEE Natf .*holes 0' "$D/see_through.txt"
grep -q '^RESULT no FAIL' "$D/check_glb.txt"
for label in stride stride_alias; do grep -q '^PASSED' "$D/$label.txt"; done
echo "All 36 check commands finished and wrote fresh reports."
