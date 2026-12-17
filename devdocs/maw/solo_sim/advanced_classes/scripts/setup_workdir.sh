#!/bin/bash
# The advanced classes' work directory (RESULTS.md, "Running it"): output/maw_solo_sim_advanced, with the curve run's
# map inventory and routes linked from output/maw_solo_sim_v2 (solo and party routes), its monster table and class caps
# copied, and the Barbarian, Jarl and Marksman lines' caps (and their references') appended from the harness's
# "solo caps" case. Run after harness/build.sh has built solo_harness into the work directory.
set -e
H="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$H/../../../../.." && pwd)"
S="${SOLO_SIM_DIR:-$REPO/output/maw_solo_sim_advanced}"
V2="$REPO/output/maw_solo_sim_v2"
mkdir -p "$S/route"
[ -e "$S/inv" ] || ln -s "$V2/inv" "$S/inv"
for f in "$V2"/route/out_*.jsonl "$V2"/route/route_*.json; do
    [ -e "$S/route/$(basename "$f")" ] || ln -s "$f" "$S/route/$(basename "$f")"
done
cp "$V2/monsters.json" "$V2/caps.txt" "$V2/caps2.txt" "$S/"
cat > "$S/caps_advanced.yml" <<'EOF'
caps:
  - [Barbarian, 0]
  - [Warmonger, 0]
  - [Chieftain, 0]
  - [Jarl, 0]
  - [Thane, 0]
  - [Warlord, 0]
  - [Marksman, 0]
  - [Sharpshooter, 0]
  - [Deadeye, 0]
  - [Archer, 0]
  - [WarriorMage, 0]
  - [MasterArcher, 0]
EOF
SOLO_SPEC="$S/caps_advanced.yml" "$S/solo_harness" --test-case="solo caps" > "$S/caps_advanced.txt" 2>&1
grep -E '^(CAPS|HPSP) (Barbarian|Warmonger|Chieftain|Jarl|Thane|Warlord|Marksman|Sharpshooter|Deadeye|Archer|WarriorMage|MasterArcher) ' \
    "$S/caps_advanced.txt" > "$S/caps_advanced_lines.txt"
# The new lines replace any older ones for the same classes (caps2.txt is read after caps.txt, so append there).
grep -v -E '^(CAPS|HPSP) (Barbarian|Warmonger|Chieftain|Jarl|Thane|Warlord|Marksman|Sharpshooter|Deadeye|Archer|WarriorMage|MasterArcher) ' \
    "$S/caps2.txt" > "$S/caps2.tmp" || true
cat "$S/caps2.tmp" "$S/caps_advanced_lines.txt" > "$S/caps2.txt"
echo "work directory $S ready; $(grep -c ^CAPS "$S/caps_advanced_lines.txt") class lines appended"
