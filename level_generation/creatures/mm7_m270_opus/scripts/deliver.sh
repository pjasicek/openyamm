#!/usr/bin/env bash
# deliver.sh: ready/ = body, staff, the patch of the three rows in actors.yml, checksums; installs nothing. The patch is tested against the present actors.yml (dry run).
set -euo pipefail; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm7_m270_opus; A=assets_dev/worlds/mm7/models/actors.yml; mkdir -p $P/ready $P/work/tmp
for f in mm7_m270.glb mm7_m270_staff_opus.glb; do cp --remove-destination $P/export/$f $P/ready/$f; done
python3 -B $P/scripts/bind.py $R/$A $P/work/tmp/actors_ready.yml
diff -u --label a/$A --label b/$A $R/$A $P/work/tmp/actors_ready.yml > $P/ready/actors_rows.patch || true
patch --dry-run -p1 -d $R < $P/ready/actors_rows.patch
(cd $P/ready && sha256sum mm7_m270.glb mm7_m270_staff_opus.glb actors_rows.patch > sha256.txt && sha256sum -c sha256.txt); ls -la $P/ready
