#!/usr/bin/env bash
# shadow3.sh: real shadows at quality 3, figure about 1,200 px (shadow levels follow their own size), sun from the side and low, installed against cand/final; then the comparison sheets
S=$(builtin cd "$(dirname "$0")" && pwd); W=$(builtin cd "$S/../../work/reduce" && pwd)
for k in "s3old before/source_" "s3new cand/final/"; do set -- $k; for t in 08:00 15:30; do timeout 600 python3 -B $S/film.py mm8_m428 $1_${t%%:*} $W/$2mm8_m428.glb weapon=$W/$2mm8_m428_dagger_opus.glb views=sf,sb,ss,rn,at,ab shots=0:1200 set=video.shadows=true set=video.model_shadow_quality=3 time=$t; done; done
for t in 08 15; do echo sun $t; python3 -B $S/s3sheet.py mm8_m428 s3old_$t s3new_$t 1200 0 $W/sheet_s3_$t.png; done
