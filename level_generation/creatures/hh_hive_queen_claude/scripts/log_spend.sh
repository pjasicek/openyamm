#!/usr/bin/env bash
# Append one Meshy job to the Hesper SPENDING.md under its lock: log_spend.sh "<what>" <credits>
set -euo pipefail
repo="$(cd "$(dirname "$0")/../../../.." && pwd)"
f="$repo/level_generation/projects/hesper_hive/SPENDING.md"
mkdir -p "$repo/output/hesper_hive/locks"
exec 9>"$repo/output/hesper_hive/locks/spending.lock"
flock 9
last="$(grep '^| 20' "$f" | tail -1)"
meshy="$(echo "$last" | awk -F'|' '{gsub(/ /,"",$7); print $7}')"
eleven="$(echo "$last" | awk -F'|' '{gsub(/ /,"",$8); print $8}')"
total=$((meshy + $2))
echo "| 2026-11-25 | V-C1 | hh_hive_queen_claude $1 | $2 |  | $total | $eleven |" >> "$f"
echo "logged: total $total"
