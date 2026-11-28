#!/bin/bash
# Faces per BModel of the built test field (after Studio's joining), summed per structure.
/home/pjasicek/github/OpenYAMM/openyamm-studio/build-hesper/oymap export "${1:-/home/pjasicek/github/OpenYAMM/output/hesper_hive/K8/build/hh_k8field.odm}" --summary 2>&1 | python3 -c "
import json,sys
from collections import defaultdict
d=json.load(sys.stdin); t=defaultdict(int)
for b in d['map']['bmodels']:
    print(f\"  {b['name']:28s} {b['secondary_name']:24s} {b['face_count']}\"); t[b['name']]+=b['face_count']
for k,v in t.items(): print(f'{k:30s} {v}')"
