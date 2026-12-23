#!/usr/bin/env bash
# Model only (the bindings are already in actors.yml).
R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/mm8_m412_opus
$R/tools/heavy.sh 8 python3 -B $R/tools/install_model.py $P/export/mm8_m412.glb --world mm8 2>&1 | tail -1
sha256sum $P/export/mm8_m412.glb $R/assets_source/worlds/mm8/models/mm8_m412.glb | cut -c1-20
