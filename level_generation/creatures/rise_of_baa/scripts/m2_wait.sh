#!/bin/bash
# Lane M2: wait (at most 580 s) until one of the given Codex last-message files is non-empty and not yet listed in
# the seen-file; print the newly finished ones and add them to the seen-file.
#     m2_wait.sh <seen file> <codex_last_message_*.md> ...
set -u
SEEN=$1
shift
touch "$SEEN"
end=$((SECONDS + 580))
while [ $SECONDS -lt $end ]; do
    found=0
    for f in "$@"; do
        if [ -s "$f" ] && ! grep -qxF "$f" "$SEEN"; then
            echo "$f" >> "$SEEN"
            echo "DONE $f"
            found=1
        fi
    done
    [ $found -eq 1 ] && exit 0
    sleep 10
done
echo "timeout, nothing new"
