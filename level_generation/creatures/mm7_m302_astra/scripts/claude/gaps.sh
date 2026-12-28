#!/usr/bin/env bash
S=$(readlink -f "$(dirname "$0")"); P=$(readlink -f "$S/../.."); bash "$S/stand_look.sh" | grep -E "rror|85 joints" ; python3 -B "$S/gaps.py" "$P/work/claude/try_Standing.glb" "$P/work/film/claude/gaps_try.jpg"
