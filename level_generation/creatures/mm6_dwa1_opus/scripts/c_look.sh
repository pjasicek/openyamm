source $(dirname $0)/env.sh; TAIL=200 B lookgate.py | grep -E "LOOK|rror"; exit 0      # c_look.sh: the look corners alone
