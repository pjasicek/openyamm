#!/usr/bin/env bash
# server_blender.sh <project folder> [--with <file or folder>]... -- <Blender arguments>
# One Blender job on the bench server. Since 2026-12-22 17:45 it runs on the live repository through on_server.sh: nothing is copied, --with is accepted and ignored.
# New scripts: call on_server.sh directly, it runs any command. Exit 75: full, run it here.
set -uo pipefail
W=$(builtin cd "$(dirname "$0")" && pwd); shift
while [[ ${1:-} == --with ]]; do shift 2; done
[[ ${1:-} == -- ]] || { echo "missing -- before the Blender arguments" >&2; exit 2; }; shift
rc=0; "$W/on_server.sh" /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 "$@" || rc=$?
echo "server_blender: exit $rc"; exit $rc
