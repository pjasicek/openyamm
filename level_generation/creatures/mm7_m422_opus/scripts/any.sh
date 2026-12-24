#!/usr/bin/env bash
# any.sh <command...>: on the second machine when it has room, else here in a heavy slot (GB, default 6).
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm7_m422_opus/work/tmp
if [[ -z ${HERE:-} ]]; then bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; fi; exec bash "$W/heavy3.sh" ${GB:-6} "$@"
