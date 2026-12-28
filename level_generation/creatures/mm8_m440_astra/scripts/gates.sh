#!/usr/bin/env bash
# One lead F wrapper invocation, at most two single-threaded checks.
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
exec > "$P/work/tmp/gates.log" 2>&1
python3 "$S/seams.py" > "$P/review/stopB2/harness.txt"
python3 "$S/compare.py"
make --no-print-directory -j2 -k -f - S="$S/" "$@" all <<'REVIEW'
P := $(abspath $(S)/..)
C := $(abspath $(P)/..)
O := $(P)/review/stopB2
G := $(P)/export/mm8_m440.glb
CLUB := $(P)/export/mm8_m440_club_astra.glb
OLD := $(C)/../../assets_source/worlds/mm8/models/mm8_m440.glb
BLENDER := timeout 600 /snap/bin/blender --background --factory-startup --threads 1 --python-exit-code 1 --python
GAITS := python3 $(C)/claude_shared/postprocess/gait_gate.py --world mm8 --model mm8_m440.glb --candidate $(G)
LOOK := --turns '25,15;-25,15;25,-15;-25,-15' --size 376
export OPENBLAS_NUM_THREADS := 1
export OMP_NUM_THREADS := 1
all: measure static cloth rays strides unbound strips traces gaze film rig
cloth:
	python3 $(S)boards.py cloth
rays: ray0 ray1 ray2 ray3
	cat $(P)/work/tmp/ray0.txt $(P)/work/tmp/ray1.txt $(P)/work/tmp/ray2.txt $(P)/work/tmp/ray3.txt > $(O)/see_through.txt
ray0 ray1 ray2 ray3:
	$(BLENDER) $(C)/opus_wave/see_through.py -- $(G) LOD$(subst ray,,$@) > $(P)/work/tmp/$@.txt
strides:
	$(GAITS) > $(O)/stride.txt
unbound:
	$(GAITS) --set run=Running --set run_stride_length=2.37 > $(O)/extra_run.txt
traces:
	python3 $(S)traces.py
static:
	python3 $(C)/opus_wave/check_glb.py $(G) $(CLUB) > $(O)/geometry.txt
	python3 $(C)/../decorations/mm8_3d/animated/scripts/check_winding.py $(G) $(CLUB) > $(O)/winding.txt
	python3 $(C)/opus_wave/motion_trace/scan.py $(G) > $(O)/scan.txt
	python3 $(C)/opus_wave/attack_review/energy.py mm8_m440_astra mm8_m440.glb mm8_m440_club_astra.glb R .955 Attack Club > $(O)/attack.txt
	python3 $(C)/claude_shared/gait_gate.py $(G) --allow side,up,pelvis > $(O)/sway.txt
measure:
	python3 $(S)measure.py
	$(BLENDER) $(S)contact.py
gaze:
	$(BLENDER) $(C)/claude_shared/look_check.py -- $(OLD) $(P)/work/installed.png $(LOOK) > $(P)/work/tmp/eyes-installed.log
	$(BLENDER) $(C)/claude_shared/look_check.py -- $(G) $(P)/work/candidate.png $(LOOK) > $(P)/work/tmp/eyes-candidate.log
	convert $(P)/work/installed.png $(P)/work/candidate.png -append $(O)/blender_look.png
film:
	python3 $(S)boards.py shape eyes blow scale
strips:
	python3 $(S)boards.py strips
movie:
	python3 $(S)boards.py movie
rig:
	$(BLENDER) $(S)rig_view.py > $(P)/work/tmp/rig.log
REVIEW
python3 "$S/boards.py" movie
python3 "$S/frozen.py" > "$P/review/stopB2/frozen.txt"
python3 "$S/colors.py"
python3 "$S/wedge.py"
python3 "$S/paint_check.py" > "$P/review/stopB2/paint_check.txt"
python3 "$S/audit.py" > "$P/review/stopB2/contract.txt"
python3 "$S/locate.py" > "$P/work/tmp/locate.log"
