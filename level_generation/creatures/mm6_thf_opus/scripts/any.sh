#!/usr/bin/env bash
# any.sh <command...>: in a heavy slot on this PC (GB, default 6). The second machine (opus_wave/on_server.sh) is off since 2026-12-24 14:05, its disk is full: ask the lead before using it again.
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm6_thf_opus/work/tmp
exec bash "$W/heavy3.sh" ${GB:-6} "$@"
