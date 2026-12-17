#!/usr/bin/env bash
# Installs the critical hit sound from the user's supplied file (README.md).
# The file holds two hits (0.14-1.1 s and 1.27-2.2 s); the game plays the first, its 0.12 s of lead silence cut so the
# sound lands with the blow, faded out over its last 0.1 s.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
SOURCE="$HERE/supplied/l2-crit-hit.mp3"
TARGET="$ROOT/assets_dev/engine/audio/combat/critical_hit.wav"

mkdir -p "$(dirname "$TARGET")"
ffmpeg -hide_banner -loglevel error -y -i "$SOURCE" \
    -af "atrim=start=0.12:end=1.15,asetpts=PTS-STARTPTS,afade=t=out:st=0.93:d=0.1" \
    -ac 1 -ar 44100 -acodec pcm_s16le "$TARGET"
chmod 0644 "$TARGET"
echo "installed $TARGET"
