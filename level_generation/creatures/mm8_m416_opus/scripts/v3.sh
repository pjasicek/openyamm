#!/bin/bash
# v3.sh <work/npz> <out.png> <clip> <frame> [views] : single frames, big
D=$(cd "$(dirname "$0")/.." && pwd); cd "$D"; exec ./py strip.py "$1" "$2" "$3" n=1 res=${RES:-700} frames=$4-$4 views=${5:-front,right,tq} across=1
