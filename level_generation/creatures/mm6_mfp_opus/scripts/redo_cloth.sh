#!/usr/bin/env bash
# redo_cloth.sh <clips> (Death is untwisted only when it is among them, a second pass would smooth it twice): after clips.py: cloth, knife tracks into clips.npz, spin of the skirt bones in Death, gates of these clips
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus; export TMPDIR=$P/work/tmp
bash $P/../opus_wave/heavy3.sh 8 bash $P/scripts/clothall.sh "$@" && $P/py ../work/tmp/kcopy.py && case " $* " in *" Death "*) [ -e $P/work/clips_before_untwist.npz ] && rm /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_mfp_opus/work/clips_before_untwist.npz; $P/py untwist.py;; esac
$P/py gates.py "$@" Dead; echo CLOTHDONE
