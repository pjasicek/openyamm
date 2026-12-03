#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
# Chrome creates an AF_UNIX socket under TMPDIR; the full checkout path exceeds sun_path.
export TMPDIR="/proc/$$/cwd/work/tmp" XDG_CACHE_HOME="$PWD/work/tmp/cache" XDG_CONFIG_HOME="$PWD/work/tmp/config"
"$@"
