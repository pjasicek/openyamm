#!/usr/bin/env bash
T=$(dirname "$(realpath "$0")"); set -e
python3 -B $T/merge.py Head | cut -c1-200; ONLY=Head python3 -B $T/compose.py
