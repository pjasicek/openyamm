source $(dirname $0)/env.sh; TAIL=60 B probe_beard.py "$@" | grep -E "==|mm rest|rror"; exit 0
