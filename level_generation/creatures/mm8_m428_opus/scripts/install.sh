#!/usr/bin/env bash
# After scripts/backup.py. Installs export/mm8_m428.glb and her own copy of the dagger, binds the three rows in MM8's actors.yml. Run through opus_wave/shared.sh. Undo: scripts/restore.py.
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m428_opus; B=$P/work/before_install; A=$R/assets_dev/worlds/mm8/models/actors.yml; H=$P/../opus_wave/heavy3.sh
python3 -B $P/scripts/backup.py verify
cp $A $B/actors_at_install.yml; cmp $B/actors_at_install.yml $A
for f in mm8_m428 mm8_m428_dagger_opus; do $H 8 python3 -B $R/tools/install_model.py $P/export/$f.glb --world mm8 2>&1 | tail -4; done
python3 -B $P/scripts/bind.py $A $A.m428_new; chmod --reference=$A $A.m428_new; mv $A.m428_new $A
sha256sum $P/export/*.glb $R/assets_source/worlds/mm8/models/mm8_m428*.glb $R/assets_dev/worlds/mm8/models/mm8_m424_dagger.glb $B/assets_dev/worlds/mm8/models/mm8_m424_dagger.glb
diff $B/actors_at_install.yml $A > $B/bind.diff || true; grep -c '^[<>]' $B/bind.diff
