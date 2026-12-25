# sourced by the chains: paths, B = headless Blender on one of this project's scripts
if [ -e /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus/work/tmp/PAUSE ]; then echo "PAUSED: work/tmp/PAUSE exists, no step starts"; exit 7; fi
export PYTHONDONTWRITEBYTECODE=1      # nothing outside this project, not even caches in claude_shared/
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_dwa1_opus
mkdir -p $P/work/tmp; export TMPDIR=$P/work/tmp
export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions
B() { local s=$1; shift; /snap/bin/blender --background --factory-startup --threads ${TH:-4} --python-exit-code 1 --python $P/scripts/$s -- "$@" 2>&1 | grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)' | tail -${TAIL:-25}; }
S() { /snap/bin/blender --background --factory-startup --threads ${TH:-4} --python-exit-code 1 --python $P/scripts/shot.py -- "$@" 2>&1 | grep -i -E 'error|line' ; }
