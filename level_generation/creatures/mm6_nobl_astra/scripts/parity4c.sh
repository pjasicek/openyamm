#!/usr/bin/env bash
set -euo pipefail
p=$(dirname "$(dirname "$(realpath "$0")")")
for level in 0 1 2 3 5 6 7; do
    bash "$p/scripts/rebuild.sh" reimport --4c "$level"
done
