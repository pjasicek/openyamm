#!/usr/bin/env bash
# on_server.sh <command...>: runs any project command on the bench server (ssh "server", i7-7700, 8 threads), straight on the LIVE repository, which is mounted there over sshfs
# and appears at the usual absolute path (user, 2026-12-22). Nothing is copied and no --with is needed: Blender, MPFB, claude_shared/ and its venvs, python3 with numpy, bash chains.
#   on_server.sh python3 -B /abs/scripts/x.py ...      on_server.sh /snap/bin/blender --background --factory-startup --python /abs/scripts/y.py -- ...      on_server.sh bash /abs/scripts/chain.sh
# Put a whole chain of small steps into one call. Inside, /snap/bin/blender, heavy.sh and heavy3.sh work as here. It runs in the caller's folder. Five slots shared with
# server_blender.sh; CAP=4 GB each by default. Exit 75: full, no memory there, or killed for memory: run it here.
# Not there: this PC's /tmp (keep files in the project), the game, tools/install_model.py, Meshy, Codex, git writes, flock against jobs on this PC. It writes to the real project at once.
set -uo pipefail
W=$(builtin cd "$(dirname "$0")" && pwd); R=$HOME/github/OpenYAMM; CAP=${CAP:-4}; SSH=(ssh -o BatchMode=yes -o ConnectTimeout=8 server); D=$PWD; [[ $D == "$R"* ]] || D=$R
[[ $# -gt 0 ]] || { echo "usage: on_server.sh <command...>" >&2; exit 2; }
S=; for i in 1 2 3 4 5; do exec 9>"$W/locks/server$i.lock"; if flock -n 9; then S=$i; break; fi; done
[[ $S ]] || { echo "server busy" >&2; exit 75; }
"${SSH[@]}" "[ \$(awk '/MemAvailable/ {print int(\$2 / 1048576)}' /proc/meminfo) -ge $((CAP + 3)) ] && { timeout 5 stat -t ~/OpenYAMM-pc/AGENTS.md > /dev/null 2>&1 || { mountpoint -q ~/OpenYAMM-pc || timeout 20 sshfs -o reconnect,ServerAliveInterval=15,ServerAliveCountMax=3,idmap=user pjasicek@192.168.1.130:github/OpenYAMM ~/OpenYAMM-pc; }; } && timeout 5 stat -t ~/OpenYAMM-pc/AGENTS.md > /dev/null" < /dev/null || { echo "server busy: no memory, not reachable, or the mount is down" >&2; exit 75; }
Q=$(printf '%q ' "$@"); O='~/oyamm-blender/shim'; rc=0
"${SSH[@]}" "LC_ALL=C.UTF-8 PATH=\$HOME/oyamm-blender/shim/bin:\$PATH timeout 1800 systemd-run --user --scope --quiet --collect -p MemoryMax=${CAP}G -- nice -n 10 bwrap --dev-bind / / --bind ~/OpenYAMM-pc $R --ro-bind $O/heavy.sh $R/tools/heavy.sh --ro-bind $O/heavy.sh $R/level_generation/creatures/opus_wave/heavy3.sh --tmpfs /snap/bin --ro-bind $O/snapbin/blender /snap/bin/blender --chdir $(printf %q "$D") -- $Q" < /dev/null || rc=$?
[[ $rc != 137 ]] || { echo "server busy: the job outgrew ${CAP} GB" >&2; rc=75; }
exit $rc
