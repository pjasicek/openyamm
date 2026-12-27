#!/usr/bin/env bash
# fresh.sh <md5 of all scripts> <command...>: on the server, waits until the mount shows this PC's scripts, then runs the command
want=$1; shift; S=$(dirname "$(realpath "$0")")
for i in $(seq 40); do [[ $(cat "$S"/*.py "$S"/*.json "$S"/*.sh 2>/dev/null | md5sum | cut -c1-32) == "$want" ]] && exec "$@"; sleep 1; ls "$S" > /dev/null; done
echo "stale scripts on this machine" >&2; exit 76
