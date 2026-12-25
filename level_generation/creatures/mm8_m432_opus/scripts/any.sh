#!/usr/bin/env bash
# any.sh <command...>: a heavy slot on this machine (GB, default 6). SERVER=1 tries the second machine first; off since 2026-12-24, its disk was full.
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm8_m432_opus/work/tmp
if [[ ${SERVER:-0} == 1 ]]; then bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; fi; exec bash "$W/heavy3.sh" ${GB:-6} "$@"
