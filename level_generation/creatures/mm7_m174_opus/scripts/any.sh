#!/usr/bin/env bash
# any.sh <command...>: on the second machine when it has room, else here in a heavy slot (GB, default 6). The server works again since 2026-12-24 15:35 and is tried first; HERE=1 stays on this PC
# (exit 75 = server busy).
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm7_m174_opus/work/tmp
if [[ ${HERE:-0} == 0 ]]; then bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; fi; exec bash "$W/heavy3.sh" ${GB:-6} "$@"
