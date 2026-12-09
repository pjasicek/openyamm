#!/usr/bin/env bash
# Lane P (Kore), sub-worker P-M: the kit's heavy jobs run one at a time (work/locks/pm_heavy.lock), each through lane
# P's gate, which holds one of Kore's three heavy slots. The kit's Blender stages are small props (bakes, exports,
# renders well under 8 GB), so a requested cap of 16 runs at PM_CAP (default 8): tools/heavy.sh kills a job over its
# cap, so a kill means rerun with PM_CAP=16. Usage: scripts/vp_slot.sh <cap GB> <command...>
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
mkdir -p "$here/work/locks"
cap=$1; shift
[[ $cap == 16 ]] && cap=${PM_CAP:-8}
exec flock "$here/work/locks/pm_heavy.lock" /home/pjasicek/github/OpenYAMM/level_generation/props/kr_structures_claude/tools/p_heavy.sh "$cap" "$@"
