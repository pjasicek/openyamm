#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
repo=$(cd "$p/../../.." && pwd)
cd "$repo"
(cd "$p/work/before_review1" && sha256sum -c hashes.txt)
"$p/scripts/job.sh" 4 g++ -std=c++20 -O3 -shared -fPIC "$p/scripts/review1_simplify.cpp" -o "$p/work/review1-simplify.so"
"$p/scripts/job.sh" 4 "$p/../lod_repair_claude/venv/bin/python" "$p/scripts/review1_lods.py"
"$p/scripts/job.sh" 4 python3 "$p/scripts/review1_fit.py"
"$p/scripts/job.sh" 4 python3 "$p/scripts/review1_finish.py"
"$p/scripts/review1_silhouette.sh"
"$p/scripts/final_checks.sh"
