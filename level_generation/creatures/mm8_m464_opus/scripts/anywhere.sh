#!/bin/bash
# on the server; when it is full three tries half a minute apart, then here through heavy3.sh. anywhere.sh <command...>
C=$(cd "$(dirname "$0")/../.." && pwd)
for i in 1 2 3; do CAP=${CAP:-4} bash "$C/opus_wave/on_server.sh" "$@"; r=$?; [ $r = 75 ] || exit $r; sleep 30; done
exec bash "$C/opus_wave/heavy3.sh" 8 "$@"
