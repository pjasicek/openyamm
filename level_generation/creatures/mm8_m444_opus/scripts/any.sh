#!/usr/bin/env bash
# any.sh <command...>: on the second machine when it has room, else here in a heavy slot (GB, default 6).
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm8_m444_opus/work/tmp
bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; exec bash "$W/heavy3.sh" ${GB:-6} "$@"
