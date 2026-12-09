#!/usr/bin/env bash
set -eu
d=$(cd "$(dirname "$0")" && pwd)
exec strace -f -qq -e trace=openat,openat2 -o "$A10_TEXTURE_OPEN_LOG" "$d/../../work/review1/instrument/openyamm" "$@"
