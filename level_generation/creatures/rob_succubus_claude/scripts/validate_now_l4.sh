#!/usr/bin/env bash
# The all-worlds actor-model validation after the L4 install, as rise_of_baa/scripts/validate_after_build.sh but with
# the build check on real build processes (cmake/ninja/make by name): its pgrep -f also matches other sessions'
# waiting loops whose command lines quote the cmake command, and would sit out its whole hour.
set -uo pipefail
repo=/home/pjasicek/github/OpenYAMM
log=$repo/level_generation/creatures/rob_succubus_claude/work/validate_l4.log
for i in $(seq 1 120); do
  if ! pgrep -x cmake > /dev/null && ! pgrep -x ninja > /dev/null && ! pgrep -x make > /dev/null; then
    break
  fi
  sleep 30
done
sleep 10
"$repo/tools/heavy.sh" 6 bash "$repo/level_generation/creatures/rise_of_baa/scripts/validate_actor_models.sh" "$log"
echo "VALIDATE exit $?"
grep -iE "refused|descriptor|error|abort" "$log" | tail -8
