#!/usr/bin/env bash
# T -> R phase, lane B1: release the lane's creature workspace leases (token from each project's
# work/before_t2r/lease_t2r.txt, field 5) for the given families.
# Usage: t2r_b1_release.sh <family> [<family> ...]
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
for f in "$@"; do
    P=$C/rob_${f}_claude
    tok=$(cut -d' ' -f5 "$P/work/before_t2r/lease_t2r.txt")
    echo "== $f"
    python3 /home/pjasicek/github/OpenYAMM/tools/creature_workspace.py release --project "$P" --token "$tok" 2>&1 | tail -2
done
