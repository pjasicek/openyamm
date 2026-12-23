# waits (up to 20 min) until 2.5 GB of graphics memory are free: with a full card Blender dies and the old pictures stay
for i in $(seq 80); do f=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits 2>/dev/null | head -1); [ -z "$f" ] && exit 0; [ "$f" -gt 2500 ] && exit 0; sleep 15; done; echo "graphics memory still full: $f MiB free"; exit 1
