#!/usr/bin/env bash
export PYTHONDONTWRITEBYTECODE=1
# any.sh <command...>: on the second machine when it has room, else here in a heavy slot (GB, default 6).
# SERVER=1 allows the second machine; off by default since 24 Dec 2026 14:05 (its disk is full), until the lead says it may be used again.
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm8_m460_opus/work/tmp
if [[ ${SERVER:-0} == 1 ]]; then bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; fi
exec bash "$W/heavy3.sh" ${GB:-6} "$@"
