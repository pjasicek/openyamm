#!/bin/bash
# Re-measure the installed MM6-MM8 bodies (2026-12-02), same commands as the 2026-11-11 audit's Method.
cd /home/pjasicek/github/OpenYAMM
cat level_generation/creatures/audit_mm678_20261111/now_20261202/glbs.txt | xargs -P 10 -I{} python3 level_generation/creatures/claude_shared/motion_audit.py {} --out level_generation/creatures/audit_mm678_20261111/now_20261202/motion > level_generation/creatures/audit_mm678_20261111/now_20261202/motion.log 2>&1
cat level_generation/creatures/audit_mm678_20261111/now_20261202/glbs.txt | xargs -P 12 -I{} sh -c "python3 level_generation/creatures/claude_shared/texture_quality.py {} --by-bone --json level_generation/creatures/audit_mm678_20261111/now_20261202/texq/\$(basename {} .glb).json" > level_generation/creatures/audit_mm678_20261111/now_20261202/texq.log 2>&1
python3 level_generation/creatures/audit_mm678_20261111/aggregate.py now_20261202 > level_generation/creatures/audit_mm678_20261111/now_20261202/aggregate.log 2>&1 && python3 level_generation/creatures/audit_mm678_20261111/score.py now_20261202 > level_generation/creatures/audit_mm678_20261111/now_20261202/score.log 2>&1
echo done
