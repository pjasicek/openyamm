set -eu
S="$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
python3 "$S/boards.py"
echo "Boards"
python3 "$S/proxies.py"
python3 "$S/study.py"
echo "Donors"
