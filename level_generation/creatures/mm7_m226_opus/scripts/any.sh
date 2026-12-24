#!/usr/bin/env bash
# any.sh <command...>: on the second machine when it has room, else here in a heavy slot (GB, default 6).
# The server reads this disk through sshfs, which keeps file sizes for about 20 s: wait 25 s after writing a file HERE before a server job reads it (a longer file is cut at its old length).
W=$(dirname "$(realpath "$0")")/../../opus_wave; export TMPDIR=$W/../mm7_m226_opus/work/tmp
bash "$W/on_server.sh" "$@"; c=$?; [[ $c != 75 ]] && exit $c; exec bash "$W/heavy3.sh" ${GB:-6} "$@"
