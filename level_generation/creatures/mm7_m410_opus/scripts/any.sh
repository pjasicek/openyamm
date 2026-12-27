#!/usr/bin/env bash
# any.sh <command...>: here in a heavy slot (GB, default 6). LOCAL ONLY since 2026-12-24 14:05: the second machine's disk is full; put the on_server.sh line back only after the lead's word.
# With the server it was: bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c   (and wait 25 s after writing a file here before a server job reads it).
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm7_m410_opus/work/tmp
exec bash "$W/heavy3.sh" ${GB:-6} "$@"
