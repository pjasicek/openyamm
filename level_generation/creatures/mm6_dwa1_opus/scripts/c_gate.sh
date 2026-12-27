source $(dirname $0)/env.sh      # c_gate.sh [clips]: real meshes on every frame, then the look corners
TAIL=200; B gate.py "$@"; [ -z "$1" ] && B lookgate.py | grep -E "LOOK|rror"; exit 0
