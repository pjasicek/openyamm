set -u
P=$(dirname "$(dirname "$0")")
C=$(dirname "$P")/claude_shared
G="$P/export/mm6_mer1.glb"
A="$P/review/claude/stopA"
python3 "$C/postprocess/gait_gate.py" --world mm6 --model mm6_mer1.glb --candidate "$G" --set stride_length=1.35 --set run_stride_length=1.65 > "$A/gait-post.txt"
echo post $?
python3 "$C/gait_gate.py" "$G" > "$A/gait.txt"
echo gait $?
