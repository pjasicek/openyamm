#!/usr/bin/env bash
# panel2.sh [clip...]: panel2.py for every clip side by side -> work/panel2.txt
S="$(cd "$(dirname "$0")" && pwd)"; P="$S/.."; export OPENBLAS_NUM_THREADS=1; [ $# = 0 ] && set -- Attack Death Dead Hit Fidget Standing Walking Running Sprint
for k in "$@"; do python3 "$S/panel2.py" "$k" > /dev/null 2> "$P/work/tmp/panel2_$k.err" || { echo "FAILED $k"; tail -3 "$P/work/tmp/panel2_$k.err"; } & done; wait
: > "$P/work/panel2.txt"; for k in Attack Death Dead Hit Fidget Standing Walking Running Sprint; do [ -f "$P/work/panel2_$k.txt" ] && { cat "$P/work/panel2_$k.txt"; echo; } >> "$P/work/panel2.txt"; done
