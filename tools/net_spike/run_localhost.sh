#!/usr/bin/env bash
# The spike with separate processes on this machine: a rendezvous server, a hosting game and joining games.
#   tools/net_spike/run_localhost.sh [build dir] [joining probe ...]
# The joining probe defaults to the build's own; give another to mix builds, for example the Windows one under Wine:
#   tools/net_spike/run_localhost.sh build-netspike wine build-netspike-windows/oy_net_probe.exe
set -u

build="${1:-build-netspike}"
shift || true

if [ "$#" -gt 0 ]; then
    joiner=("$@")
else
    joiner=("$build/oy_net_probe")
fi

port=$((20000 + RANDOM % 20000))
server="127.0.0.1:$port"
logs="$(mktemp -d)"
failures=0

"$build/oy_rendezvous" --port "$port" --relay-ports 4 > "$logs/server.log" 2>&1 &
serverPid=$!
"$build/oy_net_probe" host --server "$server" --name "localhost run" --seconds 40 > "$logs/host.log" 2>&1 &
hostPid=$!

cleanup()
{
    kill "$hostPid" "$serverPid" 2> /dev/null
    wait "$hostPid" "$serverPid" 2> /dev/null
}
trap cleanup EXIT

code=""
for _ in $(seq 50); do
    code="$(sed -n 's/^HOSTING code=\([A-Z0-9]*\).*/\1/p' "$logs/host.log")"
    [ -n "$code" ] && break
    sleep 0.1
done

if [ -z "$code" ]; then
    echo "the host did not register"
    cat "$logs/server.log" "$logs/host.log"
    exit 1
fi

hostAddress="$(sed -n 's/^HOSTING .* local=\([0-9.:]*\).*/\1/p' "$logs/host.log")"
echo "session $code, host at $hostAddress, server at $server"

run()
{
    local title="$1"
    shift
    local output
    output="$("${joiner[@]}" "$@" 2> /dev/null | tr -d '\r' | grep -E '^(RESULT|SESSION)')"
    echo "$title: $output"
    case "$output" in
        *"RESULT ok"*) ;;
        *) failures=$((failures + 1)) ;;
    esac
}

run "list" list --server "$server"
run "join, direct" join --server "$server" --code "$code"
run "join, relay" join --server "$server" --code "$code" --relay --bytes 100000
run "typed address" connect --address "$hostAddress"

echo "--- host"
grep -E '^PEER' "$logs/host.log"
echo "--- server"
cat "$logs/server.log"
rm -rf "$logs"

if [ "$failures" -ne 0 ]; then
    echo "FAILED: $failures"
    exit 1
fi

echo "ALL OK"
