#!/usr/bin/env bash
# Grip fixes: resume the round-2 installs after the validation crash of 2026-12-11 15:52 (the shared game binary,
# rebuilt by other sessions, aborted with free(): invalid pointer before its first line; the troll model itself was
# installed and cooked). The troll resumes at the validation (SKIP_INSTALL=1), then fallen angel, corrupted angel and
# crusader install in full. Waits for the given pid (the zombie A/B install) first, so installs never overlap.
# Usage: install_round3.sh [pid to wait for]
set -uo pipefail
c=/home/pjasicek/github/OpenYAMM/level_generation/creatures
I=$c/rise_of_baa/scripts/install_grip_fix.sh
if [ -n "${1:-}" ]; then
    while kill -0 "$1" 2> /dev/null; do sleep 10; done
fi
echo "=== troll (fist_v3, resumed at validation)"
SKIP_INSTALL=1 bash "$I" troll "$c/rob_troll_claude/work/grip/fist_v3.glb" > "$c/rob_troll_claude/work/grip/install_resume.log" 2>&1
echo "exit $?"; tail -7 "$c/rob_troll_claude/work/grip/install_resume.log"
for pair in fallen_angel:fist_v2 corrupted_angel:fist_v2 crusader:fist_v2; do
    fam=${pair%%:*}; v=${pair##*:}
    echo "=== $fam ($v)"
    bash "$I" "$fam" "$c/rob_${fam}_claude/work/grip/$v.glb" > "$c/rob_${fam}_claude/work/grip/install.log" 2>&1
    echo "exit $?"; tail -7 "$c/rob_${fam}_claude/work/grip/install.log"
done
