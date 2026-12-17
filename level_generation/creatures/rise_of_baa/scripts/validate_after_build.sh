#!/usr/bin/env bash
# Wait until no build of the shared build/ tree is running (another session's relink can leave a half-linked binary),
# then run the all-worlds actor-model validation under a game-run memory cap.
# usage: validate_after_build.sh <log file>
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
log=${1:?log file}
# Match running build tools by process name (pgrep -x), not by command line: another session's wait loop that
# merely mentions "cmake --build" in its own command line would otherwise keep this waiting for the full hour.
building() {
  local pid
  for pid in $(pgrep -x cmake; pgrep -x ninja; pgrep -x make); do
    if tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -q "$repo/build\b\|$repo/build$"; then
      return 0
    fi
    if [ "$(readlink "/proc/$pid/cwd" 2>/dev/null)" = "$repo/build" ]; then
      return 0
    fi
  done
  return 1
}
for i in $(seq 1 120); do
  if ! building; then
    break
  fi
  sleep 30
done
sleep 10
"$repo/tools/heavy.sh" 6 bash "$repo/level_generation/creatures/rise_of_baa/scripts/validate_actor_models.sh" "$log"
grep -iE "refused|descriptor|error|abort" "$log" | tail -5
