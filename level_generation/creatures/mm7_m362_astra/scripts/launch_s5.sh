#!/bin/bash
# Resume the Astra session for round 5 (wax repair, textures only).
cd /home/pjasicek/github/OpenYAMM || exit 1
P=$PWD/level_generation/creatures/mm7_m362_astra; export P
setsid nohup bash -c 'echo $$ > "$P/astra_s5.pid"; exec level_generation/creatures/claude_shared/codex_slot.sh codex exec resume 01a28d6c-5205-78d2-9706-a147bb6b7def "Read $P/lead_briefs/LEAD_REVIEW_S5_WAX.md and do it, then stop." -m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -c sandbox_mode=danger-full-access -o "$P/astra_last_message_s5.md"' > "$P/astra_run_s5.log" 2>&1 < /dev/null &
until [ -s "$P/astra_s5.pid" ]; do sleep 0.2; done
ps -o pid,ppid,cmd -p "$(cat "$P/astra_s5.pid")" | cut -c1-150
