# run.sh <script in scripts/> [args]: on the server, or here through heavy3.sh when the server is full (exit 75)
D=$(dirname $(readlink -f $0)); W=$D/../../opus_wave; $W/on_server.sh bash $D/"$@"; r=$?
if [ $r = 75 ]; then echo "server full, running here"; $W/heavy3.sh 6 bash $D/"$@"; r=$?; fi; echo "exit $r"; exit $r
