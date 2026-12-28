set -eu
S="$(dirname "$0")"
bash "$S/verify.sh"
echo "Export and frame tests complete."
bash "$S/finish.sh"
echo "Boards and external checks complete."
