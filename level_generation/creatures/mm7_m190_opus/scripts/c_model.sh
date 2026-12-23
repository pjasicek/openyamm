source $(dirname $0)/env.sh
[[ ${1:-all} == body ]] && B body.py
if [[ ${1:-all} != head ]]; then B parts.py & B mail.py & wait; fi
B head.py; B high.py
bash $P/scripts/c_look.sh
