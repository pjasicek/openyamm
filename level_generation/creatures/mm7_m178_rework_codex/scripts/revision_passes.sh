set -eu
p=level_generation/creatures/mm7_m178_rework_codex
for rule in standard maw; do
  for tier in A B C; do
    for role in Walk2 Jog; do
      python3 "$p/scripts/revision_capture.py" "$1" "$rule" "$tier" "$role"
    done
  done
done
