#!/usr/bin/env bash
set -eu
project=$(cd "$(dirname "$0")/.." && pwd)
cd "$project/work/tmp"
# Chrome's Unix socket has a 108-byte pathname limit. Keep its temporary files in this project.
export TMPDIR="/proc/$$/cwd"
export NODE_OPTIONS="--require=$project/scripts/check-child.cjs"
exec node "$@"
