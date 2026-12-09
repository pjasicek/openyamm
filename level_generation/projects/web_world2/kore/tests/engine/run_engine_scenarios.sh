#!/usr/bin/env bash
# Lane E's engine scenarios (kore/tests/engine/*.yml), each headless with the test mount kore/tests/engine/mount
# (--extra-mount, copied to output/kore/E/engine_mount with MM6's world.yml plus `sharedScripts`: weather.yml entries
# and other fixtures on shipped maps; never installed) and its own user-data folder. Each run holds one of Kore's heavy slots (cap 6 GB).
#
#   level_generation/projects/web_world2/kore/tests/engine/run_engine_scenarios.sh [game binary] [name ...]
#
# Game binary: default output/kore/bin/openyamm. Names: scenario file stems (default: every *.yml here). Logs in
# output/kore/E/engine_runs/. Exit 0 when all pass.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../.." && pwd)"
GAME="$(realpath "${1:-$REPO/output/kore/bin/openyamm}")"
shift || true
if [ $# -eq 0 ]; then
  # Every scenario here; an AI arena (*.arena.yml) is a scenario's fixture, not a scenario.
  for file in "$HERE"/*.yml; do
    case "$file" in *.arena.yml) continue ;; esac
    set -- "$@" "$(basename "$file" .yml)"
  done
fi
OUT="$REPO/output/kore/E/engine_runs"
mkdir -p "$OUT"
# The run mount: the static mount copied over, plus MM6's live world.yml with `sharedScripts: [kore_engine_probe.lua]`.
MOUNT="$REPO/output/kore/E/engine_mount"
mkdir -p "$MOUNT/worlds/mm6"
cp -r "$HERE/mount/." "$MOUNT/"
{ cat "$REPO/assets_dev/worlds/mm6/world.yml"; printf '\nsharedScripts: [kore_engine_probe.lua]\n'; } \
  > "$MOUNT/worlds/mm6/world.yml"
status=0
for name in "$@"; do
  run="$OUT/$name.$(date +%s)"
  mkdir -p "$run"
  # A scenario's own fixture (<name>.mount/ beside it) is mounted in front of the shared one.
  own=()
  [ -d "$HERE/$name.mount" ] && own=(--extra-mount "$HERE/$name.mount")
  # A scenario whose head names the Kore root runs on it; the W-9 deck runs with the mount its make_mount.sh assembles.
  if head -12 "$HERE/$name.yml" | grep -q -- '--asset-root output/kore/root'; then
    own+=(--asset-root "$REPO/output/kore/root")
  fi
  if head -12 "$HERE/$name.yml" | grep -q 'w9_deck/make_mount.sh'; then
    own+=(--extra-mount "$REPO/output/kore/E/W-9/deck/mount")
  fi
  if head -12 "$HERE/$name.yml" | grep -q 'w67_room/make_mount.sh'; then
    own+=(--extra-mount "$REPO/output/kore/E/W-67/mount")
  fi
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh" 6 \
      "$GAME" --user-data "$run/user" "${own[@]}" --extra-mount "$MOUNT" --headless-run-scenario "$HERE/$name.yml" \
      --scenario-no-color ) > "$run.log" 2>&1
  code=$?
  echo "$name exit $code ($run.log)"
  [ $code -eq 0 ] || status=1
done
exit $status
