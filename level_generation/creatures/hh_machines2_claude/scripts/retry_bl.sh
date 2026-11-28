#!/usr/bin/env bash
# bl.sh with retries while the project lock is held by another of this project's operations.
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
for i in $(seq 1 2000); do
  out=$("$here/bl.sh" "$@" 2>&1); rc=$?
  if [[ $rc -ne 0 && "$out" == *"Another creature operation is running"* ]]; then sleep 7; continue; fi
  echo "$out"; exit $rc
done
exit 9
