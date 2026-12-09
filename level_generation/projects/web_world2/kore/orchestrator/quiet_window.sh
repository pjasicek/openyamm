#!/usr/bin/env bash
# A quiet machine for one frame-rate measurement (PLAN rule 5). It first takes the heavy queue
# (output/kore/locks/heavy_queue.lock), so no new Kore heavy job starts, then takes each of the three heavy slots as
# its running job ends, in whatever order they free. While it holds all three it writes output/kore/locks/QUIET; it
# lets go when output/kore/locks/QUIET.done appears or after <max minutes>. Only the orchestrator decides when it
# runs (or a lane it has named for one measurement).
#
#   orchestrator/quiet_window.sh <max minutes> <who and what>
#
# While QUIET exists, the measuring lane runs its measurement through tools/heavy.sh directly (the slots are held
# here), then touches QUIET.done. Every other Kore heavy job waits in heavy_slot.sh meanwhile.
# Replace this file by writing a new one and renaming it over this one.
set -uo pipefail
{
cd /home/pjasicek/github/OpenYAMM/output/kore/locks || exit 1
max=${1:-75}
who=${2:-unnamed}
if [[ -e QUIET ]]; then
    echo "quiet_window: a window is already held: $(cat QUIET)" >&2
    exit 1
fi
if [[ -e QUIET.done ]]; then
    rm -f -- QUIET.done
fi
exec 6>heavy_queue.lock
echo "quiet_window: taking the queue ($(date +%H:%M:%S))" >&2
flock 6
exec 7>heavy_slot_1.lock 8>heavy_slot_2.lock 9>heavy_slot_3.lock
held1=0; held2=0; held3=0
echo "quiet_window: waiting for running jobs to end ($(date +%H:%M:%S))" >&2
while (( held1 + held2 + held3 < 3 )); do
    (( held1 )) || { flock -n 7 && held1=1; }
    (( held2 )) || { flock -n 8 && held2=1; }
    (( held3 )) || { flock -n 9 && held3=1; }
    (( held1 + held2 + held3 < 3 )) && sleep 2
done
printf '%s held by pid %s for at most %s min: %s\n' "$(date -Is)" "$$" "$max" "$who" > QUIET
echo "quiet_window: held ($(date +%H:%M:%S))" >&2
end=$((SECONDS + max * 60))
while (( SECONDS < end )) && [[ ! -e QUIET.done ]]; do
    sleep 10
done
rm -f -- QUIET
echo "quiet_window: released ($(date +%H:%M:%S))" >&2
exit 0
}
